# Blue/green deployments with two Deployments and a Service selector switch

You are about to release a new version of a web app, and a rolling update makes you uneasy: for a few minutes, some users would get the old version and some the new one, and undoing it means another rollout. Blue/green avoids both. You run the old and the new version side by side at full size, test the new one while it gets no traffic, and then move all traffic at once by changing one field on a Service.

Think of a railway switch: both tracks are ready, and you only move the points.

## How it works on plain Kubernetes

Kubernetes has no blue/green object. You build it from parts you already know:

- **Two Deployments**, `web-blue` (the current version) and `web-green` (the new one). Their Pods carry the labels `app=web` and either `version=blue` or `version=green`.
- **One Service**, `web`, whose selector is `app=web,version=blue`. A Service sends traffic to the ready Pods that match all of its selector labels, so only blue Pods get traffic.
- Green runs at **full size** but receives no production traffic, because no Pod of it matches the Service's selector.

The release is a change of the Service's selector from `version=blue` to `version=green`. The Service's EndpointSlices are updated to the green Pods, and new connections go to green. Long-lived connections that were already open to blue may stay there until they close, which is one more reason to keep blue running for a while.

## Steps of a release

1. **Deploy green** next to blue, with the same number of replicas.
2. **Test green** while it is private: `kubectl port-forward deploy/web-green 8080:80` and `curl localhost:8080`, or a separate test Service that selects `app=web,version=green`.
3. **Switch** the Service selector to green, with `kubectl patch` or `kubectl edit service web`.
4. **Watch** green under real traffic.
5. **Roll back** if needed by switching the selector back to blue. It takes effect as fast as the switch did, because blue is still running.
6. **Retire blue** only when green is proven: delete it, or scale it to zero and keep the Deployment for the next release.

## Cost and gain

| | Blue/green | Rolling update |
|---|---|---|
| Pods during a release | Twice the normal number | A few extra (`maxSurge`) |
| Versions serving at once | One | Two, for a while |
| Switch | Instant, all at once | Gradual, Pod by Pod |
| Rollback | Change the selector back | Another rollout (`kubectl rollout undo`) |
| Testing before users see it | Yes, on full-size green | No |

The cost is capacity: for the length of the release, you need room in the cluster for both versions at full size. The gain is an instant switch and an instant rollback.

## Worked example

The blue Deployment. Note that its own `selector` includes `version`, so the two Deployments never claim each other's Pods:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-blue
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web
      version: blue
  template:
    metadata:
      labels:
        app: web
        version: blue
    spec:
      containers:
      - name: web
        image: nginx:1.26
        ports:
        - containerPort: 80
```

`web-green` is the same file with `blue` replaced by `green` in the name and labels, and the image `nginx:1.27`. The Service:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
    version: blue
  ports:
  - port: 80
    targetPort: 80
```

Test green, switch, and check where traffic goes:

```bash
kubectl port-forward deploy/web-green 8080:80     # in a second terminal: curl -I localhost:8080
kubectl patch service web -p '{"spec":{"selector":{"app":"web","version":"green"}}}'
kubectl get endpointslices -l kubernetes.io/service-name=web -o wide
kubectl get pods -l app=web,version=green -o wide  # compare the Pod IPs
```

To roll back, run the same `kubectl patch` with `"version":"blue"`.

## Try it

1. Apply `web-blue`, `web-green` and the Service `web` from the example.
2. Start a test Pod and call the Service: `kubectl run tmp --rm -it --image=busybox:1.37 -- wget -S -O /dev/null http://web`. The `Server` header starts with `nginx/1.26`.
3. Switch the selector to green with `kubectl patch` and repeat the call. The header now starts with `nginx/1.27`.
4. Switch back to blue, call again, and see the old version answer.
5. Clean up: `kubectl delete deployment web-blue web-green` and `kubectl delete service web`.

## Exam tips

- `kubectl create deployment web-blue --image=nginx:1.26` labels the Pods `app=web-blue`. Generate the YAML with `--dry-run=client -o yaml` and set the labels and the selector the task asks for.
- A Deployment's `spec.selector` can't be changed after it is created. Get the labels right before the first apply.
- A Service selector matches Pods that have **all** of its labels. If the Service selects only `app=web`, it sends traffic to blue and green together.
- Verify the switch: `kubectl describe service web` or the EndpointSlices must list only the new Pods' IPs.

## Key terms

- **Blue/green deployment**: two full environments, one live and one idle, with traffic switched between them all at once.
- **Service selector**: the labels a Service uses to choose the Pods it sends traffic to.
- **EndpointSlice**: the object that lists the addresses of the Pods behind a Service.
- **Rollback**: returning traffic to the previous version; in blue/green, switching the selector back.
