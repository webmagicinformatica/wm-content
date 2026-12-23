# Lab: Create a kind cluster and fork the Argo CD example apps

## Goal

Build the lab you will use for every Argo lab that follows: a local Kubernetes cluster called `argo-lab`, your own fork of the Argo CD example apps, and the three Argo command-line tools.

## Where and cost

- **Where:** a local kind Kubernetes cluster on your own computer (Docker Desktop or Docker Engine), or in a GitHub Codespace.
- **Time:** about 15 minutes.
- **Cost:** free. kind, kubectl and the Argo tools are open source. A GitHub account is free. If you use a Codespace, GitHub includes some free monthly usage; check the current GitHub pricing page and stop the Codespace when you are not using it.

## Before you start

- A GitHub account.
- A computer with at least 4 CPUs and 8 GB of memory free for Docker, or a browser for a Codespace.
- A terminal. The commands below are for Linux and macOS (on Windows, use WSL 2).

## Step 1: Install Docker, kind and kubectl

1. Install Docker Desktop or Docker Engine from the official Docker documentation. In Docker Desktop, open **Settings > Resources** and set **CPU limit** to at least 4 and **Memory limit** to at least 8 GB, then select **Apply & restart**.
   *Codespace instead:* open your fork (Step 3) on GitHub, select **Code > Codespaces > Create codespace on master**, and run the commands below in its terminal. Docker is already there.
2. Check Docker:

   ```bash
   docker version
   ```

   You should see both a **Client** and a **Server** section. If the server part is missing, Docker isn't running.
3. Install kind by following the kind **Quick Start** page (it shows the download for the current release). On macOS, or if Go is installed:

   ```bash
   brew install kind                 # macOS
   go install sigs.k8s.io/kind@latest  # any system with Go
   ```

4. Install kubectl from the Kubernetes documentation. On macOS run `brew install kubectl`. On Linux (x86-64):

   ```bash
   curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
   sudo install -m 0755 kubectl /usr/local/bin/kubectl
   ```

5. Create the cluster:

   ```bash
   kind create cluster --name argo-lab
   ```

   kind pulls a node image, starts one container and prints `Set kubectl context to "kind-argo-lab"`. This takes a minute or two.

## Step 2: Check the cluster

1. Confirm kubectl points at the new cluster:

   ```bash
   kubectl config current-context
   ```

   Expected output: `kind-argo-lab`.
2. List the nodes:

   ```bash
   kubectl get nodes
   ```

   You should see one node, `argo-lab-control-plane`, with **STATUS** `Ready`. If it says `NotReady`, wait 30 seconds and run the command again.
3. List every pod:

   ```bash
   kubectl get pods -A
   ```

   You should see the system pods in `kube-system` (coredns, etcd, kindnet, kube-apiserver, kube-controller-manager, kube-proxy, kube-scheduler) and `local-path-provisioner` in `local-path-storage`, all `Running`.

## Step 3: Fork and clone the example apps

1. In your browser, open `https://github.com/argoproj/argocd-example-apps`.
2. Select **Fork** (top right). On the **Create a new fork** page:
   - **Owner:** your GitHub account
   - **Repository name:** `argocd-example-apps`
   - Leave **Copy the `master` branch only** ticked.
3. Select **Create fork**. GitHub opens `https://github.com/<your-user>/argocd-example-apps`.
4. Clone your fork (replace `my-org` with your GitHub user name):

   ```bash
   git clone https://github.com/my-org/argocd-example-apps.git
   cd argocd-example-apps
   ls
   ```

5. Look at the folders the labs use:

   ```bash
   ls guestbook helm-guestbook kustomize-guestbook sync-waves apps
   ```

   - `guestbook` holds plain YAML: `guestbook-ui-deployment.yaml` and `guestbook-ui-svc.yaml`.
   - `helm-guestbook` is a Helm chart, with `Chart.yaml`, `values.yaml` and `templates`.
   - `kustomize-guestbook` has a `kustomization.yaml`.
   - `sync-waves` has one `manifests.yaml` with resources ordered by sync waves.
   - `apps` is an app of apps: a Helm chart whose `templates/applications.yaml` creates other Applications.

## Step 4: Install the Argo command-line tools

Install each tool from its official install page. On macOS:

```bash
brew install argocd argo
brew install argoproj/tap/kubectl-argo-rollouts
```

On Linux (x86-64):

```bash
# Argo CD CLI
curl -sSL -o argocd-linux-amd64 https://github.com/argoproj/argo-cd/releases/latest/download/argocd-linux-amd64
sudo install -m 555 argocd-linux-amd64 /usr/local/bin/argocd
rm argocd-linux-amd64

# Argo Workflows CLI
curl -sLO https://github.com/argoproj/argo-workflows/releases/latest/download/argo-linux-amd64.gz
gunzip argo-linux-amd64.gz
chmod +x argo-linux-amd64
sudo mv argo-linux-amd64 /usr/local/bin/argo

# Argo Rollouts kubectl plugin
curl -LO https://github.com/argoproj/argo-rollouts/releases/latest/download/kubectl-argo-rollouts-linux-amd64
chmod +x kubectl-argo-rollouts-linux-amd64
sudo mv kubectl-argo-rollouts-linux-amd64 /usr/local/bin/kubectl-argo-rollouts
```

Print each version:

```bash
argocd version --client
argo version
kubectl argo rollouts version
```

Each command prints a version number and build details. `argocd version --client` only checks the CLI, because there is no Argo CD server yet.

## Check your work

You are done when all of these are true:

- `kubectl get nodes` shows one `Ready` node, and `kubectl config current-context` prints `kind-argo-lab`.
- Your fork exists at `https://github.com/<your-user>/argocd-example-apps`.
- `argocd version --client`, `argo version` and `kubectl argo rollouts version` each print a version.

## Clean up

Nothing to delete yet: keep the cluster and the fork for the labs that follow. If you restart your computer, start Docker again and the kind cluster comes back. At the very end of the study path, delete the cluster:

```bash
kind delete cluster --name argo-lab
```

If you used a Codespace, stop it now from **Code > Codespaces** (select **...** next to it, then **Stop codespace**) so it doesn't use your free hours.
