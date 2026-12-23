# Installing Argo CD and logging in with the UI and the CLI

You have a Kubernetes cluster and you want Argo CD running on it, with a browser tab open on its dashboard and a terminal that can talk to it. That takes a handful of commands. Knowing what each one does also answers several exam questions: where the first password lives, how you reach the UI, and what the "core" install leaves out.

## Ways to install

| Option | When to use it |
|---|---|
| **Non-HA manifest** (`install.yaml`) | Labs, tests, small setups. One replica of each component. |
| **HA manifest** (`ha/install.yaml`) | Production. More replicas and a highly available Redis. Needs several nodes. |
| **Helm chart** (`argo/argo-cd` from the Argo Helm repository) | When you manage cluster add-ons with Helm and want values files. |
| **Core manifest** (`core-install.yaml`) | Headless clusters: no UI, no API server, no Dex, no notifications. |

All of them install into a namespace, normally `argocd`, and create the custom resource definitions (CRDs) for Application, AppProject and ApplicationSet. The manifests live in the Argo CD repository under `manifests/`. Take the exact URL and any required `kubectl apply` flags from the current getting-started guide, and pin a release version for production rather than using the `stable` branch.

## Install with the manifest

The install creates the namespace and applies the manifest into it:

```bash
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
```

At the time of writing, the guide uses server-side apply because some CRDs are too large for a client-side apply. Check the current documentation before you copy it.

Then wait until every pod is Running and ready:

```bash
kubectl get pods -n argocd
kubectl wait --for=condition=Ready pods --all -n argocd --timeout=300s
```

You should see the API server, the repo server, the application controller, the ApplicationSet controller, the notifications controller, Redis and Dex.

## The initial admin password

Argo CD creates a local user called `admin` with a random password. It stores the password in clear text in the `password` key of the **`argocd-initial-admin-secret`** Secret in the `argocd` namespace. Read it with the CLI or with `kubectl`:

```bash
argocd admin initial-password -n argocd
# or
kubectl -n argocd get secret argocd-initial-admin-secret \
  -o jsonpath='{.data.password}' | base64 -d; echo
```

Change the password as soon as you log in, then delete that Secret. It serves no other purpose, and anyone who can read Secrets in the namespace could read the password. Argo CD creates it again only if a new admin password has to be generated.

## Reaching the UI

The `argocd-server` Service is not exposed outside the cluster by default. Three common ways in:

- **Port-forward** (labs): `kubectl port-forward svc/argocd-server -n argocd 8080:443`, then open `https://localhost:8080`. The certificate is self-signed, so the browser warns you.
- **LoadBalancer**: change the Service type to `LoadBalancer` on a cloud cluster.
- **Ingress**: put an Ingress in front of it with a real certificate. The CLI uses gRPC, so the Ingress must support it, or you use the CLI's `--grpc-web` flag.

## Logging in with the CLI

With the port-forward running, log in with the `argocd` CLI. `--insecure` skips the check of the self-signed certificate, which is fine for a lab only:

```bash
argocd login localhost:8080 --username admin --insecure
argocd account update-password
argocd version
argocd app list
```

- `argocd login` asks for the password and saves a session in your CLI config.
- `argocd account update-password` asks for the current password and the new one.
- `argocd version` prints the client and the server versions, which proves the CLI reaches the server.
- `argocd app list` lists Applications. On a new install the list is empty.

## The core install

On a headless cluster you may want only the GitOps engine. The core manifest installs the application controller, the repo server, the ApplicationSet controller and Redis. There is no API server, UI, Argo CD RBAC or SSO; access is controlled by Kubernetes RBAC alone. The CLI still works: `argocd login --core` makes the CLI run a local API server for each command, using your kubeconfig.

## Try it

You need a test cluster (for example kind) and the `argocd` CLI.

1. Create the namespace and apply the manifest as shown above.
2. Wait for the pods, then start the port-forward in a second terminal.
3. Read the initial password and log in at `https://localhost:8080` as `admin`.
4. Log in with `argocd login localhost:8080 --username admin --insecure`, then change the password.
5. Delete the initial Secret: `kubectl delete secret argocd-initial-admin-secret -n argocd`.
6. Clean up when you no longer need Argo CD: stop the port-forward with Ctrl+C and run `kubectl delete namespace argocd`. The CRDs are cluster-scoped, so remove them too if you want a fully clean cluster.

## Exam tips

- The initial admin password is in the `argocd-initial-admin-secret` Secret; change it, then delete the Secret.
- `kubectl port-forward svc/argocd-server -n argocd 8080:443` is the usual way to reach a lab install.
- Non-HA for labs, HA for production; the Helm chart is another supported option.
- The core install has no API server or UI; `argocd login --core` talks to Kubernetes directly.

## Key terms

- **Install manifest**: one YAML file with every Argo CD resource, applied with `kubectl apply`.
- **HA**: high availability, several replicas so one failure doesn't stop the service.
- **Port-forward**: a tunnel from your machine to a Service in the cluster.
- **Core install**: Argo CD without the API server, UI and SSO, managed through Kubernetes only.
