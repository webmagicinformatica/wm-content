# Upgrades and deprecated APIs: living with the Kubernetes release cycle

A cluster has run untouched for two years. Its provider now says the version is out of support, so the team finally plans an upgrade, and the first attempt fails: several Helm charts still use an API version that the new release no longer serves, and nobody knows which apps depend on them. Kubernetes moves quickly, and upgrades are only painful when you skip them.

It's like the operating system updates on your phone: skip too many and your apps stop working; update regularly and each step is small.

## The release cycle

- Kubernetes ships about **three minor releases a year**. v1.38, released in December 2026, is the newest.
- Each minor release gets **patches for about 14 months**. As of December 2026, v1.35 to v1.38 receive patches.
- So plan to **upgrade at least once a year** to stay supported, and apply patch releases in between.
- Managed services such as Amazon EKS, Azure Kubernetes Service and Google Kubernetes Engine publish their own calendars, and some offer extended support for older versions. Check your provider's documentation.

## Upgrade order

1. **Read the release notes** for every minor version you cross, especially the deprecations and removals, and the official **Deprecated API Migration Guide**, which lists every removed API and its replacement.
2. **Control plane first**, **one minor version at a time**: v1.36 to v1.37, then v1.37 to v1.38. Never skip a minor.
3. **Nodes next**. The kubelet may be up to **three minor versions older** than the API server, but **never newer**, so nodes can catch up after the control plane. Upgrade node pools by draining and replacing or upgrading nodes a few at a time.
4. **Add-ons last**: the CNI plugin, CoreDNS, the Gateway or Ingress controller, operators and their CRDs. Check each one supports the new version.

kubectl should stay within one minor version of the API server.

## The deprecation policy

APIs mature from alpha to beta to stable (GA), and old versions are **deprecated** before they are **removed**:

- **Stable (GA) API versions** are not removed within a major version of Kubernetes.
- **Deprecated beta API versions** stay served for at least **9 months or 3 releases**, whichever is longer, after the deprecation is announced.
- Fields and behaviours can be deprecated too, such as `.spec.externalIPs` on Services.

The API server warns you when you use something deprecated. kubectl prints the warning:

```text
$ kubectl get endpoints
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
```

And it counts what is still being used, by any client, in a metric:

```bash
kubectl get --raw /metrics | grep apiserver_requested_deprecated_apis
```

Each line names the group, version and resource, and a `removed_release` label when a removal is planned. Because the metric covers every client, it catches pipelines, controllers and dashboards you didn't know about.

## Find and fix

- **Read kubectl's warnings** in your pipeline logs; don't ignore them.
- **Scan manifests and clusters** with tools such as **Pluto** or **kube-no-trouble** (kubent), which list resources that use deprecated or removed API versions, including those in Helm releases.
- **Update the manifests in Git**, not just the live objects. A classic example: PodDisruptionBudgets moved from `policy/v1beta1` to `policy/v1`, and v1beta1 was removed in v1.25:

```yaml
apiVersion: policy/v1          # was policy/v1beta1
kind: PodDisruptionBudget
metadata:
  name: web
spec:
  maxUnavailable: 1
  selector:
    matchLabels:
      app: web
```

- **`kubectl convert`** rewrites a manifest to a newer API version. It is a separate plugin you install, not part of kubectl itself: `kubectl convert -f pdb.yaml --output-version policy/v1`.
- **Update Helm charts** to versions that render current APIs, before the cluster upgrade.

## Recent changes to know

| Version | Change |
|---|---|
| v1.35 | kube-proxy ipvs mode deprecated (nftables recommended); the kubelet refuses cgroup v1 by default |
| v1.36 | Service `.spec.externalIPs` deprecated (removal planned for v1.43); gitRepo volumes removed |
| v1.37 | Metrics API `metrics.k8s.io/v1` stable; kube-dns deprecated |
| v1.38 | `metrics.k8s.io/v1alpha1` and `apidiscovery.k8s.io/v2beta1` removed |
| March 2026 | Ingress NGINX retired: no more releases or security fixes |

## Make workloads ready for upgrades

Node upgrades drain nodes, so your apps need what keeps them running during any drain: **several replicas**, spread with **anti-affinity or topology spread constraints**, a **PodDisruptionBudget** that leaves room, readiness probes and graceful shutdown. And **test the upgrade in a staging cluster** first, with the same add-ons and the same charts.

## Also worth knowing

kube-dns was deprecated in v1.37; CoreDNS is the default cluster DNS.

## Try it

You need a practice cluster and kubectl.

1. Check versions: `kubectl version` and `kubectl get nodes` (the VERSION column is the kubelet).
2. Trigger a warning: `kubectl get endpoints -A`, and read the `Warning:` line.
3. Look at the metric: `kubectl get --raw /metrics | grep apiserver_requested_deprecated_apis`. You need permission to read `/metrics`; a local cluster where you are the admin is simplest.
4. Open the release notes for the next minor version and list anything you use under "Deprecations and removals".
5. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Skipping a minor version on the control plane.
- Upgrading nodes before the control plane, which makes kubelets newer than the API server.
- Fixing live objects but leaving old API versions in Git or in Helm charts, so the next deployment fails.
- Ignoring `Warning:` lines because the command still worked.

## Key terms

- **Minor release**: a new Kubernetes version such as v1.38, about three a year.
- **Version skew**: how far apart component versions may be.
- **Deprecated**: still works, but scheduled for removal or replacement.
- **Removed**: no longer served; requests for it fail.
- **apiserver_requested_deprecated_apis**: the metric that shows which deprecated APIs are still used.
