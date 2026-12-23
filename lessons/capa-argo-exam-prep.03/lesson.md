# Your Argo lab: kind, kubectl, the Argo CLIs and a Git repository

Reading about a sync wave is one thing. Watching Argo CD apply your database before your backend, because you changed one annotation in Git, is what makes it stick. For that you need a cluster you can break and rebuild, a Git repository you control, and a few command-line tools. All of it is free and runs on your own computer.

## kind: a Kubernetes cluster inside Docker

**kind** (Kubernetes IN Docker) runs each Kubernetes node as a Docker container on your computer. One command creates a real, conformant cluster in a minute or two; one command deletes it.

Why kind suits the Argo labs:

- **Free and local.** No cloud account, no bill, nothing left running in someone's data centre.
- **Disposable.** If you break the cluster, delete it and create a new one.
- **Real Kubernetes.** The Argo projects install exactly as they would on any other cluster.

If your laptop is small, a **GitHub Codespace** works too. It is a cloud development machine in your browser with Docker already installed, and GitHub includes some free monthly usage. Check the current GitHub pricing page for the limits, and stop the Codespace when you are not using it.

## The tools

| Tool | What it is for |
|---|---|
| Docker | Runs the kind node containers |
| kind | Creates and deletes the cluster |
| kubectl | Talks to any Kubernetes cluster |
| `argocd` | The Argo CD command-line tool |
| `argo` | The Argo Workflows command-line tool |
| `kubectl argo rollouts` | The Argo Rollouts plugin for kubectl, with a dashboard |

Argo Events has no separate CLI; you work with it through `kubectl`. Install each tool from its official documentation, which always has the current version and the right download for your operating system.

## Resources

Give Docker at least **4 CPUs and 8 GB of memory** (in Docker Desktop: Settings > Resources). Argo CD and Argo Workflows with its MinIO artifact store are the heaviest. When you finish a project's part of the study path, delete its namespace, for example `kubectl delete namespace argo`, to free memory for the next one.

## A Git repository you own

Argo CD deploys from Git. To see it react to a change, you must be able to **push commits** to the repository it watches. So you fork `argoproj/argocd-example-apps` on GitHub. Your fork is your own copy, and the folders the labs use are already there:

- `guestbook`: plain YAML manifests
- `helm-guestbook`: a Helm chart
- `kustomize-guestbook`: a Kustomize setup
- `sync-waves`: resources ordered with sync waves
- `apps`: an app of apps, a parent Application that creates other Applications

## Reaching the UIs with port-forward

Each Argo project has a web UI running as a Service inside the cluster. You reach it with `kubectl port-forward`, which opens a tunnel from a port on **localhost** to the Service:

```bash
kubectl port-forward svc/argocd-server -n argocd 8080:443
kubectl -n argo port-forward service/argo-server 2746:2746
kubectl argo rollouts dashboard
```

Then open `https://localhost:8080` for Argo CD, `https://localhost:2746` for Argo Workflows and `http://localhost:3100` for the Rollouts dashboard. Your browser warns about the self-signed certificate on the first two; that is expected on a lab cluster.

By default, port-forward listens only on your own computer, so nobody on the internet or your network can reach the UI. The labs never use a LoadBalancer, a public Ingress or `--address 0.0.0.0`. An exposed Argo CD with a default admin password is a real security risk.

## Worked example: the lab in four commands

```bash
kind create cluster --name argo-lab
kubectl get nodes
kubectl config current-context

git clone https://github.com/my-org/argocd-example-apps.git
ls argocd-example-apps
```

The first command creates the cluster and switches kubectl to it. `kubectl get nodes` then shows one node, `argo-lab-control-plane`, with the status `Ready`. The next command prints `kind-argo-lab`, the context name kind gives the cluster. Then you clone your fork (replace `my-org` with your GitHub user name) and list its folders.

## Try it

1. Install Docker and kind, then run `kind create cluster --name argo-lab`.
2. Run `kubectl get nodes` and check that one node shows `Ready`.
3. Fork `argoproj/argocd-example-apps` on GitHub and clone your fork.
4. Keep the cluster and the fork for the labs that follow. When you have finished the whole study path, clean up with `kind delete cluster --name argo-lab`.

## Common mistakes

- **Deploying from someone else's repository.** You can't push to `argoproj/argocd-example-apps`, so you can't trigger a sync. Use your fork.
- **Too little memory for Docker.** Pods stay `Pending` or restart. Raise Docker's limits and delete namespaces you no longer need.
- **The wrong kubectl context.** If you also use a work cluster, check `kubectl config current-context` before you apply anything.
- **Exposing a UI to get around port-forward.** Keep everything on localhost.
- **Forgetting the clean-up.** A kind cluster keeps using memory until you delete it.

## Key terms

- **kind**: a tool that runs Kubernetes nodes as Docker containers.
- **Context**: the kubectl setting that says which cluster and user to talk to.
- **Fork**: your own copy of a GitHub repository, which you can push to.
- **Port-forward**: a tunnel from a localhost port to a pod or Service in the cluster.
