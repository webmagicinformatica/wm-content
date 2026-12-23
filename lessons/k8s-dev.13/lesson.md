# kubectl debug: ephemeral containers, debugging copies and node shells

You run `kubectl exec -it web -- sh` and get an error: the image has no shell. It is a distroless or minimal image, built with only the app and nothing else, which is good for security and bad for debugging. Another Pod keeps crashing, so there is no running container to exec into at all. `kubectl debug` solves both, and it can also open a shell on a node.

## Why kubectl exec isn't enough

- **Minimal images** have no shell, no `ps`, no `wget` and no package manager. `kubectl exec` can only run what the image contains.
- **Crashing containers** restart again and again. `kubectl exec` needs a running container, and a fix you make inside is lost at the next restart anyway.
- **Node problems**, such as a full disk or a misbehaving runtime, are outside any Pod.

`kubectl debug` has three modes, one for each problem.

## Mode 1: an ephemeral container in the running Pod

An **ephemeral container** is a temporary container added to a Pod that is already running. It brings its own image and tools.

```bash
kubectl debug -it pod/web --image=busybox:1.37 --target=app
```

- `--image` is the image with your tools.
- `--target=app` puts the debug container into the process namespace of the container `app`, so `ps` shows the app's processes. Your container runtime has to support this; common ones do.
- The ephemeral container shares the Pod's network, so `wget -qO- localhost:8080` reaches the app.

Ephemeral containers have no ports, probes or resource settings, and they are never restarted. You can't remove one: after you exit, it stays in the Pod's spec (visible under Ephemeral Containers in `kubectl describe pod`) until the Pod is deleted. The original Pod is not restarted.

## Mode 2: a debugging copy of the Pod

When the Pod keeps crashing, or you want to change it without touching the original, make a **copy**:

```bash
# Same Pod, but container app starts a shell instead of its normal command
kubectl debug pod/web -it --copy-to=web-debug --container=app -- sh

# Same Pod, but container app uses a different image, such as a debug build
kubectl debug pod/web --copy-to=web-debug --set-image=app=registry.example.com/web:1.2-debug

# Same Pod plus a debug container that can see the other containers' processes
kubectl debug pod/web -it --copy-to=web-debug --image=busybox:1.37 --share-processes
```

The first form needs a shell in the app's image; it stops the crash loop because the container runs `sh` instead of the command that crashes. The copy is a new, standalone Pod: no Deployment manages it, and the original keeps running untouched. Delete the copy when you are done.

## Mode 3: a shell on a node

```bash
kubectl debug node/worker-1 -it --image=busybox:1.37
```

This creates a Pod on that node, named `node-debugger-worker-1-` plus a random suffix. It runs in the node's host namespaces, with the node's root filesystem mounted at **/host**. Read `/host/var/log`, check disk space with `df -h /host`, or run `chroot /host` to use the node's own tools. When you exit, the Pod stays: delete it.

## Profiles

`--profile` sets the security settings of the debug container:

| Profile | What it gives you |
|---|---|
| `general` | A reasonable set for most tasks; the default in current kubectl |
| `baseline` | Settings that pass the baseline Pod Security Standard |
| `restricted` | Settings that pass the restricted standard: non-root, no privilege escalation, dropped capabilities |
| `netadmin` | Network admin capabilities, for tools such as `tcpdump` or `ip` |
| `sysadmin` | Privileged, for full access to a node or Pod |

In a namespace that enforces the restricted standard, a debug container that doesn't comply is rejected: use `--profile=restricted`.

## Worked example

The Pod `web` runs a distroless image in the container `app`:

```bash
kubectl exec -it web -c app -- sh                              # fails: no shell in the image
kubectl debug -it pod/web --image=busybox:1.37 --target=app    # a shell beside the app
/ # ps                                                         # the app's process is listed
/ # wget -qO- localhost:8080/healthz                           # call the app over the Pod's network
/ # exit
kubectl describe pod web                                       # Ephemeral Containers: debugger-...
```

## Try it

1. Run a Pod with no shell: `kubectl run web --image=registry.k8s.io/pause:3.10`.
2. Try `kubectl exec -it web -- sh` and read the error.
3. Add an ephemeral container: `kubectl debug -it pod/web --image=busybox:1.37 --target=web`, run `ps` to see the `/pause` process, then `exit`.
4. Make a copy with a debug container: `kubectl debug pod/web -it --copy-to=web-debug --image=busybox:1.37 --share-processes`, run `ps`, then `exit`.
5. List your nodes with `kubectl get nodes`, open a node shell with `kubectl debug node/<node-name> -it --image=busybox:1.37`, run `ls /host`, then `exit`.
6. Clean up: `kubectl delete pod web web-debug`, and delete the `node-debugger-...` Pod that `kubectl get pods` lists.

## Exam tips

- `--target` takes the container name from the Pod spec, not the Pod name. Find it with `kubectl get pod web -o jsonpath='{.spec.containers[*].name}'`.
- `--copy-to` leaves the original Pod running and unchanged; check which Pod a task wants fixed.
- After a node debug session, the debugger Pod remains. Delete it, and the copies you made.
- `kubectl debug` with `-it` attaches to the new container. Without `-it`, add `--attach` or connect later with `kubectl attach`.

## Key terms

- **Ephemeral container**: a temporary container added to a running Pod for debugging; it stays until the Pod is deleted.
- **Distroless image**: an image with the app and its runtime only, without a shell or tools.
- **Debugging copy**: a new Pod made from an existing one with `--copy-to`, changed for debugging.
- **Process namespace sharing**: containers seeing each other's processes, through `--target` or `--share-processes`.
- **Node debugger Pod**: the Pod `kubectl debug node/...` creates, with the node's filesystem at `/host`.
