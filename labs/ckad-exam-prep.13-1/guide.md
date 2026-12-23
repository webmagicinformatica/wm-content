# Lab: Fix a broken Service and lock traffic down with NetworkPolicies

**Goal:** find and fix the two classic reasons a Service sends traffic nowhere (a wrong selector and a wrong targetPort), then lock a three-tier app down with NetworkPolicies: deny all incoming traffic by default, allow only frontend to backend and backend to db, and limit what backend may call out to. Prove every allowed and blocked path.

**Where and cost:** your own computer. Free. About 25 minutes. NetworkPolicies are only enforced by a network plugin that supports them, so this lab uses a second, small kind cluster with Calico instead of kind's default plugin. It needs about 2 GB of extra memory while it runs, and internet access to download Calico.

**Before you start:** your `ckad` cluster from lab 01-1 can keep running. You build a second cluster here and switch back at the end.

```bash
mkdir -p ~/ckad/lab13 && cd ~/ckad/lab13
```

## Step 1: A second kind cluster with Calico

1. Write the cluster config. It turns off kind's default network plugin and sets the Pod address range Calico uses by default:

   ```bash
   cat > kind-netpol.yaml <<'EOF'
   kind: Cluster
   apiVersion: kind.x-k8s.io/v1alpha4
   name: ckad-netpol
   networking:
     disableDefaultCNI: true
     podSubnet: 192.168.0.0/16
   nodes:
   - role: control-plane
   - role: worker
   EOF
   kind create cluster --config kind-netpol.yaml
   kubectl config current-context
   kubectl get nodes
   ```

   The context is now `kind-ckad-netpol`. Both nodes say `NotReady`: there is no network plugin yet.

2. Install Calico from its release manifest. Check the Calico documentation (docs.tigera.io, "Calico Open Source", install on kind or with manifests) for the current version and put it in `CALICO_VERSION`; the commands are the same for any recent release:

   ```bash
   CALICO_VERSION=v3.28.0
   kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/${CALICO_VERSION}/manifests/calico.yaml
   kubectl -n kube-system rollout status daemonset/calico-node --timeout=300s
   kubectl wait --for=condition=Ready nodes --all --timeout=300s
   ```

   The apply creates many objects (custom resource definitions, the `calico-node` DaemonSet and `calico-kube-controllers`). After a minute or two both nodes are `Ready`.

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
           image: busybox:1.36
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
           image: busybox:1.36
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
           image: busybox:1.36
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

   The wget times out: the Service exists, but it sends traffic nowhere.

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
k run t1 --rm -it --restart=Never --image=busybox:1.36 --labels=app=frontend -- wget -qO- -T 3 http://backend:8080
# frontend -> db: blocked, "download timed out"
k run t2 --rm -it --restart=Never --image=busybox:1.36 --labels=app=frontend -- wget -qO- -T 3 http://db:5432
# unlabelled Pod -> backend: blocked, "download timed out"
k run t3 --rm -it --restart=Never --image=busybox:1.36 -- wget -qO- -T 3 http://backend:8080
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
kind delete cluster --name ckad-netpol
kubectl config use-context kind-ckad
k config set-context --current --namespace=default
kubectl get nodes
```

Deleting the second cluster frees its memory; you can recreate it any time from `kind-netpol.yaml`. The last command shows the three `ckad` nodes again: the next lab continues there.
