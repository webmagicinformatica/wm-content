# Helm basics: charts, values, releases and rollbacks

You want to run a database in your cluster. The project's install instructions point you to a dozen YAML files: a StatefulSet, Services, a ConfigMap, a Secret, RBAC rules. Development needs one replica and a small disk; production needs three replicas and a large disk. Copying the files and editing them by hand for each environment is slow, and the copies drift apart. **Helm**, the package manager for Kubernetes, solves this: it packages the manifests once, lets you change only the settings you care about, and keeps a history of every change so you can roll back.

Think of it as cooking. A **chart** is a recipe, **values** are your adjustments (less salt, a double portion), and a **release** is the dish actually served.

## Helm today

**Helm 4** is the current major version (released November 2025). Charts written for Helm 3 keep working. Two changes are worth knowing about:

- New installs use **server-side apply**, so the API server tracks which fields Helm owns, the same field ownership you get with `kubectl apply --server-side`.
- A new **plugin system** for extending Helm.

Before you upgrade Helm itself or a chart you depend on, read the release notes.

## What is in a chart

A chart is a folder:

```text
my-app/
  Chart.yaml          # name, chart version, appVersion, dependencies
  values.yaml         # default settings
  templates/          # Go templates that render Kubernetes manifests
    deployment.yaml
    service.yaml
    _helpers.tpl      # reusable template snippets
  charts/             # charts this chart depends on
```

`Chart.yaml` describes the package. Charts for Helm 3 and 4 use `apiVersion: v2`:

```yaml
apiVersion: v2
name: my-app
description: A small web app
type: application
version: 1.4.0        # the chart's own version
appVersion: "2.1.0"   # the version of the app it deploys
```

`version` changes whenever the chart changes; `appVersion` is the version of the software inside. Dependencies on other charts are listed here too.

## How values become manifests

Templates are ordinary manifests with placeholders. Helm fills them from the values:

```yaml
# values.yaml
replicaCount: 2
image:
  repository: nginx
  tag: "1.29"
```

```yaml
# templates/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-web
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app.kubernetes.io/instance: {{ .Release.Name }}
  template:
    metadata:
      labels:
        app.kubernetes.io/instance: {{ .Release.Name }}
    spec:
      containers:
      - name: web
        image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
```

You override defaults with a values file (`-f values-prod.yaml`) or a single setting (`--set replicaCount=3`). Later sources win: `--set` beats `-f`, and `-f` beats the chart's `values.yaml`. Helm renders the templates, then sends the finished manifests to the API server.

To see the result without touching a cluster, render it locally:

```bash
helm template shop ./my-app -f values-prod.yaml
```

## Where charts come from

Charts are published in two ways:

```bash
# a classic chart repository
helm repo add example https://charts.example.com
helm repo update
helm install shop example/my-app --version 1.4.0

# an OCI registry, the same kind of registry that stores images
helm install shop oci://registry.example.com/charts/my-app --version 1.4.0
```

`helm show values` prints a chart's default values, which is where you find the settings you can change.

## Releases and revisions

A **release** is one installed instance of a chart, with a name, in a namespace. You can install the same chart twice under different names. Each install, upgrade or rollback creates a new **revision**, and Helm stores the history in the cluster (by default as Secrets in the release's namespace).

| Command | What it does |
|---|---|
| `helm install shop ./my-app` | Creates the release, revision 1 |
| `helm upgrade --install shop ./my-app -f values-prod.yaml` | Upgrades, or installs if it doesn't exist yet |
| `helm list` | Releases in the namespace |
| `helm history shop` | Every revision with its status |
| `helm get values shop` | The values you supplied |
| `helm rollback shop 2` | Goes back to revision 2's manifests and values |
| `helm uninstall shop` | Removes the release and its objects |
| `helm lint ./my-app` | Checks a chart for problems |

A rollback doesn't delete history: rolling back from revision 3 to 2 creates **revision 4**, with the description "Rollback to 2". `upgrade --install` is the form pipelines use, because it works whether or not the release already exists.

## Good habits

- **Pin chart versions** with `--version`. Without it you get the latest, and a new chart version can change defaults under you.
- **Keep your values files in Git**, one per environment, and review changes in pull requests.
- **Render and lint before you install**: `helm template` and `helm lint` catch mistakes without a cluster.
- Helm only manages objects it created. It won't take over an existing object unless that object carries Helm's ownership labels and annotations, or you pass `--take-ownership` on install or upgrade.

## Try it

You need a practice cluster (kind or minikube), kubectl and Helm 4.

1. Create a starter chart: `helm create my-app`, and look at `my-app/Chart.yaml`, `values.yaml` and `templates/`.
2. Check and render it: `helm lint my-app` and `helm template demo ./my-app`.
3. Install it: `helm install demo ./my-app`.
4. Upgrade twice: `helm upgrade demo ./my-app --set replicaCount=2`, then `--set replicaCount=3`.
5. Run `helm history demo`: three revisions. Run `kubectl get deployments`: three replicas.
6. Roll back: `helm rollback demo 2`. `helm history demo` now shows revision 4, "Rollback to 2", and the Deployment has two replicas.
7. Clean up: `helm uninstall demo` and delete the `my-app` folder.

## Common mistakes

- Installing without `--version`, so every environment gets whatever chart version is newest that day.
- Changing a release's objects with `kubectl edit`: the next upgrade overwrites the change. Change the values instead.
- Passing long lists of `--set` flags in a pipeline instead of a reviewed values file.
- Expecting `helm rollback` to restore data: it restores manifests and values, not the contents of volumes.

## Key terms

- **Chart**: a package of templates, default values and metadata.
- **Values**: the settings that fill a chart's templates.
- **Release**: an installed instance of a chart, with a name and a namespace.
- **Revision**: one numbered version of a release; rollbacks add a new one.
- **OCI registry**: a container registry that can also store charts.
