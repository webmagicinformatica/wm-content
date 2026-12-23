# AppArmor profiles for pods: load, apply and verify

A web container has a file-upload bug. An attacker uses it to write a small script into the container and run it. The container runs as a non-root user, but it can still write to its own filesystem. What if the kernel itself refused every write outside one upload folder, whatever the application asked for? That is the kind of rule AppArmor enforces.

## What it is and why it matters

**AppArmor** is a Linux security module, built into the kernel on Ubuntu, Debian and SUSE systems. It confines programs with **profiles**: lists of the files, capabilities and network access a program may use. Because the kernel enforces the profile, it holds even when the application is compromised.

Profiles run in one of two modes:

- **Enforce**: violations are blocked and logged.
- **Complain**: violations are only logged. Use it to learn what a program needs before enforcing.

Container runtimes already apply a default AppArmor profile to containers on AppArmor-enabled nodes. A custom profile lets you be much stricter for a particular workload.

## A simple profile

Profiles live in `/etc/apparmor.d/` on each node. This one allows normal file access except writing:

```
#include <tunables/global>

profile k8s-deny-write flags=(attach_disconnected) {
  #include <abstractions/base>

  file,

  # Deny all file writes.
  deny /** w,
}
```

The name after `profile` (`k8s-deny-write`) is what pods refer to, not the file name.

## Loading it on the node

```bash
apparmor_parser -q /etc/apparmor.d/k8s-deny-write      # load (use -r to replace an existing one)
aa-status | grep k8s-deny-write                         # listed under "profiles are in enforce mode"
```

Profiles are per node: **load the profile on every node where the pod can run**. If a pod is scheduled to a node without the profile, its container is not started, and `kubectl describe pod` shows an error about the AppArmor profile. Use a node selector or node affinity to keep the pod on nodes that have it, or load profiles on all nodes with a DaemonSet or your node image.

## Applying it to a container

Since Kubernetes v1.30, AppArmor is set in `securityContext`, at pod or container level:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: hello-apparmor
spec:
  nodeName: worker1
  containers:
  - name: hello
    image: busybox:1.36
    command: ["sh", "-c", "echo 'Hello AppArmor' && sleep 1h"]
    securityContext:
      appArmorProfile:
        type: Localhost
        localhostProfile: k8s-deny-write
```

`type` can be:

- `RuntimeDefault`: the container runtime's default profile.
- `Localhost`: a profile already loaded on the node, named in `localhostProfile`.
- `Unconfined`: no AppArmor at all. Avoid it.

The older annotation (`container.apparmor.security.beta.kubernetes.io/<container>`) is deprecated; use the field. The restricted Pod Security profile forbids overriding AppArmor to `Unconfined`.

## A worked example: proving it works

```bash
kubectl exec hello-apparmor -- cat /proc/1/attr/current
# k8s-deny-write (enforce)
kubectl exec hello-apparmor -- touch /tmp/test
# touch: /tmp/test: Permission denied
```

The first command shows which profile confines the container's main process, and in which mode. The second shows the rule biting. On the node, denials are logged by the kernel (`journalctl -k | grep apparmor` or `dmesg`).

## Writing your own profiles

Writing a tight profile from scratch is slow. Common approaches: start in complain mode and read the logs, use tools such as `aa-genprof` or `aa-logprof` on a test node, or use a profile generator from a security tool. For exam-style tasks, the profile is usually given; your job is to load it and apply it correctly.

## Try it

1. On a test node with AppArmor enabled, save the profile above as `/etc/apparmor.d/k8s-deny-write` and load it with `apparmor_parser -q`.
2. Check `aa-status` lists it in enforce mode.
3. Create the pod above (set `nodeName` to that node) and run the two `kubectl exec` commands.
4. Clean up: `kubectl delete pod hello-apparmor`; to unload the profile, `apparmor_parser -R /etc/apparmor.d/k8s-deny-write` and delete the file.

## Exam tips

- Use the profile name from inside the file (`profile <name>`), not the file name, in `localhostProfile`.
- Load the profile on the node where the pod will run, then make sure the pod runs there.
- Use `securityContext.appArmorProfile`, not the old annotation.
- Verify with `/proc/1/attr/current` inside the container.

## Key terms

- **AppArmor**: a Linux security module that confines programs with profiles.
- **Profile**: the rules for one program; enforce or complain mode.
- **apparmor_parser**: loads, replaces and removes profiles in the kernel.
- **Localhost profile**: a profile loaded on the node, referred to by name from a pod.
