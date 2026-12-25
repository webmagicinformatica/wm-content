# Argo CD at scale: high availability, sharding and performance

At fifty applications, Argo CD feels instant. At two thousand applications across twenty clusters, the UI takes a while to load, syncs queue for minutes after a merge, and the application controller is restarted because it ran out of memory. Nothing is broken; the installation is simply sized for a much smaller job.

Scaling Argo CD is like staffing a busy restaurant: more waiters (controller shards) for more tables, more cooks (repo servers) for more orders, and a menu that leaves out what nobody orders (resources Argo CD doesn't need to watch).

## Measure first

Before you change anything, look at the metrics Argo CD already exposes:

- **Work queue depth** of the application controller (`workqueue_depth`): applications waiting to be processed. A queue that keeps growing means the controller can't keep up.
- **Reconcile duration** (`argocd_app_reconcile`): how long one comparison takes.
- **Repo server request times and pending requests** (`argocd_repo_pending_request_total`): renders waiting for a free slot.
- **Memory and CPU** of each component, and restarts caused by running out of memory.

Change one setting at a time and compare.

## High availability

Argo CD publishes **HA manifests** (`ha/install.yaml`) for production:

- Several **API server** and **repo server** replicas behind their Services.
- **Redis HA** with Sentinel, so the cache survives a pod failure.
- The **application controller** as a StatefulSet, which can be split into shards.

HA protects against a pod or node failing. It is also the starting point for scaling, because sharding and extra repo servers build on it. The HA manifests need several nodes, because pods spread across them.

## Controller sharding

One controller replica processes every application. With sharding, the controller runs as several replicas and **each replica handles a share of the clusters**.

- Set the number of replicas on the StatefulSet, and the same number in the `ARGOCD_CONTROLLER_REPLICAS` environment variable, so each replica knows how many shards there are.
- Choose an algorithm with `controller.sharding.algorithm` in `argocd-cmd-params-cm`: `legacy` (the default, based on a hash of the cluster ID), `round-robin` (spreads clusters evenly) or `consistent-hashing` (moves fewer clusters when the replica count changes).
- Sharding splits by **cluster**. If one cluster holds most of your applications, extra shards help little; split very large clusters' workloads, or measure before relying on sharding.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-cmd-params-cm
  namespace: argocd
data:
  controller.sharding.algorithm: round-robin
  controller.status.processors: "50"
  controller.operation.processors: "25"
  reposerver.parallelism.limit: "10"
```

## Processors

Inside each controller replica, two pools of workers do the work:

- **Status processors** (`--status-processors`, or `controller.status.processors`) compare applications with Git.
- **Operation processors** (`--operation-processors`, or `controller.operation.processors`) run syncs.

The Argo CD high availability documentation gives an example for about 1,000 applications of 50 status processors and 25 operation processors. Use it as a starting point, then adjust using queue depth and CPU. Check the current documentation for the defaults in your version.

## The repo server

The repo server clones Git and renders Helm charts and Kustomize overlays. It is often the bottleneck.

- Run **more replicas** for more parallel renders.
- Set `--parallelismlimit` (`reposerver.parallelism.limit`) to cap concurrent renders per replica, so heavy Helm or Kustomize renders don't exhaust its memory.
- Rendered manifests are **cached** in Redis, keyed by commit, so unchanged apps don't re-render.
- In a **monorepo**, one push refreshes every application. Add the `argocd.argoproj.io/manifest-generate-paths` annotation so only apps whose paths changed are refreshed, and use **webhooks** instead of polling.

## Watching fewer things

The controller watches every resource kind in every managed cluster. Watching less is the cheapest optimisation:

- **Resource exclusions** in `argocd-cm` stop Argo CD watching kinds it doesn't manage. Since 3.0, a default list excludes high-churn kinds such as leases and access review objects; the 3.0 upgrading notes have the full list.
- **ignoreResourceUpdates** tells Argo CD not to reprocess an app when only fields such as `status` change. Since 3.0 this is on by default for common cases.
- The **reconciliation timeout** (`timeout.reconciliation`) sets how often every app is re-checked against Git even without a change; a jitter spreads those checks out so they don't all happen at once. With webhooks in place you can make the timeout longer.

## Memory

The controller keeps an in-memory cache of every resource it watches in every cluster, so memory grows with the number of resources, not just the number of applications. Argo CD 3.6 reduced the controller's memory use noticeably, which is one more reason to stay current. Set memory requests and limits from **measured** use with headroom, not from a guess.

## Worked example

A team manages 2,000 applications across 20 clusters. Metrics show the controller's work queue never empties and the repo server has many pending requests. They switch to the HA manifests, run four controller shards with `round-robin`, raise status and operation processors from the documented starting point, run three repo server replicas with a parallelism limit, and add webhooks with `manifest-generate-paths` for their monorepo. Queue depth drops to near zero after each merge, and controller memory settles below its new limit.

## Try it

1. Port-forward the controller's metrics: `kubectl port-forward -n argocd svc/argocd-metrics 8082:8082`.
2. Open `http://localhost:8082/metrics` and find `workqueue_depth` and `argocd_app_reconcile`.
3. Read `argocd-cmd-params-cm` and note which of the settings above are set.
4. Read `resource.exclusions` in `argocd-cm` and list the excluded kinds.
5. Clean up: stop the port-forward.

## Common mistakes

- Tuning without metrics, then not knowing whether it helped.
- Adding controller replicas without setting `ARGOCD_CONTROLLER_REPLICAS`.
- Expecting sharding to help when one cluster holds almost every application.
- Letting the repo server render without a parallelism limit and run out of memory.
- Polling a big monorepo every few minutes instead of using webhooks.

## Key terms

- **Shard:** one application controller replica handling a share of the clusters.
- **Status / operation processors:** worker pools for comparison and for syncs.
- **Parallelism limit:** the maximum concurrent renders per repo server.
- **Resource exclusion:** a resource kind Argo CD doesn't watch.
- **Reconciliation timeout:** how often apps are re-checked without a change.
