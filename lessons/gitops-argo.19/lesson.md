# Canary strategy: steps, setWeight, pause and traffic routing

You want the new version of a checkout service to see one request in five first. Then you want to wait until someone has looked at the dashboards, and after that move on in a few timed stages. In Argo Rollouts you write that plan as a list of canary steps, and the controller follows it.

## Canary steps

The `spec.strategy.canary.steps` list runs in order every time the pod template changes. The main step types are:

| Step | What it does |
|---|---|
| `setWeight: 20` | Send 20% of traffic to the canary |
| `pause: {duration: 10m}` | Wait ten minutes, then continue. Units are `s`, `m` and `h`; a bare number means seconds |
| `pause: {}` | Wait with no time limit, until someone promotes the Rollout |
| `setCanaryScale` | Set the number of canary pods separately from the traffic weight (needs a traffic router) |
| `analysis` | Run an analysis and continue only if it succeeds |
| `experiment` | Run versions side by side for a time, with analysis |

```yaml
spec:
  replicas: 5
  strategy:
    canary:
      steps:
      - setWeight: 20
      - pause: {}              # wait for a person
      - setWeight: 50
      - pause: {duration: 10m} # wait ten minutes
      - setWeight: 100
```

When the last step finishes, the canary becomes the new stable version. The very first time a Rollout is created there is nothing to compare against, so it goes straight to 100% and skips the steps.

## Without a traffic router: weights from pod counts

If you set no `trafficRouting`, one ordinary Service selects both the stable and the canary pods. The controller can only approximate the weight by changing how many pods each ReplicaSet has. It picks the closest whole number of pods. With ten replicas, `setWeight: 10` gives one canary pod and nine stable pods. With five replicas, the smallest real step is 20%, one pod out of five.

In this mode `maxSurge` and `maxUnavailable` decide how many pods the controller may add or remove while it moves to each new ratio. Both default to 25%, like a Deployment. If you leave out `steps` completely, a canary Rollout behaves like a rolling update.

## With a traffic router: exact weights

For exact splits such as 5%, Argo Rollouts can drive a traffic router: the NGINX Ingress Controller, Istio, the AWS Load Balancer Controller (ALB), Traefik, Kong, APISIX, SMI, Gateway API through a plugin, and others. You add two Services and a `trafficRouting` block:

```yaml
strategy:
  canary:
    canaryService: web-canary   # selects only canary pods
    stableService: web-stable   # selects only stable pods
    trafficRouting:
      nginx:
        stableIngress: web      # your existing Ingress
    steps:
    - setWeight: 5
    - pause: {duration: 5m}
```

The controller adds the `rollouts-pod-template-hash` selector to each Service, so each one points at one version. Then it sets the weight on the router, for example a canary Ingress for NGINX or the route weights in an Istio VirtualService. Now 5% means 5% of requests, whatever the pod count.

By default the stable ReplicaSet stays at full size during the whole update, so an abort can move all traffic back at once. Set `dynamicStableScale: true` to scale the stable ReplicaSet down as the canary weight goes up. This saves capacity, but an abort then has to scale stable back up. With a traffic router, `setCanaryScale` can also run more or fewer canary pods than the weight suggests, for example `setCanaryScale: {replicas: 3}` while the weight stays at 0.

## Promote, abort and retry

```bash
kubectl argo rollouts promote web          # finish the current pause, go to the next step
kubectl argo rollouts promote web --full   # skip all remaining steps and analysis
kubectl argo rollouts abort web            # set the canary weight to 0, back to stable
kubectl argo rollouts retry rollout web    # start the aborted update again
```

## What paused and aborted look like

- At a `pause` step, the Rollout status phase is **Paused**. Argo CD shows the resource, and the app's health, as **Suspended**.
- After an abort, all traffic goes back to the stable ReplicaSet and the canary scales down. The phase is **Degraded**, because the desired pod template, the new image, is not what is running. It stays Degraded until you run `retry`, or set the image back to the stable version. In Git-managed setups, that means reverting the commit.

## Worked example: 20, pause, 50, pause, 100

A Rollout has ten replicas and the steps above, with no traffic router. You change the image.

1. `setWeight: 20`: two canary pods, eight stable. About 20% of requests reach the canary.
2. `pause: {}`: the Rollout waits. `get rollout --watch` shows `Status: Paused` and `Step: 1/5`.
3. You check the dashboards and run `promote`.
4. `setWeight: 50`: five and five.
5. `pause: {duration: 10m}`: the controller waits ten minutes by itself.
6. `setWeight: 100`: all ten pods run the new version, which becomes stable.

## Try it

1. Apply the canary example from the Argo Rollouts getting-started guide.
2. Update the image with `kubectl argo rollouts set image`.
3. Watch with `kubectl argo rollouts get rollout rollouts-demo --watch` and note the step count.
4. Run `promote` at the first pause, then start another update and `abort` it.
5. Clean up: `kubectl delete rollout rollouts-demo` and `kubectl delete service rollouts-demo`.

## Exam tips

- `pause: {}` with no duration waits until `promote`. A duration continues on its own.
- Without `trafficRouting`, the weight is the ratio of canary pods to stable pods.
- With a traffic router you set `canaryService`, `stableService` and a `trafficRouting` provider.
- `abort` returns traffic to stable and the Rollout shows Degraded. A paused Rollout shows Suspended in Argo CD.
- `promote --full` skips all remaining steps and analysis.

## Key terms

- **setWeight**: the share of traffic for the canary.
- **pause**: a step that waits for a time or for a promote.
- **Traffic router**: an ingress controller or service mesh that splits traffic by weight.
- **dynamicStableScale**: scale the stable ReplicaSet down as the canary grows.
- **Abort**: return to the stable version and mark the Rollout Degraded.
