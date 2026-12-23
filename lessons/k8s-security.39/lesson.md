# Immutable containers at runtime: read-only filesystems, no shells and drift detection

An attacker gets into a web container through an application bug. The first things they try are predictable: download a tool with `curl`, install a package, drop a binary in `/tmp` and run it, or change a config file so they can come back. If the container cannot be changed, every one of those steps fails. That is the idea behind an **immutable container**.

## What immutable means

An immutable container runs exactly what was built into its image, and nothing changes after it starts:

- no packages installed at runtime,
- no new binaries written and run,
- no edited configuration or application files.

If something needs to change, you build a new image and roll it out. The running container is never patched in place. This also makes behaviour predictable, which makes unusual behaviour easier to spot.

## How to make a container immutable

**1. A read-only root filesystem.** Set `readOnlyRootFilesystem: true` in the container's `securityContext`. Nothing can be written to the image's files. Most apps still need a few writable paths, such as `/tmp`, a cache or a PID file: mount an `emptyDir` at exactly those paths.

**2. No shell or package manager in the image.** Minimal or distroless images contain the application and its runtime, without `sh`, `bash`, `apt` or `curl`. An attacker who gets code execution has no tools to work with.

**3. Non-root and no privilege escalation.** `runAsNonRoot: true` and `allowPrivilegeEscalation: false` mean that even writable paths and mounted volumes are limited to what an ordinary user can change.

**4. No privileged mode and no writable host paths.** A privileged container or a `hostPath` mount can change the node, which defeats the point.

## Fragile tricks to avoid

You may see a pod that removes its own shell at start-up, for example with a `startupProbe` or a command that runs `rm /bin/sh` before the app starts. This is fragile: it needs a writable filesystem to work, it leaves every other binary in place, and it is easy to get wrong. Prefer images that were built without the tools in the first place.

## A worked example

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web-immutable
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 101
  containers:
  - name: web
    image: nginxinc/nginx-unprivileged:1.27
    securityContext:
      readOnlyRootFilesystem: true
      allowPrivilegeEscalation: false
      capabilities:
        drop: ["ALL"]
    volumeMounts:
    - {name: tmp, mountPath: /tmp}
  volumes:
  - {name: tmp, emptyDir: {}}
```

Check it:

```bash
kubectl exec web-immutable -- touch /usr/share/nginx/html/x   # Read-only file system
kubectl exec web-immutable -- touch /tmp/x                    # works: an emptyDir
```

The `nginx-unprivileged` image runs as an ordinary user and listens on an unprivileged port (8080), so it needs no capabilities and suits a read-only root.

The same `touch` in a pod without `readOnlyRootFilesystem` succeeds, and an attacker could drop a binary there and run it. If the app fails to start after you make the root read-only, read its logs: it usually names the path it needs to write, and you add an `emptyDir` for that path.

## Detecting drift

**Drift** is any change to a running container compared with its image. Even with prevention in place, you want to know when someone tries. Falco's default rules include detection of a binary being run that was not part of the container's image, and you can write rules for writes below directories such as `/bin`, `/usr/bin` or `/etc` inside containers, or for package managers being run. A drift alert from an immutable workload is a strong sign of an attack, because the workload has no legitimate reason to change.

## Finding pods that are not immutable

A common task: "find the pods in this namespace that are not immutable and delete them" (or fix their deployments). Look at each pod's spec:

```bash
kubectl get pods -n prod -o yaml | grep -E "name:|readOnlyRootFilesystem|privileged|hostPath"
kubectl get pods -n prod -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.containers[*].securityContext.readOnlyRootFilesystem}{"\t"}{.spec.containers[*].securityContext.privileged}{"\n"}{end}'
```

A pod is not immutable if a container has `privileged: true`, if `readOnlyRootFilesystem` is missing or `false`, or if it mounts a writable `hostPath`. Read the task's own definition carefully and apply it exactly.

## Try it

1. On a test cluster, create `web-immutable` from the example, and a second pod with the same image but no `securityContext`.
2. Run the two `touch` commands in each pod and compare.
3. Run the `jsonpath` command and find the pod without a read-only root.
4. Clean up: `kubectl delete pod web-immutable` and the second pod.

## Exam tips

- `readOnlyRootFilesystem: true` is set per container, with `emptyDir` volumes for the paths the app writes.
- When a task says to delete non-immutable pods, check `privileged`, `readOnlyRootFilesystem` and `hostPath` for every container.
- If the pod belongs to a deployment, change or scale the deployment, or the pod comes back.
- Verify with `touch` inside the container: the error should be "Read-only file system".

## Key terms

- **Immutable container**: a container that runs only what is in its image and cannot be changed while running.
- **Drift**: a difference between a running container and its image.
- **Distroless image**: an image with the app and its runtime, without a shell or package manager.
- **emptyDir**: a scratch volume that lives as long as the pod.
