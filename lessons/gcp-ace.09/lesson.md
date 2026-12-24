# kubectl for GKE: installing it, getting credentials and viewing cluster inventory

A teammate says the checkout service on the staging cluster "looks unhealthy" and asks you to have a look. You have `gcloud` working, but `kubectl` says it can't find a cluster, and then that it can't authenticate. Three small steps fix that, and a handful of commands then show you everything that runs in the cluster.

## Two tools, two jobs

- `gcloud container ...` manages the **cluster as infrastructure**: create and delete clusters, node pools, upgrades and settings.
- `kubectl` manages **what runs inside it**: Pods, Deployments, Services, StatefulSets and other Kubernetes objects, through the cluster's Kubernetes API.

You use both every day, and exam questions often hinge on which tool does which job.

## Step 1: install kubectl and the auth plugin

```bash
gcloud components install kubectl gke-gcloud-auth-plugin
kubectl version --client
gke-gcloud-auth-plugin --version
```

If you installed the Google Cloud CLI with a package manager (apt or yum), install the `kubectl` and `google-cloud-cli-gke-gcloud-auth-plugin` packages instead, because `gcloud components` is turned off there. Cloud Shell has both already.

The **gke-gcloud-auth-plugin** is required: `kubectl` calls it to get a short-lived Google access token for your account every time it talks to a GKE cluster.

## Step 2: get credentials

```bash
gcloud container clusters get-credentials staging-cluster \
  --location=us-central1 --project=my-project
```

This writes an entry to `~/.kube/config` with the cluster's endpoint, its CA certificate and the plugin as the way to authenticate. No secret or password is stored. `--location` takes a region for regional clusters (and Autopilot) or a zone for zonal clusters.

For **private clusters**, the control plane may have no public endpoint. You can connect through its **DNS-based endpoint**, which works from anywhere your IAM permissions allow, or from a machine inside an **authorized network** of the IP-based endpoint, such as a VM in the same VPC.

## Step 3: pick the right context

Each `get-credentials` call adds a **context**, named like `gke_PROJECT_LOCATION_CLUSTER`.

```bash
kubectl config get-contexts
kubectl config use-context gke_my-project_us-central1_staging-cluster
kubectl config current-context
```

Check the current context before any change, just as you check the active `gcloud` project.

## Viewing inventory

| Question | Command |
|---|---|
| Which nodes, with IPs and versions? | `kubectl get nodes -o wide` |
| What runs in every namespace? | `kubectl get pods -A` |
| Which Services, with external IPs? | `kubectl get services -A` |
| Deployments and StatefulSets? | `kubectl get deployments,statefulsets -n NAMESPACE` |
| Why is a Pod unhappy? | `kubectl describe pod NAME -n NAMESPACE` and `kubectl logs NAME -n NAMESPACE` |

The console shows the same under **Kubernetes Engine > Workloads**, **Gateways, Services & Ingress** and the cluster's **Nodes** tab, and `gcloud container clusters list` and `node-pools list` show the infrastructure side.

## Permissions

Two layers decide what you can do. **IAM** roles on the project, such as Kubernetes Engine Developer (`roles/container.developer`) or Kubernetes Engine Viewer (`roles/container.viewer`), apply to every cluster in it. **Kubernetes RBAC** Roles and RoleBindings inside the cluster can grant more, for example in one namespace. An action is allowed if either layer allows it.

## Worked example: the unhealthy checkout service

```bash
gcloud container clusters get-credentials staging-cluster --location=us-central1
kubectl get pods -n checkout
kubectl describe pod checkout-7c9d8-abcde -n checkout
kubectl get nodes -o wide
```

`get pods` shows one Pod in `CrashLoopBackOff`; `describe` shows its events and last exit code; `get nodes` confirms the nodes are `Ready`, so the problem is in the app, not the cluster.

## Try it

1. In Cloud Shell, run `kubectl version --client` and `gke-gcloud-auth-plugin --version`.
2. If you have a cluster, run `get-credentials` for it and `kubectl config get-contexts`.
3. Run `kubectl get nodes -o wide`, `kubectl get pods -A` and `kubectl get services -A`, and compare with the console's Workloads page.
4. Nothing to clean up unless you created a cluster; delete it with `gcloud container clusters delete` when you finish.

## Exam tips

- `gcloud container clusters get-credentials` configures `kubectl` for a GKE cluster.
- `kubectl` needs the `gke-gcloud-auth-plugin` to authenticate to GKE.
- Creating clusters and node pools is `gcloud container`; managing Pods, Deployments and Services is `kubectl`.
- `kubectl get pods -A` lists Pods in all namespaces; `get nodes -o wide` adds IPs and versions.

## Key terms

- **kubectl**: the Kubernetes command-line tool.
- **gke-gcloud-auth-plugin**: the plugin that gives `kubectl` Google access tokens for GKE.
- **kubeconfig**: the file (`~/.kube/config`) that stores clusters, users and contexts.
- **Context**: a named cluster-and-user pair in kubeconfig.
- **DNS-based endpoint**: a way to reach a GKE control plane by name, controlled by IAM.
