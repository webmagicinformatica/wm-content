# A GitOps lab: kind, kubectl, Helm, the argocd CLI and a Git repository

You want to practise GitOps, but a managed Kubernetes cluster costs money every hour and a shared company cluster is not a place to break things on purpose. You need a cluster you can create in a minute, wreck, and recreate, plus a Git repository that an agent inside that cluster can read. Everything here is free.

## The pieces

| Piece | What it does |
|---|---|
| **kind** | Runs a Kubernetes cluster inside Docker containers ("Kubernetes in Docker") |
| **Docker** | The container engine kind needs |
| **kubectl** | The Kubernetes command-line tool |
| **Helm** | Renders and installs Helm charts; handy for comparing with what Argo CD renders |
| **argocd CLI** | Logs in to Argo CD and manages applications from the terminal |
| **A Git repository** | The source of truth the in-cluster agent reads |

## Where to run it: a laptop or a Codespace

kind needs Docker and a few gigabytes of memory. On a laptop with 16 GB or more, Docker Desktop or Docker Engine is enough. If your laptop is small, use a **GitHub Codespace**: a cloud machine with an editor and a terminal in your browser. Choose a machine with **4 cores and 16 GB of memory**; that runs kind, Argo CD and a few sample apps comfortably.

A **dev container** file (`.devcontainer/devcontainer.json`) in the repository describes the Codespace: the base image, Docker-in-Docker, and the tools with pinned versions. Everyone who opens the repository gets the same setup.

```json
{
  "name": "gitops-lab",
  "image": "mcr.microsoft.com/devcontainers/base:ubuntu",
  "features": {
    "ghcr.io/devcontainers/features/docker-in-docker:2": {},
    "ghcr.io/devcontainers/features/kubectl-helm-minikube:1": { "minikube": "none" }
  },
  "hostRequirements": { "cpus": 4, "memory": "16gb" },
  "postCreateCommand": "bash scripts/install-tools.sh"
}
```

The install script downloads kind and the argocd CLI at fixed versions from their official release pages.

## Creating the cluster

```bash
kind create cluster --name gitops-lab
kubectl cluster-info --context kind-gitops-lab
kubectl get nodes
```

kind writes a kubeconfig context called `kind-gitops-lab`, so `kubectl` talks to the new cluster at once. One node is enough for learning. A cluster inside a Codespace **does not survive a restart** of the Codespace, so keep the create command in a small script (for example `scripts/cluster-up.sh`) and run it again after a restart; it takes about a minute.

## The Git repository

Argo CD runs **inside** the cluster and pulls from Git. The simplest lab setup is a **public** repository on GitHub that you own: the agent can read it without credentials, and you can push changes and open pull requests. Two rules follow:

- **Never commit a real secret** (password, token, private key) to it. Use the encrypted or referenced secrets you will meet when secrets are covered.
- Keep the layout tidy from the start: `apps/` for manifests, `argocd/` for Argo CD's own resources, `scripts/` for helpers.

A private repository works too; Argo CD then needs a read-only credential stored as a repository Secret.

## Reaching web UIs safely

Argo CD's web UI and your apps run inside the cluster. Reach them with a port-forward, not by exposing them to the internet:

```bash
kubectl port-forward svc/argocd-server -n argocd 8080:443
```

In a Codespace the **Ports** panel then offers the forwarded port as a private link that only you can open.

## Cost and tidiness

- A Codespace is free within the monthly allowance for personal accounts; **stop** it when you take a break, because a running Codespace uses the allowance.
- `kind delete cluster --name gitops-lab` removes the cluster completely.
- Delete the Codespace when you have finished; the repository stays on GitHub.

## Worked example: from nothing to a working cluster

1. Create a public repository `gitops-lab` with a README.
2. Add `.devcontainer/devcontainer.json` and `scripts/install-tools.sh`, commit and push.
3. Open **Code > Codespaces > Create codespace on main**, choosing 4 cores.
4. In the terminal: `kind create cluster --name gitops-lab`, then `kubectl get nodes` shows one `Ready` node.
5. `argocd version --client` and `helm version` print their versions.

## Try it

1. Install kind (or open a Codespace that has Docker).
2. Run `kind create cluster --name try-gitops` and `kubectl get pods -A` to see the system pods.
3. Run `kubectl create deployment hello --image=nginx` and `kubectl get pods` to see it start.
4. Clean up: `kind delete cluster --name try-gitops`.

## Common mistakes

- Choosing a 2-core Codespace: Argo CD and kind then run slowly or run out of memory.
- Forgetting that the cluster is gone after the Codespace restarts, and debugging an empty kubeconfig.
- Exposing the Argo CD UI with a public port instead of a private port-forward.
- Committing a kubeconfig or a token to the repository.

## Key terms

- **kind:** a tool that runs Kubernetes nodes as Docker containers.
- **Dev container:** a file that defines a reproducible development environment for Codespaces and editors.
- **Context:** a named cluster and user in your kubeconfig file that kubectl uses.
- **Port-forward:** a tunnel from a local port to a service inside the cluster.
