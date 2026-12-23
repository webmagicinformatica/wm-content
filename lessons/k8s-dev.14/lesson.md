# Fixing deprecated manifests: api-resources, explain and kubectl convert

You copy a Deployment and an Ingress from an old blog post, run `kubectl apply`, and get an error: `no matches for kind "Deployment" in version "extensions/v1beta1"`. Nothing is wrong with your cluster. The manifest asks for an API version that Kubernetes stopped serving years ago. Kubernetes APIs move through versions, old ones are removed on a published schedule, and fixing an old manifest is a routine skill.

## API groups and versions

Every manifest starts with `apiVersion` and `kind`. The `apiVersion` is a **group** and a **version**: `apps/v1` is the `apps` group, version `v1`; `networking.k8s.io/v1` is the networking group. Core objects such as Pods, Services and ConfigMaps have no group and are written just `v1`.

Versions mature through stages:

| Stage | Example | Promise |
|---|---|---|
| Alpha | `v1alpha1` | May change or disappear at any time; off by default |
| Beta | `v1beta1` | Well tested; may still change; removed some releases after it is deprecated |
| Stable (GA) | `v1` | Not removed within the current major version |

## The deprecation policy in short

- A **stable** API version can be deprecated, but it is not removed while Kubernetes stays on major version 1.
- A **beta** version that is deprecated keeps working for a set period (at least several releases) and then is **removed**. After removal, the API server rejects manifests that use it.
- Since Kubernetes v1.24, new beta APIs are off by default, so fewer apps come to depend on them.

When you use a deprecated version that still works, `kubectl` prints a warning such as `Warning: <group/version> <Kind> is deprecated in v1.X+, unavailable in v1.Y+; use <new version>`. Treat that warning as a to-do item.

## Find what your cluster serves

```bash
kubectl api-resources                    # NAME, SHORTNAMES, APIVERSION, NAMESPACED, KIND
kubectl api-resources | grep -i ingress
kubectl api-versions                     # every group/version the server offers
kubectl explain deployment | head -3     # GROUP: apps, KIND: Deployment, VERSION: v1
kubectl explain ingress.spec.rules.http.paths.backend
```

`api-resources` gives the preferred version of each kind. `explain` shows the version and the exact field layout for that version, which is what you need to rewrite a manifest.

## Convert or rewrite

The **kubectl convert** plugin rewrites a manifest to another version. It is a separate binary, `kubectl-convert`, published with each Kubernetes release; put it on your `PATH` and kubectl finds it:

```bash
kubectl convert -f old-deploy.yaml --output-version apps/v1 > deploy.yaml
kubectl apply -f deploy.yaml
```

When the plugin isn't available, rewrite by hand, using the **Deprecated API Migration Guide** in the Kubernetes documentation, which lists every removed version, its replacement and the field changes.

## Common fixes

| Old | New | What else changes |
|---|---|---|
| `extensions/v1beta1`, `apps/v1beta1`, `apps/v1beta2` Deployment | `apps/v1` | `spec.selector` is **required** and must match the template's labels |
| `networking.k8s.io/v1beta1` or `extensions/v1beta1` Ingress | `networking.k8s.io/v1` | `pathType` is required; `backend.serviceName`/`servicePort` become `backend.service.name` and `backend.service.port.number` |
| `batch/v1beta1` CronJob | `batch/v1` | Nothing else for simple CronJobs |
| `policy/v1beta1` PodDisruptionBudget | `policy/v1` | An empty selector now selects all Pods in the namespace |
| `autoscaling/v2beta2` HorizontalPodAutoscaler | `autoscaling/v2` | Same structure |

A worked example, an old Ingress:

```yaml
apiVersion: networking.k8s.io/v1beta1
kind: Ingress
metadata:
  name: shop
spec:
  rules:
  - http:
      paths:
      - path: /
        backend:
          serviceName: web
          servicePort: 80
```

becomes:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: shop
spec:
  rules:
  - http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: web
            port:
              number: 80
```

## Try it

1. Save the old Ingress above as `old-ingress.yaml` and run `kubectl apply -f old-ingress.yaml`: read the error.
2. Run `kubectl api-resources | grep -i ingress` and `kubectl explain ingress.spec.rules.http.paths.backend.service`.
3. Rewrite it by hand (or with `kubectl convert` if you installed the plugin) and apply it with `--dry-run=server` to check it against the cluster.
4. Clean up: nothing was created by the dry run; delete `old-ingress.yaml` if you like.

## Exam tips

- "no matches for kind ... in version ..." means the `apiVersion` is wrong for this cluster: check `kubectl api-resources`.
- When you rewrite a Deployment to `apps/v1` by hand, add `spec.selector.matchLabels` matching the template labels; the API rejects it otherwise.
- Use `kubectl explain <kind>` to see the served version and the new field names; `--dry-run=server` validates without creating.
- Read deprecation warnings in `kubectl` output: a task may ask you to update a manifest so the warning goes away.

## Key terms

- **API group and version**: the two parts of `apiVersion`, such as `apps` and `v1`.
- **Deprecated**: still served, but scheduled for removal; kubectl warns when you use it.
- **Removed**: no longer served; manifests using it are rejected.
- **kubectl convert**: a plugin that rewrites manifests to another API version.
