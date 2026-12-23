# securityContext in depth: non-root, capabilities, read-only root filesystem and privilege escalation

An attacker finds a bug in a web app and gets a shell inside its container. What happens next depends almost entirely on a few lines of YAML. If the container runs as root, keeps its Linux capabilities and can write anywhere, the attacker can install tools, change binaries and try to reach the node. If it runs as an ordinary user with no capabilities and a read-only filesystem, the same shell can do very little. Those lines live in the pod's `securityContext`.

## What it is and why it matters

A `securityContext` tells the container runtime how to start a process: which user and group it runs as, which kernel privileges it keeps and which files it may change. There are two places to set it:

- **Pod level** (`spec.securityContext`) applies to every container in the pod.
- **Container level** (`spec.containers[].securityContext`) applies to one container.

Some fields exist only at one level. Where a field exists at both, **the container setting overrides the pod setting**.

## Pod-level fields

| Field | What it does |
|---|---|
| `runAsUser` | The user ID for every container's processes |
| `runAsGroup` | The primary group ID |
| `runAsNonRoot` | The kubelet refuses to start a container whose user would be root (UID 0) |
| `fsGroup` | A group that owns supported volumes and is added to every process |
| `supplementalGroups` | Extra group IDs added to every process |
| `seccompProfile` | The seccomp profile, for example `type: RuntimeDefault` |

`runAsUser`, `runAsGroup`, `runAsNonRoot` and `seccompProfile` can also be set per container. `fsGroup` and `supplementalGroups` are pod-level only.

## Container-level fields

- **`allowPrivilegeEscalation: false`** stops a process from gaining more privileges than its parent, for example through a setuid binary such as `sudo`.
- **`privileged: false`** keeps the default. A privileged container gets every capability and access to the node's devices, which is close to being root on the node.
- **`readOnlyRootFilesystem: true`** makes the container's own filesystem read-only, so an attacker cannot drop new binaries or change config.
- **`capabilities`**: Linux splits root's power into capabilities. Use `drop: ["ALL"]` and add back only what the app really needs, such as `NET_BIND_SERVICE` to listen on a port below 1024.

The restricted Pod Security profile requires most of these: non-root, no privilege escalation, all capabilities dropped (only `NET_BIND_SERVICE` may be added) and a `RuntimeDefault` or `Localhost` seccomp profile.

## Host settings to avoid

These fields sit on the pod spec, not in `securityContext`, but they break the isolation between container and node:

- `hostPID: true` shows the node's processes inside the container.
- `hostIPC: true` shares the node's inter-process communication.
- `hostNetwork: true` puts the pod on the node's network, with access to every port listening there.
- `hostPath` volumes mount node directories, such as `/` or `/var/run`, into the container.

Leave them out unless the workload is a node agent that truly needs them.

## Writable paths with a read-only root

Many apps need to write somewhere, often `/tmp` or a cache directory. Keep the root filesystem read-only and mount an `emptyDir` volume at exactly those paths. The app can write there, and nowhere else.

## A worked example

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: hardened
spec:
  securityContext:
    runAsUser: 1000
    runAsGroup: 3000
    fsGroup: 2000
    runAsNonRoot: true
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh", "-c", "sleep 3600"]
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop: ["ALL"]
    volumeMounts:
    - name: tmp
      mountPath: /tmp
  volumes:
  - name: tmp
    emptyDir: {}
```

Check each setting from inside the container:

```bash
kubectl exec hardened -- id                    # uid=1000 gid=3000, with group 2000 in the list
kubectl exec hardened -- grep Cap /proc/1/status   # CapEff and CapBnd are all zeros
kubectl exec hardened -- touch /test           # Read-only file system
kubectl exec hardened -- touch /tmp/test       # works: /tmp is an emptyDir
```

Each check matches a line of YAML: `id` proves the user and groups, the `Cap` lines prove the capabilities were dropped, and the two `touch` commands prove the root is read-only while `/tmp` stays writable.

## Try it

1. Save the pod above as `hardened.yaml` and run `kubectl apply -f hardened.yaml`.
2. Run the four `kubectl exec` checks and compare the output with the comments.
3. Change `runAsUser` to `0`, delete and re-create the pod, and read the error in `kubectl describe pod hardened`: `runAsNonRoot` stops it.
4. Clean up with `kubectl delete pod hardened`.

## Exam tips

- Read whether the task wants a field on the pod or on one container. `fsGroup` and `supplementalGroups` only work at pod level.
- `allowPrivilegeEscalation`, `privileged`, `readOnlyRootFilesystem` and `capabilities` are container-level only. Putting them under `spec.securityContext` is rejected as an unknown field.
- A read-only root often breaks an app until you add an `emptyDir` for the paths it writes.
- Verify inside the container with `id`, `grep Cap /proc/1/status` and `touch`, not only by reading the YAML.

## Key terms

- **securityContext**: the pod or container settings that control user, privileges and filesystem access.
- **Capability**: one slice of root's power, such as binding low ports or changing file owners.
- **Privilege escalation**: a process gaining more privileges than the one that started it.
- **fsGroup**: a group that owns volumes and is added to every process in the pod.
- **emptyDir**: a scratch volume that lives as long as the pod.
