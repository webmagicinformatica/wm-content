# Inspecting a running app: kubectl logs, events, top, exec and port-forward

A user says your web app is "slow and sometimes broken". You could guess, restart things and hope. Or you could ask the cluster five plain questions, each answered by one kubectl command: What did the app print? What happened to it? How much is it using? What does it look like inside? Does it answer? None of these needs extra tools beyond the metrics add-on, and they are the core of observability tasks.

## What did it print: kubectl logs

`kubectl logs` shows a container's standard output and standard error.

| Command | What it shows |
|---|---|
| `kubectl logs web-abc` | The logs of the Pod's only (or default) container |
| `kubectl logs web-abc -c app` | One container of a multi-container Pod |
| `kubectl logs web-abc --previous` | The **previous** instance, the one that crashed before the restart |
| `kubectl logs web-abc -f` | Follow new lines as they arrive (Ctrl+C to stop) |
| `kubectl logs web-abc --tail=50 --since=10m` | Only the last 50 lines, from the last ten minutes |
| `kubectl logs -l app=web --all-containers --prefix` | Every Pod with the label, every container, each line marked with its source |
| `kubectl logs deploy/web` | One Pod of the Deployment, picked for you |

With a label selector, `kubectl logs` prints only the last 10 lines of each Pod unless you set `--tail`. When a container keeps restarting, its current logs may be empty: `--previous` is where the error is. Logs are stored on the node and removed with the Pod, so a deleted Pod's logs are gone; for longer history you need a log collector.

## What happened to it: events

Events record what the cluster did: scheduling, image pulls, probe failures, restarts, kills for running out of memory. By default the API server keeps them for one hour.

```bash
kubectl get events --sort-by=.lastTimestamp                         # oldest first, newest at the bottom
kubectl get events --field-selector involvedObject.name=web-abc     # only one object
kubectl events --for pod/web-abc                                    # the same, sorted by time
kubectl events --types=Warning                                      # only warnings
```

`kubectl describe pod web-abc` shows the same events at the bottom of its output, next to each container's state, last state and restart count.

## How much is it using: kubectl top

`kubectl top` shows current CPU and memory use. It needs the **Metrics API**, which **metrics-server** provides; without it you get an error that the Metrics API is not available.

```bash
kubectl top nodes
kubectl top pods --containers            # one line per container
kubectl top pods -A --sort-by=memory     # the biggest users first
```

CPU is shown in millicores (`250m` is a quarter of a core) and memory with suffixes such as `Mi`. The numbers are recent samples, not history. Compare them with the Pod's requests and limits: memory close to the limit suggests the next restart is an out-of-memory kill.

## What does it look like inside: kubectl exec

`kubectl exec -it web-abc -c app -- sh` opens a shell in a running container. Inside, check what the app sees:

- `env` for the environment variables it was given
- `cat /etc/app/app.conf` for a mounted config file
- `wget -qO- http://localhost:8080/healthz` or `curl localhost:8080/healthz` to call the app from inside its own Pod

For one command, skip the shell: `kubectl exec web-abc -c app -- env`. This works only if the image has a shell and the tools; minimal images often have neither. Anything you change inside a container is lost when it restarts, so a fix you find there must go into the manifest.

## Does it answer: kubectl port-forward

`kubectl port-forward` opens a tunnel from your machine to a Pod, through the API server:

```bash
kubectl port-forward pod/web-abc 8080:80    # local 8080 to the Pod's port 80
kubectl port-forward svc/web 8080:80        # picks one Pod behind the Service
```

Then `curl localhost:8080` from your machine. It runs until you press Ctrl+C, and listens only on your own machine unless you add `--address`. Forwarding to a Service picks a single Pod, so it doesn't test load balancing.

## Everything at a glance

```bash
kubectl get pods -o wide        # Pod IP, node and restarts
kubectl get pods -o custom-columns='NAME:.metadata.name,NODE:.spec.nodeName,RESTARTS:.status.containerStatuses[0].restartCount'
```

## Worked example

A Deployment `web` shows Pods with a rising RESTARTS count:

```bash
kubectl get pods -l app=web -o wide          # web-abc: RESTARTS 4
kubectl logs web-abc -c app --previous --tail=20   # "cannot read /etc/app/app.conf"
kubectl events --for pod/web-abc             # Back-off restarting failed container
kubectl describe pod web-abc | grep -A4 Mounts       # the volume is mounted elsewhere
```

The logs of the crashed instance name the missing file, the events confirm the restart loop, and the Mounts list shows the volume is not where the app looks. A crashing container can't be reliably exec'd into, so read the spec instead.

## Try it

1. Create a Deployment: `kubectl create deployment web --image=nginx:1.27 --replicas=2`.
2. Read one Pod's logs with `kubectl logs deploy/web`, then all of them with `kubectl logs -l app=web --prefix`.
3. Run `kubectl events --for deployment/web`, then `kubectl top pods` if metrics-server is installed.
4. Open a shell with `kubectl exec -it deploy/web -- sh`, run `env`, then `exit`.
5. Run `kubectl port-forward deploy/web 8080:80` and, in a second terminal, `curl -I localhost:8080`.
6. Clean up: stop the port-forward with Ctrl+C and run `kubectl delete deployment web`.

## Exam tips

- A Pod in CrashLoopBackOff: read `kubectl logs <pod> --previous` first, then the events.
- `kubectl get events` isn't sorted by time; add `--sort-by=.lastTimestamp` or use `kubectl events`.
- When a task asks you to save output, redirect it: `kubectl logs web-abc -c app > /path/the/task/names`.
- `kubectl top` errors mean the Metrics API isn't available, not that the app is idle.

## Key terms

- **Previous container**: the instance of a container that ran before its last restart.
- **Event**: a short-lived record of something the cluster did to an object.
- **Metrics API**: the API that `kubectl top` reads, served by metrics-server.
- **Port-forward**: a tunnel from a local port to a port on a Pod.
