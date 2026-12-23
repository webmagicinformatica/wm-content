# Blue-green strategy: active and preview services, promotion and scale-down

A payments team wants to test a new version with real infrastructure before any customer touches it. When they switch, they want every user on the new version at once, with no mix of old and new. And if something goes wrong, they want to switch back within seconds. That is a blue-green release, and Argo Rollouts runs it with two Services.

## Two Services, two ReplicaSets

A blue-green Rollout uses `spec.strategy.blueGreen`:

- **`activeService`** (required): the Service that carries production traffic. It points at the current, stable version.
- **`previewService`** (optional): a second Service that points at the new version before promotion, so you can test it without serving users.

The controller points each Service at one ReplicaSet by adding the `rollouts-pod-template-hash` to its selector. In the steady state, both Services point at the same ReplicaSet.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: web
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
        image: argoproj/rollouts-demo:blue
  strategy:
    blueGreen:
      activeService: web-active
      previewService: web-preview
      autoPromotionEnabled: false
      scaleDownDelaySeconds: 30
```

You create the two Services yourself, both with the selector `app: web`. The controller adds the hash.

## The sequence of a blue-green update

1. You change the pod template, for example the image from `blue` to `green`.
2. The controller creates a new ReplicaSet and points `previewService` at it. `activeService` still points at blue.
3. The new ReplicaSet scales up to `spec.replicas`, or to `previewReplicaCount` if you set it.
4. When its pods are available, `prePromotionAnalysis` runs, if you set it.
5. The Rollout promotes, or pauses and waits for you (see below).
6. **Promotion**: the controller points `activeService` at green. All production traffic moves at once.
7. `postPromotionAnalysis` runs, if you set it. When it passes, green is marked stable.
8. After `scaleDownDelaySeconds`, blue scales down.

## Promotion settings

- **`autoPromotionEnabled`** defaults to `true`. The Rollout promotes as soon as the new ReplicaSet is fully available and any pre-promotion analysis has passed.
- Set it to **`false`** and the Rollout pauses just before the switch. It waits for `kubectl argo rollouts promote web`. This is the usual choice when a person tests the preview first.
- **`autoPromotionSeconds`**: with auto-promotion on, wait this many seconds in the paused state and then promote by itself. It is ignored when `autoPromotionEnabled` is `false`.

## Scale-down delay and fast rollback

**`scaleDownDelaySeconds`** keeps the old ReplicaSet running after the switch. The default is 30 seconds. This gives every node time to update its network rules before the old pods go away. It is also your fast rollback window: while blue is still running, going back is only a Service selector change. Raise it, for example to 600, if you want a longer window.

During the pre-promotion pause, `kubectl argo rollouts abort web` leaves the active Service on blue and scales green down.

## Analysis before and after the switch

- **`prePromotionAnalysis`** runs against the new version before the active Service switches. If it fails, the Rollout aborts and production traffic never reaches the new version.
- **`postPromotionAnalysis`** runs after the switch. If it fails or errors, the Rollout aborts and switches the active Service back to the previous ReplicaSet.

Both take `templates` and `args`, the same as canary analysis.

## Two more fields, in one line each

- **`previewReplicaCount`**: run fewer pods for the preview to save resources. The ReplicaSet scales up to full size before the switch.
- **`antiAffinity`**: keep new pods off the nodes that run the old version.

## Blue-green vs canary

| | Blue-green | Canary |
|---|---|---|
| Traffic shift | All at once | Step by step |
| Second copy | A full copy (unless `previewReplicaCount`) | A small copy that grows |
| Test before users | Yes, through the preview Service | Only on the canary's share of users |
| Rollback | Point the active Service back | Send traffic back to stable |
| Needs a traffic router | No | Only for exact weights |

Blue-green suits apps that cannot run two versions for the same user at the same time. Canary suits apps where you want real user traffic to judge the new version.

## Worked example

`web` runs `blue` with three replicas and `autoPromotionEnabled: false`. You set the image to `green`. Three green pods start. `web-preview` now selects green, and `web-active` still selects blue. You port-forward `web-preview` and test it. Then you run `promote`. `web-active` switches to green. For 30 seconds blue keeps running, then it scales down to zero.

## Try it

1. Create the Rollout above and two Services, `web-active` and `web-preview`, both selecting `app: web` on port 8080.
2. Run `kubectl argo rollouts set image web web=argoproj/rollouts-demo:green`.
3. Run `kubectl get svc web-active web-preview -o wide` and compare the selectors.
4. Run `kubectl argo rollouts promote web` and watch the active selector change.
5. Clean up: `kubectl delete rollout web` and `kubectl delete svc web-active web-preview`.

## Exam tips

- `activeService` is required; `previewService` is optional.
- `autoPromotionEnabled` defaults to `true`; `false` pauses before the switch until `promote`.
- `scaleDownDelaySeconds` defaults to 30 seconds and keeps the old version for fast rollback.
- Pre-promotion analysis blocks the switch; post-promotion analysis can switch back.

## Key terms

- **Active Service**: the Service for production traffic.
- **Preview Service**: the Service that points at the new version before promotion.
- **Promotion**: pointing the active Service at the new ReplicaSet.
- **Scale-down delay**: the time the old ReplicaSet keeps running after promotion.
