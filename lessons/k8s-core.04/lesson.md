# Kubernetes objects and manifests: apiVersion, kind, metadata, spec and status

Open any Kubernetes manifest, whether for a Deployment, a Service or a ConfigMap, and the first lines look almost the same: `apiVersion`, `kind`, `metadata`, `spec`. Once you can read those four parts, you can read any object in the cluster, and you will know which parts are yours to write and which part Kubernetes writes for you.

## What an object is

Everything you create in Kubernetes is an **object**: a record stored through the API server. A Deployment, a Pod, a Service and a Namespace are all objects. A **manifest** is a file, usually YAML, that describes an object you want.

Every object has four main parts that you write:

| Field | What it holds |
|---|---|
| `apiVersion` | The API group and version, such as `apps/v1` |
| `kind` | The type of object, such as `Deployment` |
| `metadata` | Identity: `name`, `namespace`, `labels`, `annotations`; the system adds `uid` and `resourceVersion` |
| `spec` | What you want: the desired state |

A fifth part, `status`, is written by the system.

## Spec and status

- **spec** is what you want, such as three replicas of `nginx:1.29`.
- **status** is what the controllers observed, such as three replicas ready.

You write the spec; controllers write the status. **Never edit status**: it is a report, not a request, and the controllers would overwrite it anyway.

Think of an order form. You fill in what you want to buy. The "delivery status" box is filled in by the shop, not by you.

## API groups and versions

Kinds are organised into **API groups**, each with versions:

| apiVersion | Examples |
|---|---|
| `v1` (the core group) | Pod, Service, ConfigMap, Secret, Namespace |
| `apps/v1` | Deployment, StatefulSet, DaemonSet |
| `batch/v1` | Job, CronJob |
| `networking.k8s.io/v1` | Ingress, NetworkPolicy |
| `gateway.networking.k8s.io/v1` | Gateway, HTTPRoute (installed separately) |

APIs mature in stages:

- **alpha** (`v1alpha1`): off by default, may change or disappear.
- **beta** (`v1beta1`): more tested, may still change.
- **stable** (`v1`, `v2`): supported long term.

APIs are **deprecated before they are removed**, so the API server warns you first. Old manifests need updating over time, especially ones that use beta versions.

## YAML basics that matter

- Indent with **spaces**, never tabs. Indentation decides which field belongs to which parent.
- A list item starts with `- `.
- Several objects can go in one file, separated by a line with `---`.

Most manifest errors are indentation errors: a field at the wrong level is either rejected or quietly ignored.

## Worked example: a Deployment manifest

You don't have to write manifests from memory. Let kubectl generate a starting point:

```bash
kubectl create deployment web --image=nginx:1.29 --replicas=3 --dry-run=client -o yaml > web.yaml
```

After tidying, the file looks like this:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  labels:
    app: web
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - name: web
        image: nginx:1.29
```

`apiVersion` and `kind` say what it is. `metadata` names it. `spec` says what you want: three replicas, which Pods belong to it (the selector), and a template for those Pods, which has its own metadata and spec.

Before saving it in the cluster, ask the API server to check it:

```bash
kubectl apply -f web.yaml --dry-run=server
```

The API server validates every object when it is created. With `--dry-run=server` it runs the full checks but saves nothing, so you catch errors such as a misspelled field or a wrong type early. Then `kubectl apply -f web.yaml` creates it, and `kubectl get deployment web -o yaml` shows a `status` block you never wrote, with fields such as `readyReplicas: 3`.

## Try it

You need a cluster and kubectl.

1. Generate the manifest with the `kubectl create deployment ... --dry-run=client -o yaml > web.yaml` command above.
2. Open `web.yaml`, change `replicas` to 2, and check it: `kubectl apply -f web.yaml --dry-run=server`.
3. Change `replicas:` to `replica:` and run the check again. Read the error, then fix it.
4. Apply it: `kubectl apply -f web.yaml`.
5. Run `kubectl get deployment web -o yaml` and find the `status` block.
6. Run `kubectl explain deployment.spec.replicas` to read the field's documentation.
7. Clean up: `kubectl delete -f web.yaml`.

## Common mistakes

- Using tabs or wrong indentation, so a field lands under the wrong parent.
- Putting a kind under the wrong `apiVersion`, such as a Deployment with `apiVersion: v1`.
- Copying old manifests that use beta API versions which have since been removed.
- Trying to set `status` in a manifest. Kubernetes ignores it or overwrites it.
- Writing manifests from scratch instead of generating a starting point.

## Key terms

- **Object**: a record in the Kubernetes API, such as a Deployment or a Service.
- **Manifest**: a file that describes one or more objects.
- **spec**: the desired state you write.
- **status**: the observed state the system writes.
- **API group**: a family of related kinds, such as `apps` or `batch`.
- **Deprecation**: a warning that an API version will be removed in a later release.
