# Progressive delivery: why a rolling update isn't enough

It is Friday afternoon. You change the image tag of a busy service and apply it. Kubernetes starts a rolling update, and within two minutes every pod runs the new version. Then the error rate climbs. The new version has a bug that only shows under real traffic, and by now it is serving all of your users. Nothing in the rolling update looked at the error rate. It only checked that each new pod was ready.

This is the gap that progressive delivery fills.

## How a Deployment rolling update works

A Kubernetes Deployment with the `RollingUpdate` strategy replaces old pods with new ones a few at a time. Two fields control the pace:

- **`maxSurge`**: how many extra pods may exist above the desired count during the update. The default is 25%.
- **`maxUnavailable`**: how many pods may be unavailable during the update. The default is 25%.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 4
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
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
        image: nginx:1.27
```

The Deployment controller creates a new ReplicaSet, scales it up and scales the old one down. It moves on as soon as new pods pass their readiness probe.

## What a rolling update cannot do

- **No real control over speed.** The update runs as fast as pods become ready. You cannot say "stay at 10% for an hour".
- **No pause on metrics.** Readiness probes check one pod. They do not check the error rate or latency your users see. You can run `kubectl rollout pause` by hand, but nothing pauses or reverts on its own when a metric goes bad.
- **No traffic split.** A Service sends traffic to every ready pod with a matching label. So the share of traffic a new version gets is roughly its share of pods. With four replicas, the smallest step is about 25%.
- **No automatic rollback.** If the update stalls, `progressDeadlineSeconds` marks it as failed, but the Deployment does not go back by itself. You run `kubectl rollout undo`.

## What progressive delivery adds

Progressive delivery means releasing a new version to a small part of your users first, checking metrics, and then either continuing or rolling back, ideally without a person watching. It has three parts:

1. **Expose a little.** Send a small share of traffic, or a separate test endpoint, to the new version.
2. **Measure.** Query metrics such as success rate and latency for the new version.
3. **Decide.** If the metrics are good, continue. If they are bad, roll back to the stable version automatically.

Two strategies are common: blue-green and canary.

## Blue-green

You run two full copies of the application. Blue is the current version and serves users. Green is the new version and receives no user traffic while you test it. When green is ready, you switch all traffic to it at once. Blue stays running for a while, so rollback is just switching traffic back.

## Canary

You send a growing share of traffic to the new version, step by step: for example 10%, then 50%, then 100%. Between steps you pause and check metrics. If anything looks wrong, you send all traffic back to the stable version. Only the users in the canary share ever see the problem.

| | Rolling update | Blue-green | Canary |
|---|---|---|---|
| Traffic to new version | Grows with pod count | 0%, then 100% at once | Step by step, e.g. 10%, 50%, 100% |
| Metric checks | None built in | Before or after the switch | Between steps |
| Rollback | Manual `rollout undo` | Switch back to the old copy | Send traffic back to stable |
| Extra capacity | A few surge pods | A full second copy | A small second copy |

## The cost

Progressive delivery is not free:

- **Extra capacity.** Blue-green needs a full second copy for a while. A canary needs fewer extra pods, but still some.
- **A traffic manager for exact splits.** Without an ingress controller or service mesh that can split traffic by weight, the split is only as fine as your pod count.
- **Good metrics.** Automatic decisions are only as good as the metrics behind them. You need a monitoring system and queries that really show whether users are happy.

## Worked example: ten replicas

Say a service runs ten replicas.

- With a rolling update and the defaults, Kubernetes may add up to three new pods (25% of ten, rounded up) and take down at most two (25%, rounded down). Within a minute or two the new version serves all traffic.
- With a canary through a traffic manager, the new version first gets 10% of requests. You watch the success rate for ten minutes. It holds, so you move to 50%, check again, then 100%. If the success rate had dropped at 10%, only one request in ten would have hit the bug, and all traffic would go back to the stable version.

## Try it

You need a kind cluster or any test cluster.

1. Create a Deployment: `kubectl create deployment web --image=nginx:1.26 --replicas=4`.
2. Update the image: `kubectl set image deployment/web nginx=nginx:1.27`.
3. Watch it: `kubectl rollout status deployment/web`, then `kubectl get rs` to see the old and new ReplicaSets.
4. Notice that nothing paused and nothing checked a metric.
5. Clean up: `kubectl delete deployment web`.

## Exam tips

- Know the two rolling update fields, `maxSurge` and `maxUnavailable`, and that both default to 25%.
- A rolling update has no traffic split and no metric-based pause or rollback. That is the reason progressive delivery tools exist.
- Blue-green: two full versions, switch at once, fast rollback. Canary: a growing share of traffic, step by step.
- Without a traffic manager, the canary share is approximated by the ratio of pods.

## Key terms

- **Rolling update**: replacing pods gradually, controlled by `maxSurge` and `maxUnavailable`.
- **Progressive delivery**: releasing to a small part of users, measuring, then continuing or rolling back automatically.
- **Blue-green**: two full copies, with all traffic switched from one to the other at once.
- **Canary**: a new version that gets a growing share of traffic in steps.
- **Traffic manager**: an ingress controller or service mesh that can split traffic by weight.
