# Canary releases with labels, replica ratios and a shared Service

A new version of your web app passed every test, but you still don't trust it with all your users at once. You would rather let a small share of real traffic reach it, watch what happens, and then decide. That is a **canary release**: the new version gets a little traffic first, like the canary miners once carried to warn them early. On plain Kubernetes you can build one from two Deployments and one Service, with no extra tools.

## How the traffic splits

You run two Deployments of the same app:

- **Stable**: `web-stable`, 9 replicas of the current version, with the labels `app=web` and `track=stable`.
- **Canary**: `web-canary`, 1 replica of the new version, with the labels `app=web` and `track=canary`.

The Service `web` selects only `app=web`. It doesn't care about `track`, so all 10 ready Pods are its endpoints. Each new connection goes to one of those ready Pods, so over many connections about one in ten, roughly 10%, reaches the canary.

The share follows the Pod counts:

| Stable replicas | Canary replicas | Canary share (roughly) |
|---|---|---|
| 9 | 1 | 10% |
| 3 | 1 | 25% |
| 1 | 1 | 50% |

Only **ready** Pods receive traffic. If the canary's readiness probe fails, the canary gets nothing, which protects users while you look into it.

## Watching, promoting and rolling back

While the canary runs, watch it closely:

- **Logs**: `kubectl logs -l app=web,track=canary --tail=50`
- **Errors and restarts**: `kubectl get pods -l track=canary` (the RESTARTS column) and `kubectl describe pod`
- **Readiness**: the READY column, and whether its IP is in the Service's EndpointSlices

Then decide:

- **Promote**: increase the canary step by step and reduce stable (`kubectl scale deployment web-canary --replicas=5` and `web-stable --replicas=5`), and finally move stable to the new image and delete the canary.
- **Roll back**: `kubectl delete deployment web-canary`. Stable never changed, so all traffic is back on the old version as soon as the canary Pods are gone.

## Limits of the plain approach

- The split follows **Pod counts**, not exact percentages. For 10% you need ten Pods; for 1% you would need a hundred.
- Connections are spread across Pods without regard to who the user is. You can't send only one user group, region or header to the canary.
- Long-lived connections stay on the Pod they first reached, so the real share can drift from the ratio.

For finer control, other tools split traffic by weight or by request: **Gateway API** HTTPRoute `backendRefs` with weights, a **service mesh**, or **Argo Rollouts**, which automates canary steps.

## Canary or rolling update

A Deployment's **rolling update** also runs old and new Pods side by side, but only on its way to replacing every Pod. It keeps going until all Pods run the new version, unless it fails or you pause it. A canary is a separate Deployment that stays at a small share for as long as you want, and stable is untouched until you decide.

## Worked example

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-canary
spec:
  replicas: 1
  selector:
    matchLabels:
      app: web
      track: canary
  template:
    metadata:
      labels:
        app: web
        track: canary
    spec:
      containers:
      - name: web
        image: nginx:1.27
---
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
  ports:
  - port: 80
    targetPort: 80
```

`web-stable` is the same Deployment with `track: stable`, 9 replicas and the image `nginx:1.26`. Each Deployment's own selector includes `track`, so the two never claim each other's Pods. Count which version answers:

```bash
kubectl run tmp --rm -it --image=busybox:1.37 -- sh -c \
  'for i in $(seq 1 20); do wget -S -O /dev/null http://web 2>&1 | grep Server:; done'
```

Each request opens a new connection, so about two of the twenty lines show `nginx/1.27`. With only twenty requests, the exact count varies from run to run.

## Try it

1. Apply `web-stable` (9 replicas, `nginx:1.26`), `web-canary` and the Service from the example.
2. Run the counting loop and note how many answers come from `nginx/1.27`.
3. Scale the canary to 3 replicas and stable to 3, and run the loop again: about half the answers now come from the canary.
4. Roll back with `kubectl delete deployment web-canary` and run the loop once more: every answer comes from `nginx/1.26`.
5. Clean up: `kubectl delete deployment web-stable` and `kubectl delete service web`.

## Exam tips

- The Service must select only the shared label (`app=web`). If it also selects `track=stable`, the canary gets no traffic.
- A task that asks for "about 20% to the new version" with 5 Pods in total means 4 stable replicas and 1 canary.
- Generate both Deployments with `kubectl create deployment ... --dry-run=client -o yaml` and set the labels, because the generator only adds `app=<name>`.
- Check the split by counting: the Service's EndpointSlices should list the Pod IPs of both Deployments.

## Key terms

- **Canary release**: sending a small share of traffic to a new version before all of it.
- **Stable track**: the Deployment that runs the current version and serves most traffic.
- **Replica ratio**: the proportion of canary Pods to all Pods, which sets the rough traffic share.
- **Promote**: move the new version to all replicas once the canary has proven itself.
