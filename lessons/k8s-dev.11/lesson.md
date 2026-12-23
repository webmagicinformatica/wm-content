# Kustomize in depth: overlays, patches, image overrides and generators

Your app runs in two environments. Dev needs one replica in the `dev` namespace; prod needs three replicas, a newer image tag, a name prefix and its own configuration. Copying the YAML into two folders works until someone fixes one copy and forgets the other. **Kustomize** keeps one set of manifests, the **base**, and describes each environment as a small set of changes, an **overlay**. It is built into kubectl, so there is nothing extra to install.

## How it works

Every Kustomize directory has a `kustomization.yaml` that lists its `resources` and the changes to make to them. Two kubectl commands use it:

- `kubectl kustomize <dir>` prints the rendered YAML, so you can read it before applying.
- `kubectl apply -k <dir>` renders and applies it in one step. `kubectl delete -k <dir>` removes what it created.

A typical layout:

```text
base/
  kustomization.yaml     # resources: deployment.yaml, service.yaml
  deployment.yaml
  service.yaml
overlays/
  dev/kustomization.yaml     # resources: ../../base
  prod/kustomization.yaml    # resources: ../../base, plus changes
  prod/resources-patch.yaml
```

An overlay's `resources` points at the base with a relative path, `../../base`. The base never knows which overlays use it. Entries in `resources` can be manifest files or other directories that have their own `kustomization.yaml`, and because the base is a normal Kustomize directory, `kubectl apply -k base` works on its own too.

## Changes that apply to everything

| Field | Effect |
|---|---|
| `namespace: prod` | Sets the namespace of every namespaced object |
| `namePrefix: prod-` / `nameSuffix: -v2` | Renames every object, and updates references to them |
| `labels` | Adds labels; with `includeSelectors: true` they are also added to selectors |
| `commonAnnotations` | Adds annotations to every object |

The older `commonLabels` field also changes selectors, which can't change on an existing Deployment, so prefer `labels`. The `namespace` field doesn't create the namespace: create it first, or add a Namespace manifest to the resources.

## Image and replica overrides

`images` changes an image wherever it is used, without editing the Deployment. `name` is the image name as written in the manifest, without the tag:

```yaml
images:
- name: nginx
  newName: registry.example.com/web/nginx   # optional: a different registry or name
  newTag: "1.27"
replicas:
- name: web
  count: 3
```

`replicas` sets the replica count of the named Deployment. `kustomize edit set image` writes the same `images` entry if the standalone kustomize tool is installed.

## Patches

The `patches` field takes two kinds of patch, from a file (`path`) or inline (`patch`):

| | Strategic merge patch | JSON 6902 patch |
|---|---|---|
| Looks like | A partial manifest with `apiVersion`, `kind`, `metadata.name` and only the fields you change | A list of operations: `add`, `replace`, `remove`, `move`, `copy`, `test` |
| Finds its object | By the kind and name inside it | By a `target` (kind, name, labels) |
| Lists | Merges container lists by `name` | Addresses items by index, such as `/containers/0` |
| Good for | Adding or changing fields | Exact changes, removing fields, changing one list item |

## Generators

`configMapGenerator` and `secretGenerator` create ConfigMaps and Secrets from literals, files or env files. Each gets a **hash suffix** made from its data, such as `web-config-7hb2k8m5f4`, and every reference to `web-config` in the rendered Deployments is rewritten to the new name. Change the data, and the name changes; the Pod template changes with it, so the Deployment rolls out new Pods that read the new configuration. `generatorOptions: {disableNameSuffixHash: true}` turns the suffix off, but then changes no longer trigger a rollout. A `secretGenerator` takes the same `literals`, `files` and `envs` lists, plus a `type` such as `kubernetes.io/tls`. Its output is an ordinary Secret, only base64-encoded, so keep real secret files out of version control.

## Worked example: the prod overlay

```yaml
# overlays/prod/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
- ../../base
namespace: prod
namePrefix: prod-
labels:
- pairs:
    env: prod
images:
- name: nginx
  newTag: "1.27"
replicas:
- name: web
  count: 3
configMapGenerator:
- name: web-config
  literals:
  - MODE=prod
patches:
- path: resources-patch.yaml
- target:
    kind: Deployment
    name: web
  patch: |-
    - op: add
      path: /spec/template/spec/containers/0/envFrom
      value:
      - configMapRef:
          name: web-config
```

```yaml
# overlays/prod/resources-patch.yaml (strategic merge)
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
            cpu: 100m
            memory: 128Mi
```

```bash
kubectl create namespace prod
kubectl kustomize overlays/prod      # read: prod-web, 3 replicas, nginx:1.27, prod-web-config-<hash>
kubectl apply -k overlays/prod
kubectl get deploy,cm -n prod
```

Patches and `replicas` name the object by its base name, `web`, even though the result is called `prod-web`.

## Try it

1. Create `base` with a Deployment `web` whose container is also named `web` (image `nginx:1.26`; `kubectl create deployment` would name it `nginx`, so rename it) and a Service, and a `kustomization.yaml` listing both.
2. Create `overlays/dev` with `resources: [../../base]` and `namespace: dev`, then the prod overlay above.
3. Compare the two with `kubectl kustomize overlays/dev` and `kubectl kustomize overlays/prod`.
4. Create the namespaces and apply both with `kubectl apply -k`.
5. Change `MODE=prod` to `MODE=live`, apply prod again, and watch `kubectl get rs -n prod` show a new ReplicaSet.
6. Clean up: `kubectl delete -k overlays/dev`, `kubectl delete -k overlays/prod` and `kubectl delete namespace dev prod`.

## Exam tips

- `kubectl apply -k` takes a directory that contains `kustomization.yaml`, not a file. `kubectl apply -f` doesn't run Kustomize at all.
- Run `kubectl kustomize <dir>` before applying; it shows a wrong path or a patch that matched nothing.
- Change an image tag with `images` and `newTag`, not by editing the base, when a task says to use Kustomize.
- Quote tags such as `"1.27"` so YAML keeps them as text.

## Key terms

- **Base**: the shared manifests and their `kustomization.yaml`.
- **Overlay**: a directory that points at a base and lists changes for one environment.
- **Strategic merge patch**: a partial manifest merged into the matching object.
- **JSON 6902 patch**: a list of operations applied at exact paths in a target object.
- **Generator**: a field that creates a ConfigMap or Secret with a content hash in its name.
