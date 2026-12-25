# Lab: Set up the GitOps lab: a Codespace, a kind cluster and your gitops-lab repository

**Goal.** Build the workspace every later lab uses: a public GitHub repository called `gitops-lab`, a GitHub Codespace with Docker, kind, kubectl, Helm and the argocd CLI at pinned versions, a local Kubernetes cluster made with kind, and a small app (podinfo) described in Kustomize files. You apply the app once by hand to see it work, then remove it, because from the next lab on only Argo CD changes the cluster.

**Where and cost.** A GitHub Codespace (4 cores) on your own public repository. The cluster runs inside the Codespace, so you need no cloud account and no card. This lab uses about 1 to 2 core hours of the free monthly Codespaces allowance. Time: about 25 minutes.

**Before you start.** You need a GitHub account. Everything else is installed by the files you create below.

## 1. Create the repository

1. On GitHub, open **Repositories > New** (or go to github.com/new).
2. Fill in:
   - **Repository name:** `gitops-lab`
   - **Visibility:** **Public** (Argo CD can then read it without credentials)
   - Tick **Add a README file**.
3. Click **Create repository**.

## 2. Open a Codespace

1. On the repository page, click **Code > Codespaces > ⋯ (More actions) > New with options**.
2. Set **Machine type** to **4-core**, keep the other defaults, and click **Create codespace**.
3. Wait for the editor to open in your browser. The terminal at the bottom starts in `/workspaces/gitops-lab`.

You will add the dev container files next and then rebuild the Codespace, so this first start uses the default image.

## 3. Add the dev container and the tool installer

In the Codespace terminal, create the folders:

```bash
mkdir -p .devcontainer scripts apps/podinfo/base
```

Create `.devcontainer/devcontainer.json`:

```bash
cat > .devcontainer/devcontainer.json <<'EOF'
{
  "name": "gitops-lab",
  "image": "mcr.microsoft.com/devcontainers/base:ubuntu-24.04",
  "hostRequirements": { "cpus": 4 },
  "features": {
    "ghcr.io/devcontainers/features/docker-in-docker:2": {}
  },
  "postCreateCommand": "bash scripts/install-tools.sh",
  "forwardPorts": [8080, 9898]
}
EOF
```

- The **docker-in-docker** feature runs a Docker engine inside the Codespace; kind runs each Kubernetes node as a Docker container.
- `postCreateCommand` runs the installer below once, when the container is built.
- Ports 8080 (the Argo CD UI) and 9898 (podinfo) are forwarded so you can open them in the browser.

Create `scripts/install-tools.sh`, which downloads fixed versions so the labs behave the same for everyone:

```bash
cat > scripts/install-tools.sh <<'EOF'
#!/usr/bin/env bash
# Installs pinned versions of the lab tools into /usr/local/bin.
set -euo pipefail
KUBECTL_VERSION=v1.38.0
HELM_VERSION=v4.2.0
KIND_VERSION=v0.33.0
ARGOCD_VERSION=v3.6.7
cd /tmp
curl -fsSLo kubectl "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl"
sudo install -m 0755 kubectl /usr/local/bin/kubectl
curl -fsSL "https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz" | tar xz
sudo install -m 0755 linux-amd64/helm /usr/local/bin/helm
curl -fsSLo kind "https://kind.sigs.k8s.io/dl/${KIND_VERSION}/kind-linux-amd64"
sudo install -m 0755 kind /usr/local/bin/kind
curl -fsSLo argocd "https://github.com/argoproj/argo-cd/releases/download/${ARGOCD_VERSION}/argocd-linux-amd64"
sudo install -m 0755 argocd /usr/local/bin/argocd
rm -rf kubectl linux-amd64 kind argocd
echo "Tools installed."
EOF
```

Create `scripts/cluster-up.sh`, which creates the cluster only if it isn't there yet. You will run it again whenever the Codespace restarts:

```bash
cat > scripts/cluster-up.sh <<'EOF'
#!/usr/bin/env bash
# Starts the lab's kind cluster, or creates it if it isn't there yet.
set -euo pipefail
up() { kubectl --context kind-gitops-lab get nodes > /dev/null 2>&1; }
if kind get clusters | grep -qx gitops-lab; then
  if ! up; then
    echo "Starting the stopped cluster..."
    docker start gitops-lab-control-plane > /dev/null || true
    for i in $(seq 1 30); do up && break; sleep 5; done
  fi
  if up; then
    echo "Cluster gitops-lab is running."
  else
    echo "Cluster gitops-lab doesn't answer: creating it again (everything in it is lost)."
    kind delete cluster --name gitops-lab
    kind create cluster --name gitops-lab --wait 120s
  fi
else
  kind create cluster --name gitops-lab --wait 120s
fi
kubectl config use-context kind-gitops-lab
kubectl get nodes
EOF
chmod +x scripts/*.sh
```

Commit and push, so the rebuild picks the files up:

```bash
git add .devcontainer scripts
git commit -m "Add the lab dev container and scripts"
git push
```

## 4. Rebuild the Codespace and check the tools

1. Open the Command Palette (**Ctrl+Shift+P**, or **Cmd+Shift+P** on a Mac) and run **Codespaces: Rebuild Container**. Confirm with **Rebuild**.
2. When the editor is back, wait until the terminal shows `Tools installed.` (the post-create step takes a minute or two).
3. Check each tool:

```bash
docker version --format '{{.Server.Version}}'
kind version
kubectl version --client
helm version --short
argocd version --client --short
```

You should see a Docker server version, `kind v0.33.0`, `Client Version: v1.38.0`, `v4.2.0` and `argocd: v3.6.7`. If `docker version` says it can't connect, wait 30 seconds for the Docker engine to start and try again.

## 5. Create the cluster

```bash
./scripts/cluster-up.sh
kubectl get pods -A
```

kind pulls a node image and starts one node; this takes one to two minutes the first time. `kubectl get nodes` should show one node, `gitops-lab-control-plane`, with **STATUS** `Ready`, and `kubectl get pods -A` should list the system pods (CoreDNS, kube-proxy, the storage provisioner) as `Running`.

Check that kubectl talks to the right cluster:

```bash
kubectl config current-context
```

The answer is `kind-gitops-lab`.

## 6. Describe podinfo with Kustomize

podinfo is a small open-source web app that shows its version and a message. You'll deploy it with Argo CD in every section, so describe it once now. Create three files under `apps/podinfo/base/`:

```bash
cat > apps/podinfo/base/kustomization.yaml <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - deployment.yaml
  - service.yaml
EOF

cat > apps/podinfo/base/deployment.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: podinfo
  labels:
    app: podinfo
spec:
  replicas: 1
  selector:
    matchLabels:
      app: podinfo
  template:
    metadata:
      labels:
        app: podinfo
    spec:
      containers:
        - name: podinfo
          image: ghcr.io/stefanprodan/podinfo:7.0.0
          ports:
            - name: http
              containerPort: 9898
          env:
            - name: PODINFO_UI_MESSAGE
              value: "Hello from GitOps"
          readinessProbe:
            httpGet:
              path: /readyz
              port: 9898
          resources:
            requests:
              cpu: 10m
              memory: 32Mi
            limits:
              memory: 128Mi
EOF

cat > apps/podinfo/base/service.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata:
  name: podinfo
  labels:
    app: podinfo
spec:
  selector:
    app: podinfo
  ports:
    - name: http
      port: 9898
      targetPort: 9898
EOF
```

Render it to see the plain YAML Kustomize produces:

```bash
kubectl kustomize apps/podinfo/base
```

You should see a Service and a Deployment printed one after the other.

## 7. Apply it once by hand

This is the only time in the course you change a workload with `kubectl apply`. It shows that the files work. (Until lab 6.1 you will still apply Argo CD's own Application files with kubectl, because nothing manages them yet; from then on, a root app does that from Git too.)

```bash
kubectl create namespace podinfo-manual
kubectl apply -k apps/podinfo/base -n podinfo-manual
kubectl -n podinfo-manual rollout status deployment/podinfo
```

Wait for `deployment "podinfo" successfully rolled out`. Then forward a port and ask the app for its details:

```bash
kubectl -n podinfo-manual port-forward svc/podinfo 9898:9898 &
sleep 2
curl -s localhost:9898
```

The JSON answer includes `"version": "7.0.0"` and `"message": "Hello from GitOps"`. You can also open the **Ports** tab in the Codespace, find port **9898** and click the globe icon to see podinfo's web page.

Stop the port-forward:

```bash
kill %1
```

## 8. Remove it and push

Delete what you applied by hand, so nothing in the cluster was created outside Git:

```bash
kubectl delete -k apps/podinfo/base -n podinfo-manual
kubectl delete namespace podinfo-manual
```

Commit and push the app:

```bash
git add apps
git commit -m "Add podinfo base manifests"
git push
```

From now on, the rule is simple: you change Git, and Argo CD changes the cluster.

## If the Codespace restarts

Stopping a Codespace keeps your files and, usually, the kind cluster's node container, but the container is stopped. After a break, run `./scripts/cluster-up.sh`: it starts the node again, and the cluster comes back with everything in it. If it says it had to create the cluster again, the cluster is empty: follow "Rebuilding after a restart" in the Clean up section of lab 2.1.

## Check your work

- `kubectl get nodes` shows one `Ready` node, and `kubectl config current-context` is `kind-gitops-lab`.
- The five tools printed their versions in step 4.
- podinfo answered with version 7.0.0 on the forwarded port in step 7.
- On GitHub, your `gitops-lab` repository contains `.devcontainer/devcontainer.json`, `scripts/cluster-up.sh`, `scripts/install-tools.sh` and `apps/podinfo/base/`.

## Clean up

Nothing to delete yet: keep the repository, the Codespace and the kind cluster for the next lab. Stop the Codespace when you take a break (**Codespaces > ⋯ > Stop codespace** on github.com/codespaces), which keeps your files; you'll recreate the cluster with `./scripts/cluster-up.sh` after a restart. Delete the Codespace only after the last lab. Everything here fits in the free monthly Codespaces allowance.
