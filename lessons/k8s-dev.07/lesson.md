# Multi-container patterns in practice: sidecar, ambassador and adapter

Your web app writes its access log to a file, and the team wants every line sent to a central log store. You could add log-shipping code to the app, but then every app needs that code, in every language. A simpler answer is to put a second, small container in the same Pod that does only that job. Three well-known patterns describe what such helpers do: **sidecar**, **ambassador** and **adapter**.

A helper container is like a co-driver: same car, same road, a different job.

## What containers in one Pod share

A Pod is a group of containers that are scheduled together on one node. Inside the Pod:

- **Network**: all containers share one network namespace. They have the same IP address and reach each other on `localhost`. Two containers can't listen on the same port.
- **Volumes**: a volume declared in the Pod can be mounted by any of its containers. Two containers that mount the same `emptyDir` see the same files.
- **Separate**: each container has its own image, its own filesystem, its own `resources` (requests and limits) and its own probes.

Processes are separate too, unless you set `shareProcessNamespace: true` on the Pod.

## How helpers start and stop

**Init containers** (`spec.initContainers`) run one at a time, in order. Each must exit successfully before the next one starts, and all must finish before the app containers start. They suit set-up work, such as waiting for a database or writing a config file.

A **native sidecar** is an init container with `restartPolicy: Always`. Native sidecars are stable since Kubernetes v1.33. Such a container:

- starts in its place in the init order, and the next container starts as soon as it has started (and passed its startup probe, if it has one);
- keeps running beside the app, and is restarted if it exits;
- may have liveness, readiness and startup probes, which plain init containers can't;
- is stopped after the app containers when the Pod shuts down, so it can ship the last log lines;
- does not keep a Job's Pod from completing.

Before native sidecars, a helper was just another entry in `containers`. That still works, but the start order isn't guaranteed and a Job's Pod never completes while the helper keeps running.

## The three patterns

| Pattern | What the helper does | Typical example |
|---|---|---|
| Sidecar | Adds a feature next to the app | A log shipper tailing a file in a shared `emptyDir`, or a proxy |
| Ambassador | Forwards the app's outgoing connections | A database proxy: the app connects to `localhost`, the proxy reaches the real database |
| Adapter | Converts the app's output into a standard format | An exporter that turns an app's status page into metrics a monitoring system can scrape |

The **sidecar** extends the app without changing it. The **ambassador** represents the app to the outside world: the app always connects to a fixed address on `localhost`, and only the ambassador knows where the real backend is and how to reach it, for example over an encrypted connection. The **adapter** works the other way: it makes the app's output look like what other tools expect.

All three are ordinary containers. The pattern is in the job they do, not in a special field.

## Worked example: a log shipper as a native sidecar

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  volumes:
  - name: logs
    emptyDir: {}
  initContainers:
  - name: log-shipper
    image: busybox:1.37
    restartPolicy: Always
    command: ["sh", "-c", "touch /var/log/app/access.log; tail -F /var/log/app/access.log"]
    volumeMounts:
    - name: logs
      mountPath: /var/log/app
  containers:
  - name: app
    image: busybox:1.37
    command: ["sh", "-c", "while true; do echo \"$(date) GET /\" >> /var/log/app/access.log; sleep 5; done"]
    volumeMounts:
    - name: logs
      mountPath: /var/log/app
```

The app appends a line every five seconds. The sidecar prints every new line to its own standard output, where a real shipper would send it on. Apply and read each container separately:

```bash
kubectl apply -f web.yaml
kubectl get pod web                     # READY 2/2: the app and the sidecar
kubectl logs web -c log-shipper -f      # the sidecar's output
kubectl exec -it web -c app -- sh       # a shell in the app container
```

Without `-c`, `kubectl logs` and `kubectl exec` pick a default container and print a "Defaulted container" message, which is easy to miss. `kubectl logs web --all-containers` prints every container's logs.

An ambassador looks the same in YAML. For example, a container running `alpine/socat` with the arguments `TCP-LISTEN:5432,fork,reuseaddr` and `TCP:db.example.com:5432` listens on port 5432 inside the Pod and forwards each connection to `db.example.com`, while the app connects to `localhost:5432`.

## Try it

1. Save the Pod above as `web.yaml` and run `kubectl apply -f web.yaml`.
2. Watch it start with `kubectl get pod web -w` until READY shows `2/2`.
3. Read the sidecar's output with `kubectl logs web -c log-shipper` and check that a new line appears every five seconds.
4. Open a shell in the app with `kubectl exec -it web -c app -- sh` and run `ls /var/log/app`, then `exit`.
5. Run `kubectl describe pod web` and find `log-shipper` under Init Containers.
6. Clean up: `kubectl delete pod web`.

## Exam tips

- `restartPolicy: Always` goes on the init container's entry, not on the Pod spec. The Pod's own `restartPolicy` is a different field.
- Always pass `-c <container>` to `kubectl logs` and `kubectl exec` in a multi-container Pod, so you read the container the task names.
- You can't add a container to a running Pod with `kubectl edit`. Export the YAML, add it and use `kubectl replace --force -f`.
- Sharing files needs the same volume mounted in both containers; the mount paths may differ, but the volume name must match.
- Check your work with `kubectl get pod` (the READY column) and `kubectl describe pod` (each container's state).

## Key terms

- **Sidecar**: a helper container that adds a feature, such as log shipping, next to the app.
- **Native sidecar**: an init container with `restartPolicy: Always` that starts before the app and stops after it.
- **Ambassador**: a helper that forwards the app's outgoing connections from `localhost` to the real backend.
- **Adapter**: a helper that converts the app's output into a standard format.
- **emptyDir**: a volume that lives as long as the Pod and can be shared by its containers.
