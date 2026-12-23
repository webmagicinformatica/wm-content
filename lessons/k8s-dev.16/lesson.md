# ResourceQuota and LimitRange: namespace budgets and defaults

Your team shares a cluster with five others. One day a load test in another team's namespace starts two hundred Pods and the cluster runs out of memory for everyone. Another day your own Deployment shows `0/3` ready, with no Pods at all and no error on the Deployment itself. Both stories are about the two namespace-level guards Kubernetes offers: a **ResourceQuota** caps what a namespace may use in total, and a **LimitRange** sets defaults and bounds for each container.

## ResourceQuota: the namespace budget

A ResourceQuota lists hard limits for the namespace as a whole. The API server checks every new object against it and rejects anything that would push usage over the limit.

```bash
kubectl create quota team-quota -n team-a \
  --hard=requests.cpu=2,requests.memory=2Gi,limits.memory=4Gi,pods=10
kubectl describe quota team-quota -n team-a      # Used and Hard side by side
```

What a quota can count:

| Kind | Examples |
|---|---|
| Compute | `requests.cpu`, `requests.memory`, `limits.cpu`, `limits.memory` |
| Storage | `requests.storage`, `persistentvolumeclaims` |
| Object counts | `pods`, `services`, `configmaps`, `secrets`, `count/deployments.apps`, `count/jobs.batch` |

The rule that surprises people: **once a quota covers CPU or memory, every new Pod in the namespace must declare those values**. A container with no `requests.memory` is rejected when the quota has `requests.memory`, with an error such as `failed quota: team-quota: must specify requests.memory`.

## Where the error shows up

When you create a Pod directly, `kubectl` prints the error. When a Deployment creates Pods, the Deployment itself looks fine: its ReplicaSet tries to create Pods and is refused. Look there:

```bash
kubectl get deploy web -n team-a            # READY 0/3
kubectl describe rs -n team-a -l app=web    # Events: Error creating: ... exceeded quota: team-quota
```

The event names what was requested, what is used and what is allowed, which tells you whether to lower the requests, raise the quota, or remove other workloads.

## LimitRange: per-container defaults and bounds

A LimitRange applies to each container (or Pod, or PersistentVolumeClaim) created in the namespace:

```yaml
apiVersion: v1
kind: LimitRange
metadata:
  name: container-defaults
  namespace: team-a
spec:
  limits:
  - type: Container
    defaultRequest:
      cpu: 100m
      memory: 128Mi
    default:
      cpu: 500m
      memory: 256Mi
    min:
      memory: 64Mi
    max:
      memory: 1Gi
```

- `defaultRequest` fills in requests for containers that set none.
- `default` fills in limits for containers that set none.
- `min` and `max` reject containers whose values are out of range.
- `maxLimitRequestRatio` caps how much larger the limit may be than the request.

A LimitRange is applied when a Pod is created, so existing Pods keep their values. There is no `kubectl create` generator for it: copy the example from the documentation.

## How they work together

Admission runs in order: the LimitRange fills in missing values first, then the ResourceQuota counts the result. So a LimitRange with defaults is the usual fix for "must specify" errors: Pods that set nothing get the defaults and are counted against the quota. If a container sets only a limit, Kubernetes uses the limit as its request too.

## Leave room for rollouts

A quota counts every Pod that exists, including the extra Pods a rolling update creates. A Deployment of 4 replicas with `maxSurge: 1` briefly runs 5 Pods during an update. If the quota fits exactly 4, the new Pod is refused and the rollout stalls, waiting for room that never comes. When you size a quota, add the surge, plus any Jobs and debugging Pods the team runs in the same namespace. The same thinking applies to object counts: a `pods: 10` quota also limits how many completed Job Pods can sit in the namespace until they are cleaned up.

## Try it

1. Create the namespace `team-a` and the quota above.
2. Create `kubectl create deployment web --image=nginx:1.27 --replicas=3 -n team-a` and check `kubectl describe rs -n team-a` for the quota error.
3. Apply the LimitRange above. The ReplicaSet retries on its own after a short back-off; to skip the wait, run `kubectl rollout restart deployment web -n team-a`. Watch the Pods appear with the default requests (`kubectl get pod -n team-a -o yaml | grep -A4 resources`).
4. Scale to 20 replicas and find the next quota event.
5. Clean up: `kubectl delete namespace team-a`.

## Exam tips

- A Deployment with 0 ready replicas and no Pods: run `kubectl describe rs` and read the events.
- If a quota covers CPU or memory, every container needs requests or limits for it, either in the Pod spec or from a LimitRange.
- `kubectl create quota` exists; LimitRange has no generator, so copy the docs example.
- `kubectl describe quota` shows Used against Hard: use it to check how much room is left.

## Key terms

- **ResourceQuota**: hard totals for a namespace: compute, storage and object counts.
- **LimitRange**: per-container (or Pod or claim) defaults, minimums and maximums in a namespace.
- **defaultRequest / default**: the requests and limits a LimitRange fills in.
- **Admission**: the API server step where LimitRange and ResourceQuota are applied.
