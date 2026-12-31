# Lab: Kubernetes networking on a kind cluster

**Goal:** run a two-node Kubernetes cluster in your Codespace, follow traffic from Pod to Pod, through a ClusterIP Service and a NodePort, read cluster DNS, and lock the app down with NetworkPolicies.

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 35 minutes. Free within your monthly Codespaces allowance. kind ("Kubernetes in Docker") runs each node as a Docker container.

**Before you start:** open the Codespace and run `scripts/reset.sh`, so the cluster has the machine's memory to itself. Install `kind` and `kubectl` (latest releases):

```bash
curl -fsSLo kind https://github.com/kubernetes-sigs/kind/releases/latest/download/kind-linux-amd64
sudo install -m 0755 kind /usr/local/bin/kind
curl -fsSLO "https://dl.k8s.io/release/$(curl -fsSL https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -m 0755 kubectl /usr/local/bin/kubectl
rm kind kubectl
kind version
kubectl version --client
```

Both print a version line.

## Create the cluster and deploy two apps

1. Create the cluster definition: one control-plane node, one worker, and port 30080 on the control-plane container mapped to port 30080 of the Codespace:

```bash
mkdir -p k8s
cat > k8s/kind.yaml <<'EOF'
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
name: netlab
nodes:
  - role: control-plane
    extraPortMappings:
      - containerPort: 30080
        hostPort: 30080
        protocol: TCP
  - role: worker
EOF
kind create cluster --config k8s/kind.yaml
kubectl get nodes -o wide
```

Creating the cluster takes a minute or two and ends with `Have a nice day`. `kubectl get nodes` shows `netlab-control-plane` and `netlab-worker`, both `Ready`, each with an `INTERNAL-IP` on Docker's `kind` network.

2. Create the apps: `web`, two replicas of a small server that echoes its own name and IP, spread over both nodes; and two client Pods, `client` (label `role=client`) and `other` (label `role=other`):

```bash
cat > k8s/apps.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      tolerations:
        - key: node-role.kubernetes.io/control-plane
          operator: Exists
          effect: NoSchedule
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: kubernetes.io/hostname
          whenUnsatisfiable: DoNotSchedule
          labelSelector:
            matchLabels:
              app: web
      containers:
        - name: whoami
          image: traefik/whoami
          ports:
            - containerPort: 80
---
apiVersion: v1
kind: Pod
metadata:
  name: client
  labels:
    role: client
spec:
  containers:
    - name: curl
      image: curlimages/curl
      command: ["sleep", "86400"]
---
apiVersion: v1
kind: Pod
metadata:
  name: other
  labels:
    role: other
spec:
  containers:
    - name: curl
      image: curlimages/curl
      command: ["sleep", "86400"]
EOF
kubectl apply -f k8s/apps.yaml
kubectl wait --for=condition=Ready pod --all --timeout=180s
kubectl get pods -o wide
```

The toleration lets one `web` Pod run on the control-plane node, and the spread constraint puts the two replicas on different nodes. The table shows every Pod with its own `IP` from the Pod range (kind uses `10.244.0.0/16` by default, one `/24` per node) and its `NODE`.

## Pod to Pod, then a ClusterIP Service

1. Curl the `web` Pod on the other node from `client`, by IP:

```bash
kubectl get pods -l app=web -o wide
kubectl exec client -- curl -s http://<web Pod IP on the other node>
```

Replace the placeholder with the IP of the `web` Pod whose `NODE` differs from `client`'s. The answer starts with `Hostname: web-...` and lists the Pod's IP: one Pod reached another on a different node directly, with no NAT. That is the Kubernetes network model.

2. Create a ClusterIP Service and call it by name:

```bash
kubectl expose deployment web --port 80 --name web
kubectl get service web
for i in 1 2 3 4; do kubectl exec client -- curl -s http://web | grep Hostname; done
```

The Service has a `CLUSTER-IP` from the Service range (kind uses `10.96.0.0/16` by default). The four answers come from both `web` Pods: kube-proxy spreads connections to the Service address over its endpoints.

3. Read the EndpointSlice behind it:

```bash
kubectl get endpointslices -l kubernetes.io/service-name=web
```

The `ENDPOINTS` column lists the two `web` Pod IPs on port 80. Those are the real destinations; the cluster IP is only a virtual address.

## Cluster DNS

1. Look up the Service from a Pod and read the Pod's resolver settings:

```bash
kubectl exec client -- nslookup web
kubectl exec client -- cat /etc/resolv.conf
```

`nslookup` answers `Name: web.default.svc.cluster.local` with the Service's cluster IP; the server is the cluster DNS Service (`10.96.0.10` in kind). The `nslookup` in this image also tries the other search domains, so you may see `NXDOMAIN` lines for those names and a final `exit code 1`; the answer is still correct. `resolv.conf` shows `search default.svc.cluster.local svc.cluster.local cluster.local`, `nameserver 10.96.0.10` and `options ndots:5`. The search list is why the short name `web` works inside the `default` namespace; from another namespace you would use `web.default`.

## A NodePort from the Codespace

1. Expose the app on port 30080 of every node:

```bash
cat > k8s/nodeport.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata:
  name: web-nodeport
spec:
  type: NodePort
  selector:
    app: web
  ports:
    - port: 80
      targetPort: 80
      nodePort: 30080
EOF
kubectl apply -f k8s/nodeport.yaml
curl -s http://localhost:30080 | head -3
```

The answer comes from a `web` Pod. The path: the Codespace's port 30080, the port mapping in `kind.yaml`, port 30080 on the control-plane node, kube-proxy, a `web` Pod.

## NetworkPolicies

1. Apply a default-deny ingress policy for the namespace and try again:

```bash
cat > k8s/deny.yaml <<'EOF'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
spec:
  podSelector: {}
  policyTypes:
    - Ingress
EOF
kubectl apply -f k8s/deny.yaml
kubectl exec client -- curl -s -m 3 http://web
```

The curl fails after three seconds with `command terminated with exit code 28` (a timeout). An empty `podSelector` selects every Pod in the namespace, and with no ingress rules nothing may connect to them. kind's default network plugin, kindnet, enforces NetworkPolicies in current kind releases; with a plugin that doesn't, the policy would be accepted and change nothing.

2. Allow only Pods labelled `role=client` to reach `web` on port 80:

```bash
cat > k8s/allow-client.yaml <<'EOF'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-client-to-web
spec:
  podSelector:
    matchLabels:
      app: web
  policyTypes:
    - Ingress
  ingress:
    - from:
        - podSelector:
            matchLabels:
              role: client
      ports:
        - protocol: TCP
          port: 80
EOF
kubectl apply -f k8s/allow-client.yaml
kubectl exec client -- curl -s -m 3 http://web | grep Hostname
kubectl exec other -- curl -s -m 3 http://web
```

`client` gets an answer again; `other` still times out with exit code 28. Policies add up: the deny policy allows nothing, the second allows one source, and the Pod accepts the union. The NodePort from the Codespace now times out too (`curl -s -m 3 http://localhost:30080`), because that traffic doesn't come from a `role=client` Pod.

## Check your work

- `client` reaches the Service by its DNS name `web`.
- Before the policies, `curl http://localhost:30080` answers from the Codespace.
- After the policies, only the `role=client` Pod can reach the app.

## Clean up

1. Delete the cluster: `kind delete cluster --name netlab`. It removes both node containers.
2. Keep the files in `k8s/` for reference. Stop the Codespace when you take a break; `scripts/reset.sh` removes every namespace and container the labs made, and deletes the `netlab` cluster if it still exists.
