# Rolling updates and rollbacks with Deployments

Your app has a new version, and users are online. You could stop everything and start the new version, but then the site is down for a while. A Deployment can do better: it replaces Pods a few at a time, checks that each new one is ready, and keeps the old ones serving until it is safe to remove them. If something goes wrong, you can go back with one command.

It is like replacing the wheels of a moving train one carriage at a time, never taking more than one carriage out of service.

## What starts a rollout

A Deployment keeps one ReplicaSet for each version of its Pod template. A **rollout** starts only when the **template** changes: a new image, a new environment variable, a changed label or resource request.

- `kubectl set image deployment/web web=nginx:1.29-alpine` changes the image of the container named `web`.
- Editing the manifest and running `kubectl apply` does the same, and keeps Git as the source of truth.
- **Scaling does not start a rollout.** Changing `replicas` only changes the count of the current ReplicaSet.

## Two strategies

| | RollingUpdate (default) | Recreate |
|---|---|---|
| How | New Pods start while old ones still serve | All old Pods stop, then new ones start |
| Downtime | None, if probes and capacity are right | Yes, between stop and start |
| Versions at once | Two, for a while | Never more than one |
| Use when | Most stateless apps | The app can't run two versions side by side |

## Controlling the pace

Two settings under `strategy.rollingUpdate` control a rolling update:

- **maxSurge**: how many Pods may exist **above** the desired count during the rollout.
- **maxUnavailable**: how many Pods may be **below** the desired count, counting only Ready Pods.

Both take a number or a percentage, and both **default to 25%**. A percentage is rounded up for maxSurge and down for maxUnavailable. With 4 replicas, `maxSurge: 1` and `maxUnavailable: 0`, the Deployment adds one new Pod, waits until it is Ready, removes one old Pod, and repeats. You never drop below four serving Pods. A larger maxSurge makes it faster and uses more spare capacity.

## Readiness gates the rollout

A new Pod only counts as available when its **readiness probe** passes. Without a readiness probe, a container counts as ready as soon as it starts, even if the app inside isn't serving yet. Two more fields help:

- `minReadySeconds`: how long a new Pod must stay Ready before it counts as available (default 0).
- `progressDeadlineSeconds`: how long the Deployment may go without progress before it reports the rollout as failed (default 600). The condition `Progressing` becomes `False` with the reason `ProgressDeadlineExceeded`.

## Worked example

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  annotations:
    kubernetes.io/change-cause: "first release: nginx 1.29"
spec:
  replicas: 4
  selector:
    matchLabels:
      app: web
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  minReadySeconds: 5
  progressDeadlineSeconds: 300
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - name: web
        image: nginx:1.29
        ports:
        - containerPort: 80
        readinessProbe:
          httpGet:
            path: /
            port: 80
          periodSeconds: 5
```

The `kubernetes.io/change-cause` annotation is copied to each revision and shown by `kubectl rollout history`, so you can record **why** each version exists. Update it with every change.

## The rollout commands

```bash
kubectl rollout status deployment/web          # wait and report progress
kubectl rollout history deployment/web         # list revisions and change causes
kubectl rollout undo deployment/web            # back to the previous revision
kubectl rollout undo deployment/web --to-revision=1
kubectl rollout pause deployment/web           # batch several changes
kubectl rollout resume deployment/web
kubectl rollout restart deployment/web         # new Pods, same spec
```

An undo is itself a rollout: the Deployment scales the old ReplicaSet back up and the current one down, with the same surge and unavailable limits. `rollout restart` changes an annotation in the template, so every Pod is replaced gradually, which is useful after a ConfigMap change.

## When a rollout gets stuck

Suppose the new image tag doesn't exist, or the new version fails its readiness probe. The new Pods never become Ready, so the Deployment never removes more old Pods than maxUnavailable allows. **Your old Pods keep serving.** `kubectl rollout status` waits and then reports that the deadline was exceeded. The Deployment does not roll back by itself: you fix the template or run `kubectl rollout undo`. This is the main reason readiness probes matter.

## Try it

You need a cluster and kubectl.

1. Save the worked example as `web.yaml` and apply it. Run `kubectl rollout status deployment/web`.
2. Start a rollout: `kubectl set image deployment/web web=nginx:1.29-alpine`, then `kubectl annotate deployment/web kubernetes.io/change-cause="switch to alpine image" --overwrite`.
3. Watch the two ReplicaSets trade Pods: `kubectl get rs -l app=web -w` (press Ctrl+C to stop).
4. Run `kubectl rollout history deployment/web` and read the two revisions.
5. Break it: `kubectl set image deployment/web web=nginx:does-not-exist`. Run `kubectl get pods -l app=web`: one new Pod fails to pull, and four old Pods still run.
6. Roll back: `kubectl rollout undo deployment/web`, then `kubectl rollout status deployment/web`.
7. Clean up: `kubectl delete deployment web`.

## Common mistakes

- No readiness probe, so broken Pods count as ready and the rollout replaces healthy Pods with failing ones.
- `maxSurge: 0` and `maxUnavailable: 0` together: the API server rejects it, because nothing could change.
- Expecting `kubectl scale` to deploy a new version.
- Using the `latest` tag, so the template doesn't change and no rollout starts.
- Forgetting the change cause, so the history doesn't say why each revision exists.

## Key terms

- **Rollout**: the move from one ReplicaSet to another after a template change.
- **maxSurge**: extra Pods allowed above the desired count during a rollout.
- **maxUnavailable**: Pods allowed below the desired count during a rollout.
- **Revision**: a numbered version of the template, kept as an old ReplicaSet.
- **Rollback**: a rollout back to an earlier revision with `kubectl rollout undo`.
