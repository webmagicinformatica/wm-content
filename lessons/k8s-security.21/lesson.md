# seccomp for pods: RuntimeDefault, Localhost profiles and blocked syscalls

Many container escapes in recent years needed one unusual system call: `unshare` to create new namespaces, `keyctl`, or a call into a rarely used kernel feature. Ordinary web apps never make those calls. If the kernel simply refused them for your containers, a whole class of attacks would fail before it started. That is what seccomp does.

## What it is and why it matters

A **system call** (syscall) is how a program asks the kernel to do something: open a file, start a process, open a socket. Linux has a few hundred of them. **seccomp** (secure computing mode) lets a process install a filter so the kernel refuses some calls, usually with an "operation not permitted" error.

Container runtimes ship a **default seccomp profile** that blocks dozens of dangerous or rarely needed calls while allowing what normal applications use. But in Kubernetes, pods run **Unconfined** (no seccomp) unless you ask for a profile, or turn on the kubelet's default.

## The three profile types

```yaml
securityContext:
  seccompProfile:
    type: RuntimeDefault
```

- **RuntimeDefault**: the container runtime's default profile. The right choice for most workloads.
- **Localhost**: a custom profile file on the node, named with `localhostProfile`.
- **Unconfined**: no filtering. Avoid it.

Set it at pod level (applies to all containers) or container level (overrides the pod). The **restricted** Pod Security profile requires `RuntimeDefault` or `Localhost`.

## Custom profiles

Custom profiles are JSON files under the kubelet's seccomp directory on **each node**, `/var/lib/kubelet/seccomp/`. `localhostProfile` is a path **relative to that directory**:

```json
{
  "defaultAction": "SCMP_ACT_ALLOW",
  "syscalls": [
    { "names": ["mkdir", "mkdirat"], "action": "SCMP_ACT_ERRNO" }
  ]
}
```

Saved as `/var/lib/kubelet/seccomp/profiles/no-mkdir.json`, a pod uses it with:

```yaml
securityContext:
  seccompProfile:
    type: Localhost
    localhostProfile: profiles/no-mkdir.json
```

Actions you will meet:

| Action | Effect |
|---|---|
| `SCMP_ACT_ALLOW` | Allow the call |
| `SCMP_ACT_ERRNO` | Refuse it with an error |
| `SCMP_ACT_LOG` | Allow it and log it (useful to learn what an app uses) |
| `SCMP_ACT_KILL_PROCESS` | Kill the process |

The safest profiles do the opposite of the example: `defaultAction: SCMP_ACT_ERRNO` with an allow-list of the calls the app needs. Building such a list by hand is hard; tools such as the Security Profiles Operator can record what a workload uses. As with AppArmor, **the file must exist on the node where the pod runs**, or the container fails to start.

## seccomp, AppArmor and capabilities together

These controls overlap but are not the same:

| Control | What it limits | Example |
|---|---|---|
| **Linux capabilities** | Privileged operations the process may perform | Without `NET_ADMIN`, the process can't change network settings |
| **seccomp** | Which system calls the process may make at all | `unshare` refused, so no new namespaces |
| **AppArmor** | Which files, paths and network access the program may use | No writes anywhere under `/` |

A hardened container usually has all three: capabilities dropped to none (or almost none), `RuntimeDefault` seccomp, and the runtime's default AppArmor profile or a custom one. Each one stops attacks the others miss, which is defence in depth at the level of a single process.

## When something breaks

A workload that worked unconfined may fail under `RuntimeDefault` because it uses a call the default profile blocks. The symptoms are errors such as "operation not permitted" in the app's logs, often at start-up. To find the call, run it with a profile whose default action is `SCMP_ACT_LOG`, read the kernel's audit lines on the node, and either change the app or build a Localhost profile that allows just that call. Don't fall back to `Unconfined` for the whole pod.

## Making RuntimeDefault the default

The kubelet can apply `RuntimeDefault` to every pod that doesn't set a profile. In `/var/lib/kubelet/config.yaml`:

```yaml
seccompDefault: true
```

then `systemctl restart kubelet`. Test workloads first: a few programs need calls the default profile blocks.

## A worked example: seeing the filter

```bash
kubectl exec seccomp-demo -- grep Seccomp /proc/1/status
# Seccomp:  2          (0 = none, 2 = filter mode)
kubectl exec seccomp-demo -- mkdir /tmp/x
# mkdir: can't create directory '/tmp/x': Operation not permitted
```

With an `SCMP_ACT_LOG` profile, each matching call is logged by the kernel on the node: look in `journalctl -k` or `/var/log/syslog` for audit lines that mention the syscall number and the process.

## Try it

1. On a test node, create `/var/lib/kubelet/seccomp/profiles/` and save the `no-mkdir.json` profile there.
2. Create a busybox pod on that node with the `Localhost` profile and `command: ["sleep","3600"]`.
3. Check `Seccomp: 2` in `/proc/1/status` and try `mkdir /tmp/x` in the container.
4. Create a second pod with `RuntimeDefault` and check its status line.
5. Clean up: delete both pods and the profile file.

## Exam tips

- `localhostProfile` is relative to `/var/lib/kubelet/seccomp/`: write `profiles/name.json`, not the full path.
- Copy the profile to the node where the pod will run (check with `kubectl get pod -o wide`).
- "Use the runtime's default seccomp profile" means `type: RuntimeDefault`.
- Check `Seccomp: 2` in `/proc/1/status` to prove a filter is active.

## Key terms

- **Syscall**: a request from a program to the kernel.
- **seccomp**: a kernel feature that filters syscalls for a process.
- **RuntimeDefault**: the container runtime's built-in seccomp profile.
- **seccompDefault**: the kubelet setting that applies RuntimeDefault to every pod.
