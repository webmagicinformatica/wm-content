# Lab: Set up your platform lab: a kind cluster and a service to run

## Goal

Build the lab environment you'll use for the rest of the path: your own repository `platform-lab`, opened in a GitHub Codespace, with a small Kubernetes cluster made by kind and a demo web service, podinfo, running in it. You'll call the service, read its metrics, and write down the promise it makes to its users.

## Where and cost

- **Where:** a GitHub Codespace on your own repository. Everything runs inside it: Docker, kind, kubectl, Helm, Node.js and k6 (run from its container image).
- **Time:** about 35 minutes, most of it waiting for the Codespace to build the first time.
- **Cost:** free within the monthly Codespaces hours included with a personal GitHub account. A 4-core machine uses those hours twice as fast as a 2-core one, so **stop the Codespace** whenever you take a break. No cloud account or card is needed.

## Before you start

- A GitHub account, signed in at github.com.
- A desktop browser. The Codespace opens VS Code in the browser.

## Create the repository

1. On github.com, select **+** (top right) > **New repository**.
2. Fill in:
   - **Repository name:** `platform-lab`
   - **Visibility:** Private (or Public if you want to share your work)
   - **Add README:** On
3. Select **Create repository**.

## Open a Codespace

1. On the repository page, select **Code** > **Codespaces** tab > **...** (three dots) > **New with options**.
2. Set **Machine type** to **4-core**, keep the other defaults, and select **Create codespace**.
3. Wait until VS Code opens in the browser with a terminal at the bottom (**Terminal > New Terminal** if you don't see one).

This first Codespace uses GitHub's default image. Next you add the lab's own configuration and rebuild it.

## Add the lab files

In the Codespace terminal, run each block as shown. Each one writes one file.

The dev container definition (Docker inside the Codespace, kubectl, Helm, Node.js 24 and Python):

```bash
mkdir -p .devcontainer scripts apps/podinfo
cat > .devcontainer/devcontainer.json <<'EOF'
{
  "name": "platform-lab",
  "image": "mcr.microsoft.com/devcontainers/base:ubuntu",
  "features": {
    "ghcr.io/devcontainers/features/docker-in-docker:2": {},
    "ghcr.io/devcontainers/features/kubectl-helm-minikube:1": { "minikube": "none" },
    "ghcr.io/devcontainers/features/node:1": { "version": "24" },
    "ghcr.io/devcontainers/features/python:1": {}
  },
  "hostRequirements": { "cpus": 4 },
  "postCreateCommand": "bash scripts/setup.sh",
  "forwardPorts": [3000, 7007, 9898]
}
EOF
```

The setup script installs kind, the tool that runs a Kubernetes cluster inside Docker containers:

```bash
cat > scripts/setup.sh <<'EOF'
#!/usr/bin/env bash
# Installs the lab tools that the dev container features don't provide.
set -euo pipefail
if ! command -v kind >/dev/null; then
  arch=$(dpkg --print-architecture)   # amd64 or arm64
  curl -fsSLo /tmp/kind "https://github.com/kubernetes-sigs/kind/releases/latest/download/kind-linux-${arch}"
  sudo install -m 0755 /tmp/kind /usr/local/bin/kind
fi
chmod +x scripts/*.sh
kind version
kubectl version --client
helm version --short
EOF
```

The cluster script creates a cluster called `platform-lab` with one control plane and two worker nodes:

```bash
cat > scripts/cluster.sh <<'EOF'
#!/usr/bin/env bash
# Creates the kind cluster used by every lab.
set -euo pipefail
if kind get clusters | grep -qx platform-lab; then
  # After a Codespace restart, start the existing node containers again
  docker start $(docker ps -aq --filter label=io.x-k8s.kind.cluster=platform-lab) >/dev/null
  echo "Cluster platform-lab already exists; nodes started"
else
  cat <<'KIND' | kind create cluster --name platform-lab --wait 120s --config -
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
  - role: control-plane
  - role: worker
  - role: worker
KIND
fi
kubectl get nodes
EOF
```

The reset script deletes the cluster and everything the labs created in it:

```bash
cat > scripts/reset.sh <<'EOF'
#!/usr/bin/env bash
# Deletes the kind cluster and everything in it. Your files in Git stay.
set -euo pipefail
kind delete cluster --name platform-lab
EOF
```

A small helper runs k6 load tests from the official k6 container image, so there's nothing else to install:

```bash
cat > scripts/k6.sh <<'EOF'
#!/usr/bin/env bash
# Usage: scripts/k6.sh load/smoke.js [more k6 run options]
set -euo pipefail
script="$1"; shift
exec docker run --rm -i --network host grafana/k6 run "$@" - < "$script"
EOF
```

Commit the files so the rebuild uses them:

```bash
git add . && git commit -m "Lab environment" && git push
```

## Rebuild the Codespace

1. Open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on a Mac).
2. Type and select **Codespaces: Rebuild Container**, then confirm **Rebuild**.
3. Wait a few minutes. When the terminal shows the versions of kind, kubectl and Helm from `scripts/setup.sh`, the environment is ready.

## Create the cluster

```bash
bash scripts/cluster.sh
```

The first run downloads the node image, so it takes a couple of minutes. It ends with three nodes, `platform-lab-control-plane`, `platform-lab-worker` and `platform-lab-worker2`, all with STATUS `Ready`.

## Deploy podinfo

podinfo is a small open-source web service built for demos. Write its manifests:

```bash
cat > apps/podinfo/podinfo.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: demo
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: podinfo
  namespace: demo
  labels:
    app.kubernetes.io/name: podinfo
spec:
  replicas: 2
  selector:
    matchLabels:
      app.kubernetes.io/name: podinfo
  template:
    metadata:
      labels:
        app.kubernetes.io/name: podinfo
    spec:
      containers:
        - name: podinfo
          image: ghcr.io/stefanprodan/podinfo:7.1.0
          ports:
            - name: http
              containerPort: 9898
          readinessProbe:
            httpGet:
              path: /readyz
              port: http
          livenessProbe:
            httpGet:
              path: /healthz
              port: http
          resources:
            requests:
              cpu: 100m
              memory: 64Mi
            limits:
              memory: 128Mi
---
apiVersion: v1
kind: Service
metadata:
  name: podinfo
  namespace: demo
  labels:
    app.kubernetes.io/name: podinfo
spec:
  selector:
    app.kubernetes.io/name: podinfo
  ports:
    - name: http
      port: 9898
      targetPort: http
EOF
kubectl apply -f apps/podinfo/podinfo.yaml
kubectl rollout status deploy/podinfo -n demo
```

The rollout status ends with `deployment "podinfo" successfully rolled out`.

Open a **second terminal** (the **+** in the terminal panel) and forward a local port to the Service. Leave it running:

```bash
kubectl port-forward -n demo svc/podinfo 9898:9898
```

## Call the service

Back in the first terminal:

```bash
curl -s localhost:9898/
curl -s localhost:9898/healthz
curl -s localhost:9898/readyz
curl -s -o /dev/null -w "%{http_code}\n" localhost:9898/status/500
time curl -s localhost:9898/delay/2
```

- `/` returns JSON with `hostname`, `version` and a `message`.
- `/healthz` and `/readyz` return `{"status": "OK"}`: these are what the liveness and readiness probes call.
- `/status/500` prints `500`: podinfo answers with whatever status code you ask for, which later labs use to simulate failures.
- `/delay/2` takes about two seconds: it simulates a slow response.

Now read the metrics Prometheus will scrape:

```bash
curl -s localhost:9898/metrics | grep http_request_duration_seconds | head -20
```

You see `http_request_duration_seconds_bucket` lines with `method`, `path` and `status` labels, plus `_sum` and `_count` lines. That histogram is the raw material for the availability and latency SLIs you'll write later.

## Write the promise

Create `PROMISE.md` with one sentence that says what podinfo's users expect, for example:

```bash
echo "Users can load the podinfo home page successfully and quickly, at any time of day." > PROMISE.md
git add . && git commit -m "podinfo and its promise" && git push
```

Later labs turn this sentence into SLIs and SLOs.

## Check your work

- `kubectl get pods -n demo` shows two `podinfo` pods with STATUS `Running` and READY `1/1`.
- `curl localhost:9898/` returns podinfo's JSON.
- `curl localhost:9898/metrics` shows `http_request_duration_seconds_bucket` lines.

## Clean up

Keep the cluster and podinfo: the next labs build on them. Stop the port-forward with **Ctrl+C** when you finish, and stop the Codespace when you take a break (**Code** > **Codespaces** > **...** > **Stop codespace** on the repository page). Stopping keeps your files. When you come back, run `bash scripts/cluster.sh` again: it restarts the cluster's node containers. If anything gets into a bad state, `bash scripts/reset.sh` deletes the cluster, and `bash scripts/cluster.sh` plus `kubectl apply -f apps/podinfo/podinfo.yaml` brings it back.
