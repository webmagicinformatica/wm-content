# Kustomize basics: bases, overlays and patches

Your app has a Deployment, a Service and a ConfigMap, and they work. Now you need them in two environments: development with one replica and debug logging, production with three replicas, resource requests and a different image tag. You could copy the folder and edit the copy, but every later fix then has to be made twice, and sooner or later the copies disagree. **Kustomize** keeps one set of plain manifests and describes each environment as a small set of changes on top.

Think of tracing paper laid over a master drawing: each environment adds its own marks, and the original stays untouched.

## Built into kubectl

Kustomize is a separate project, and kubectl includes it:

```bash
kubectl kustomize overlays/prod      # render and print, change nothing
kubectl apply -k overlays/prod       # render and apply
kubectl diff -k overlays/prod        # show what would change
```

There are no templates and no placeholders. Your files stay valid Kubernetes YAML that you can read and apply on their own.

## kustomization.yaml

Every Kustomize folder has a `kustomization.yaml` that lists the **resources** to include and the **transformations** to apply to them:

| Field | What it does |
|---|---|
| `resources` | Manifest files, or other Kustomize folders |
| `namespace` | Sets the namespace on every object |
| `namePrefix`, `nameSuffix` | Adds to every name, and updates references |
| `labels` | Adds labels to every object |
| `images` | Changes an image's name, tag (`newTag`) or digest |
| `replicas` | Sets the replica count of a named workload |
| `patches` | Changes specific fields, see below |

`labels` only changes object metadata unless you set `includeSelectors: true`; changing the selectors of an existing Deployment isn't allowed, so leave them alone. The older fields `commonLabels` and `patchesStrategicMerge` are deprecated in favour of `labels` and `patches`.

## Generators and hash suffixes

A **configMapGenerator** (or **secretGenerator**) builds the object from literals or files and adds a hash of its content to the name, such as `web-config-hf678c7m2b`. Kustomize updates every reference to it. When the content changes, the name changes, so the Deployment's Pod template changes and the Pods **roll out** with the new config. A plain ConfigMap change would not restart anything.

## Bases and overlays

```text
my-app/
  base/
    kustomization.yaml
    deployment.yaml
    service.yaml
  overlays/
    dev/kustomization.yaml
    prod/kustomization.yaml
    prod/resources.yaml
```

The **base** holds what every environment shares:

```yaml
# base/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
- deployment.yaml
- service.yaml
labels:
- pairs:
    app.kubernetes.io/part-of: my-app
configMapGenerator:
- name: web-config
  literals:
  - LOG_LEVEL=info
```

The base Deployment is called `web`, runs `nginx:1.29` with one replica, and reads `web-config` with `envFrom`. Each **overlay** points at the base and adds its changes:

```yaml
# overlays/prod/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: prod
resources:
- ../../base
images:
- name: nginx
  newTag: "1.29-alpine"
replicas:
- name: web
  count: 3
patches:
- path: resources.yaml
- target:
    kind: Deployment
    name: web
  patch: |-
    - op: add
      path: /spec/minReadySeconds
      value: 10
```

The dev overlay is smaller: `namespace: dev`, `namePrefix: dev-`, and a `configMapGenerator` entry with `behavior: merge` that sets `LOG_LEVEL=debug`.

## Patches

Both kinds go under `patches`:

- A **strategic merge patch** looks like a partial manifest. Kustomize finds the object by kind and name and merges the fields in; lists of containers are matched by container name.

```yaml
# overlays/prod/resources.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  template:
    spec:
      containers:
      - name: web
        resources:
          requests:
            cpu: 250m
            memory: 256Mi
```

- A **JSON 6902 patch** is a list of operations (`add`, `replace`, `remove`) on exact paths, with a `target` that selects the objects by kind and name. It is precise and works well for single fields.

Rendering the prod overlay gives a Deployment in namespace `prod` with 3 replicas, `nginx:1.29-alpine`, resource requests, `minReadySeconds: 10`, and an `envFrom` that points to the hashed ConfigMap name.

## Kustomize or Helm

| Kustomize | Helm |
|---|---|
| Plain YAML plus patches | Templates plus values |
| Built into kubectl | A separate tool with packages |
| No release history | Releases with revisions and rollback |
| Best for your own manifests | Best for sharing and installing software |

Many teams use both: Helm charts for third-party software, Kustomize for their own apps. GitOps tools such as Argo CD and Flux understand both.

## Also worth knowing

Kustomize keeps no release history of its own, so your Git history is the record of what changed and when.

## Try it

You need a practice cluster and kubectl.

1. Create the folders above. Write the base Deployment (`web`, `nginx:1.29`, one replica, `envFrom` with `configMapRef: web-config`), a Service and the base `kustomization.yaml`.
2. Write the dev and prod overlays and the patch file.
3. Preview both: `kubectl kustomize overlays/dev` and `kubectl kustomize overlays/prod`. Compare names, namespaces, replicas and the image.
4. Apply dev: `kubectl create namespace dev`, then `kubectl apply -k overlays/dev`.
5. Change `LOG_LEVEL=debug` to `LOG_LEVEL=warn` in the dev overlay, apply again, and watch a new ConfigMap name and new Pods appear: `kubectl get configmaps,pods -n dev`.
6. Clean up: `kubectl delete -k overlays/dev`, then `kubectl delete namespace dev`.

## Common mistakes

- Copying a whole overlay instead of patching: the copies drift apart again.
- A patch whose kind or name doesn't match anything in the base, so it fails to apply.
- Using `commonLabels`, which also changes selectors and breaks existing Deployments.
- Forgetting that old generated ConfigMaps stay in the cluster until something prunes them.

## Key terms

- **Kustomization**: the `kustomization.yaml` that lists resources and transformations.
- **Base**: the shared manifests.
- **Overlay**: an environment's changes on top of a base.
- **Strategic merge patch**: a partial manifest merged into an object.
- **JSON 6902 patch**: a list of operations on exact field paths.
- **Generator**: builds a ConfigMap or Secret with a content hash in its name.
