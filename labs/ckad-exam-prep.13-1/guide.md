# Lab: Fix a broken Service and lock traffic down with NetworkPolicies

**Goal:** find and fix the two classic reasons a Service sends traffic nowhere (a wrong selector and a wrong targetPort), then lock a three-tier app down with NetworkPolicies: deny all incoming traffic by default, allow only frontend to backend and backend to db, and limit what backend may call out to. Prove every allowed and blocked path.

**Where and cost:** your own computer. Free. About 25 minutes. NetworkPolicies are only enforced by a network plugin that supports them. kind's default plugin, kindnet, enforces them (through the kube-network-policies project), so the `ckad` cluster from lab 01-1 is all you need. On a cluster whose plugin does not enforce policies, every policy below is accepted by the API and silently does nothing.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1.

```bash
mkdir -p ~/ckad/lab13 && cd ~/ckad/lab13
kubectl config use-context kind-ckad
kubectl get nodes
```

All three nodes are `Ready`.

## Step 1: Check that policies are enforced

1. Confirm kindnet is running; it is the DaemonSet that both connects Pods and enforces policies:

   ```bash
   kubectl -n kube-system get daemonset kindnet
   ```

   It shows one ready Pod per node. If your cluster was created with an older kind release, upgrade kind and recreate the cluster from lab 01-1's config, since older kindnet versions did not enforce policies. The deny steps below prove enforcement either way: if a "blocked" path still answers, the plugin is not enforcing.

## Step 2: Deploy the app and fix the backend Service

1. Create the namespace and save the app as `app.yaml`. Each server is a tiny busybox web server; db listens on 5432 to stand in for a database:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata: {name: frontend}
   spec:
     selector: {matchLabels: {app: frontend}}
     template:
       metadata: {labels: {app: frontend}}
       spec:
         containers:
         - name: main
           image: busybox:1.37
           command: ["sleep", "86400"]
   ---
   apiVersion: apps/v1
   kind: Deployment
   metadata: {name: backend}
   spec:
     selector: {matchLabels: {app: backend}}
     template:
       metadata: {labels: {app: backend}}
       spec:
         containers:
         - name: main
           image: busybox:1.37
           command: ["sh", "-c", "mkdir -p /www && echo backend > /www/index.html && httpd -f -p 8080 -h /www"]
   ---
   apiVersion: apps/v1
   kind: Deployment
   metadata: {name: db}
   spec:
     selector: {matchLabels: {app: db}}
     template:
       metadata: {labels: {app: db}}
       spec:
         containers:
         - name: main
           image: busybox:1.37
           command: ["sh", "-c", "mkdir -p /www && echo db > /www/index.html && httpd -f -p 5432 -h /www"]
   ---
   apiVersion: v1
   kind: Service
   metadata: {name: backend}
   spec:
     selector: {app: back-end}
     ports:
     - port: 8080
       targetPort: 80
   ---
   apiVersion: v1
   kind: Service
   metadata: {name: db}
   spec:
     selector: {app: db}
     ports:
     - port: 5432
       targetPort: 5432
   ```

   ```bash
   k create namespace netpol-lab
   k config set-context --current --namespace=netpol-lab
   k apply -f app.yaml
   k rollout status deployment/backend
   k exec deploy/frontend -- wget -qO- -T 3 http://backend:8080
   ```

   The wget fails at once with `Connection refused`: the Service exists, but it has no endpoints, so kube-proxy rejects the connection. A wrong targetPort also gives `Connection refused` (see below); the EndpointSlice is what tells the two apart: no addresses means a selector problem.

2. Find out why:

   ```bash
   k get endpointslices -l kubernetes.io/service-name=backend
   k get svc backend -o wide
   k get pods --show-labels
   ```

   The EndpointSlice has no endpoints. The Service SELECTOR is `app=back-end`, but the Pods are labelled `app=backend`.

3. Fix the selector, then test again:

   ```bash
   k patch service backend -p '{"spec":{"selector":{"app":"backend"}}}'
   k get endpointslices -l kubernetes.io/service-name=backend
   k exec deploy/frontend -- wget -qO- -T 3 http://backend:8080
   ```

   Now there is an endpoint, but its port is `80` and wget fails with `Connection refused`: nothing listens on 80. Fix the targetPort:

   ```bash
   k patch service backend --type=json -p '[{"op":"replace","path":"/spec/ports/0/targetPort","value":8080}]'
   sleep 3
   k exec deploy/frontend -- wget -qO- -T 3 http://backend:8080
   ```

   The answer is `backend`.

## Step 3: Default deny, then allow two paths

Save as `ingress-policies.yaml`:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: default-deny-ingress}
spec:
  podSelector: {}
  policyTypes: ["Ingress"]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: frontend-to-backend}
spec:
  podSelector: {matchLabels: {app: backend}}
  policyTypes: ["Ingress"]
  ingress:
  - from:
    - podSelector: {matchLabels: {app: frontend}}
    ports:
    - {protocol: TCP, port: 8080}
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: backend-to-db}
spec:
  podSelector: {matchLabels: {app: db}}
  policyTypes: ["Ingress"]
  ingress:
  - from:
    - podSelector: {matchLabels: {app: backend}}
    ports:
    - {protocol: TCP, port: 5432}
```

```bash
k apply -f ingress-policies.yaml
k get networkpolicy
```

Three policies are listed. Policies add up: a Pod selected by any policy accepts only what at least one of them allows. Policy ports are the Pod's ports (8080 and 5432), not Service ports.

## Step 4: Limit backend's egress and prove every path

Save as `backend-egress.yaml`:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: backend-egress}
spec:
  podSelector: {matchLabels: {app: backend}}
  policyTypes: ["Egress"]
  egress:
  - to:
    - namespaceSelector:
        matchLabels: {kubernetes.io/metadata.name: kube-system}
      podSelector:
        matchLabels: {k8s-app: kube-dns}
    ports:
    - {protocol: UDP, port: 53}
    - {protocol: TCP, port: 53}
  - to:
    - podSelector: {matchLabels: {app: db}}
    ports:
    - {protocol: TCP, port: 5432}
```

The first rule allows DNS to the CoreDNS Pods (one `to` item with both selectors, so it means "kube-dns Pods in kube-system"). Without it, backend could not resolve `db`.

```bash
k apply -f backend-egress.yaml
```

Now test each path. The temporary Pods take a label so policies treat them like the real tier:

```bash
# frontend -> backend: allowed, prints "backend"
k run t1 --rm -it --restart=Never --image=busybox:1.37 --labels=app=frontend -- wget -qO- -T 3 http://backend:8080
# frontend -> db: blocked, "download timed out"
k run t2 --rm -it --restart=Never --image=busybox:1.37 --labels=app=frontend -- wget -qO- -T 3 http://db:5432
# unlabelled Pod -> backend: blocked, "download timed out"
k run t3 --rm -it --restart=Never --image=busybox:1.37 -- wget -qO- -T 3 http://backend:8080
# backend: DNS works and db answers "db"
k exec deploy/backend -- nslookup db.netpol-lab.svc.cluster.local
k exec deploy/backend -- wget -qO- -T 3 http://db:5432
# backend -> anything else: name resolves, connection times out
k exec deploy/backend -- wget -qO- -T 3 http://example.com
```

Blocked paths time out rather than being refused, because the packets are silently dropped. The failed `kubectl run` commands end with a message that the Pod terminated with an error; that is the expected result.

## Check your work

- wget from a frontend Pod to backend prints `backend`.
- wget from a frontend Pod to db times out.
- backend resolves `db` and gets `db` back from it, while other destinations time out.

## Clean up

```bash
k delete namespace netpol-lab
k config set-context --current --namespace=default
```

Deleting the namespace removes the app and every policy in it. Keep the cluster: the next lab continues there.
