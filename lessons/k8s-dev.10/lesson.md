# Deploying existing charts with Helm: repositories, values, upgrade, rollback and template

Someone asks you to run a small web app on a cluster, and its maintainers already publish a **Helm chart** for it. You don't need to write a Deployment, a Service and a ConfigMap by hand: you install the chart, set a few values, and Helm creates and tracks everything. Later you upgrade it, and if the upgrade goes wrong, you roll back with one command.

## The words Helm uses

- A **chart** is a package of templated Kubernetes manifests plus a `values.yaml` file of defaults.
- **Values** are the settings you can change, such as `replicaCount` or `ui.message`.
- A **release** is one installed copy of a chart in a namespace, with a name you choose, such as `web`.
- A **revision** is one version of a release. Install makes revision 1; every upgrade and every rollback adds one.

**Helm 4**, released in November 2025, is the current major version. The install, upgrade, rollback and uninstall workflow is the same as in Helm 3, and new releases use server-side apply by default. Helm 3 gets security fixes only until February 2027, so check which version you have with `helm version`.

## Where charts come from

**A chart repository** is a web server with an index of charts. You add it once, refresh it, and search it:

```bash
helm repo add podinfo https://stefanprodan.github.io/podinfo
helm repo update
helm search repo podinfo --versions
```

**An OCI registry** stores charts like container images. There is nothing to add: you use the chart's `oci://` address directly.

```bash
helm show values oci://ghcr.io/stefanprodan/charts/podinfo > values.yaml
helm install web oci://ghcr.io/stefanprodan/charts/podinfo -n web --create-namespace -f values.yaml
```

## Setting values

`helm show values <chart>` prints every setting with its default. Save it, keep only the lines you change, and pass the file with `-f`. For one or two settings, `--set` is quicker:

| Option | Example | Notes |
|---|---|---|
| `-f` / `--values` | `-f values.yaml` | Several files allowed; later files win |
| `--set` | `--set replicaCount=3` | Wins over `-f`; nested keys with dots: `--set ui.message=hello` |
| `--version` | `--version <chart version>` | Pins the chart version; without it you get the latest |

Values you passed earlier are not carried into an upgrade that passes new ones, unless you add `--reuse-values`. The safe habit is to keep every setting in one values file and pass it every time.

## The release lifecycle

| Command | What it does |
|---|---|
| `helm install web <chart> -n web --create-namespace` | Creates release `web`, revision 1 |
| `helm list -A` | Lists releases in every namespace |
| `helm status web -n web` | Shows the state and notes of the release |
| `helm get values web -n web` | Shows the values you supplied (`--all` adds the defaults) |
| `helm upgrade web <chart> -n web -f values.yaml` | Applies new values or a new chart version as a new revision |
| `helm upgrade --install web <chart> ...` | Upgrades, or installs if the release doesn't exist yet |
| `helm history web -n web` | Lists the revisions |
| `helm rollback web 1 -n web` | Goes back to revision 1's configuration, as a **new** revision |
| `helm uninstall web -n web` | Removes the release and its objects |

## Seeing the YAML first

- `helm template web <chart> -f values.yaml` renders the manifests on your machine and prints them. It doesn't contact the cluster for checks and installs nothing.
- `helm install ... --dry-run=server` (and the same flag on `helm upgrade`) renders the chart and checks it against the cluster's API, but creates nothing.

## Worked example

Install podinfo from its OCI registry with two replicas, change the message, then roll back:

```bash
helm install web oci://ghcr.io/stefanprodan/charts/podinfo \
  -n web --create-namespace --set replicaCount=2
helm upgrade web oci://ghcr.io/stefanprodan/charts/podinfo \
  -n web --set replicaCount=2 --set ui.message="Hello from revision 2"
helm history web -n web          # revisions 1 and 2
helm rollback web 1 -n web       # creates revision 3 with revision 1's values
helm get values web -n web       # replicaCount: 2, no ui.message
```

`kubectl get deploy,svc -n web` shows the objects the chart created.

## Try it

1. Run `helm show values oci://ghcr.io/stefanprodan/charts/podinfo | less` and find `replicaCount` and `ui.message`.
2. Install the release `web` in the namespace `web` with `replicaCount=2`, as in the example.
3. Upgrade it with a `ui.message`, then run `helm history web -n web`.
4. Roll back to revision 1 and run `helm history web -n web` again: there is a new revision.
5. Render the chart with `helm template web oci://ghcr.io/stefanprodan/charts/podinfo --set replicaCount=3` and find `replicas: 3` in the output.
6. Clean up: `helm uninstall web -n web` and `kubectl delete namespace web`.

## Exam tips

- Helm commands work in the current namespace unless you add `-n`. A task that names a namespace needs `-n` on every Helm command, including `helm list` and `helm history`.
- `helm rollback web 1` doesn't delete revisions 2 and 3; it adds a new revision with revision 1's configuration.
- `--set` wins over `-f`. Check what was applied with `helm get values`.
- helm.sh/docs is an allowed resource in the exam. Practise `helm show values` so you can find a setting's name quickly.

## Key terms

- **Chart**: a package of templated manifests and default values.
- **Release**: one installed copy of a chart, with a name, in a namespace.
- **Revision**: a numbered version of a release, added by every install, upgrade and rollback.
- **OCI registry**: a registry that stores charts the way it stores container images, addressed with `oci://`.
- **helm template**: renders a chart's manifests locally without installing it.
