# Lab: Default deny and least-privilege traffic with NetworkPolicy

## Goal

Lock down a three-tier app so that each pod can talk only to what it needs. You start with every pod able to reach every other pod, apply a default-deny policy, then open DNS, frontend to backend on port 8080 and backend to db on port 5432. You also let the frontend reach the internet but not the cloud metadata address, and finish with a Cilium L7 policy that allows only `GET /api` from frontend to backend.

## Where and cost

- **Where**: your two-node practice cluster (cp1 and worker1). Run every command on cp1 (`multipass shell cp1`).
- **Time**: about 35 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- The cluster from the cluster-build lab is running: `kubectl get nodes` shows both nodes Ready and `cilium status` shows OK.
- Each pod in this lab runs busybox's small web server, so every tier answers HTTP and also has `wget` for testing. The `db` tier listens on 5432 as a stand-in for a database.
- Tests use `wget -T 3`: a blocked connection times out after 3 seconds with `download timed out`.

## Create the app

1. Create the namespaces. `outside` holds a pod used to prove traffic from other namespaces is blocked.

   ```bash
   kubectl create namespace app
   kubectl create namespace outside
   ```

2. Save this as `app.yaml`. It creates three deployments and three Services:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: frontend
     namespace: app
   spec:
     replicas: 1
     selector:
       matchLabels: {app: frontend}
     template:
       metadata:
         labels: {app: frontend}
       spec:
         containers:
         - name: web
           image: busybox:1.36
           command: ["sh", "-c", "mkdir -p /www && echo frontend > /www/index.html && httpd -f -p 8080 -h /www"]
   ---
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: backend
     namespace: app
   spec:
     replicas: 1
     selector:
       matchLabels: {app: backend}
     template:
       metadata:
         labels: {app: backend}
       spec:
         containers:
         - name: web
           image: busybox:1.36
           command: ["sh", "-c", "mkdir -p /www && echo backend > /www/index.html && echo api-ok > /www/api && httpd -f -p 8080 -h /www"]
   ---
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: db
     namespace: app
   spec:
     replicas: 1
     selector:
       matchLabels: {app: db}
     template:
       metadata:
         labels: {app: db}
       spec:
         containers:
         - name: web
           image: busybox:1.36
           command: ["sh", "-c", "mkdir -p /www && echo db > /www/index.html && httpd -f -p 5432 -h /www"]
   ---
   apiVersion: v1
   kind: Service
   metadata: {name: frontend, namespace: app}
   spec:
     selector: {app: frontend}
     ports: [{port: 8080}]
   ---
   apiVersion: v1
   kind: Service
   metadata: {name: backend, namespace: app}
   spec:
     selector: {app: backend}
     ports: [{port: 8080}]
   ---
   apiVersion: v1
   kind: Service
   metadata: {name: db, namespace: app}
   spec:
     selector: {app: db}
     ports: [{port: 5432}]
   ```

3. Apply it, start a test pod in `outside`, and wait until everything is ready:

   ```bash
   kubectl apply -f app.yaml
   kubectl -n outside run probe --image=busybox:1.36 -- sleep 3600
   kubectl -n app wait --for=condition=Available deployment --all --timeout=120s
   kubectl -n outside wait --for=condition=Ready pod/probe --timeout=120s
   ```

## Prove everything is open

4. Run these checks. Each one prints the target's name (`backend`, `db`, `frontend`), because nothing is blocked yet:

   ```bash
   kubectl -n app exec deploy/frontend -- wget -qO- -T 3 http://backend:8080
   kubectl -n app exec deploy/frontend -- wget -qO- -T 3 http://db:5432
   kubectl -n app exec deploy/backend -- wget -qO- -T 3 http://db:5432
   kubectl -n outside exec probe -- wget -qO- -T 3 http://frontend.app:8080
   ```

## Deny everything, then allow what is needed

5. Save this as `policies.yaml`. The first policy selects every pod in `app` and allows nothing, in both directions. The others add the allowed paths; policies add up, so a connection is allowed if any policy allows it at both ends.

   ```yaml
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata: {name: default-deny, namespace: app}
   spec:
     podSelector: {}
     policyTypes: [Ingress, Egress]
   ---
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata: {name: allow-dns, namespace: app}
   spec:
     podSelector: {}
     policyTypes: [Egress]
     egress:
     - to:
       - namespaceSelector:
           matchLabels: {kubernetes.io/metadata.name: kube-system}
         podSelector:
           matchLabels: {k8s-app: kube-dns}
       ports:
       - {protocol: UDP, port: 53}
       - {protocol: TCP, port: 53}
   ---
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata: {name: frontend-to-backend, namespace: app}
   spec:
     podSelector:
       matchLabels: {app: frontend}
     policyTypes: [Egress]
     egress:
     - to:
       - podSelector:
           matchLabels: {app: backend}
       ports:
       - {protocol: TCP, port: 8080}
   ---
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata: {name: backend-from-frontend, namespace: app}
   spec:
     podSelector:
       matchLabels: {app: backend}
     policyTypes: [Ingress, Egress]
     ingress:
     - from:
       - podSelector:
           matchLabels: {app: frontend}
       ports:
       - {protocol: TCP, port: 8080}
     egress:
     - to:
       - podSelector:
           matchLabels: {app: db}
       ports:
       - {protocol: TCP, port: 5432}
   ---
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata: {name: db-from-backend, namespace: app}
   spec:
     podSelector:
       matchLabels: {app: db}
     policyTypes: [Ingress]
     ingress:
     - from:
       - podSelector:
           matchLabels: {app: backend}
       ports:
       - {protocol: TCP, port: 5432}
   ```

6. Apply it and list the policies. You see five.

   ```bash
   kubectl apply -f policies.yaml
   kubectl -n app get networkpolicy
   ```

7. Test again. The first and third commands print `backend` and `db`; the second and fourth time out.

   ```bash
   kubectl -n app exec deploy/frontend -- wget -qO- -T 3 http://backend:8080
   kubectl -n app exec deploy/frontend -- wget -qO- -T 3 http://db:5432
   kubectl -n app exec deploy/backend -- wget -qO- -T 3 http://db:5432
   kubectl -n outside exec probe -- wget -qO- -T 3 http://frontend.app:8080
   ```

## Allow the internet but not the metadata endpoint

8. Save this as `frontend-egress.yaml`. It allows the frontend to reach any address except `169.254.169.254`, where cloud VMs serve their metadata and credentials:

   ```yaml
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata: {name: frontend-internet, namespace: app}
   spec:
     podSelector:
       matchLabels: {app: frontend}
     policyTypes: [Egress]
     egress:
     - to:
       - ipBlock:
           cidr: 0.0.0.0/0
           except:
           - 169.254.169.254/32
   ```

9. Apply it and test. The first command prints the HTML of example.com; the second times out. On your local VMs nothing answers on that address anyway, but on a cloud VM this rule is what keeps a compromised pod away from the node's credentials.

   ```bash
   kubectl apply -f frontend-egress.yaml
   kubectl -n app exec deploy/frontend -- wget -qO- -T 5 http://example.com
   kubectl -n app exec deploy/frontend -- wget -qO- -T 3 http://169.254.169.254/
   ```

## Allow only GET /api with a Cilium L7 policy

10. Save this as `backend-l7.yaml`. It allows frontend to reach backend on 8080 only for `GET /api`:

    ```yaml
    apiVersion: cilium.io/v2
    kind: CiliumNetworkPolicy
    metadata:
      name: backend-l7
      namespace: app
    spec:
      endpointSelector:
        matchLabels:
          app: backend
      ingress:
      - fromEndpoints:
        - matchLabels:
            app: frontend
        toPorts:
        - ports:
          - port: "8080"
            protocol: TCP
          rules:
            http:
            - method: GET
              path: "/api"
    ```

11. Apply it and remove the plain ingress policy for backend. Policies add up, so if the L4 rule stayed, it would still allow every HTTP request. Put backend's egress to db back as its own policy.

    ```bash
    kubectl apply -f backend-l7.yaml
    kubectl -n app delete networkpolicy backend-from-frontend
    cat <<EOF | kubectl apply -f -
    apiVersion: networking.k8s.io/v1
    kind: NetworkPolicy
    metadata: {name: backend-to-db, namespace: app}
    spec:
      podSelector:
        matchLabels: {app: backend}
      policyTypes: [Egress]
      egress:
      - to:
        - podSelector:
            matchLabels: {app: db}
        ports:
        - {protocol: TCP, port: 5432}
    EOF
    ```

12. Test the HTTP rules:

    ```bash
    kubectl -n app exec deploy/frontend -- wget -qO- -T 3 http://backend:8080/api
    kubectl -n app exec deploy/frontend -- wget -qO- -T 3 http://backend:8080/
    kubectl -n app exec deploy/frontend -- wget -qO- -T 3 --post-data=x http://backend:8080/api
    ```

    The first prints `api-ok`. The second and third fail with `server returned error: HTTP/1.1 403 Forbidden`: Cilium's proxy answers and refuses the request instead of letting it reach the app.

## Check your work

- Allowed paths answer: frontend to backend `GET /api` prints `api-ok`, backend to db prints `db`, and frontend reaches example.com.
- Every other path times out: frontend to db, the `outside` pod to frontend, and frontend to 169.254.169.254.
- A POST from frontend to backend gets `403 Forbidden` from the L7 policy.
- `kubectl -n app get networkpolicy,ciliumnetworkpolicy` lists your policies.

## Clean up

Delete both namespaces; the policies and workloads go with them. Keep the cluster.

```bash
kubectl delete namespace app outside
rm -f app.yaml policies.yaml frontend-egress.yaml backend-l7.yaml
```
