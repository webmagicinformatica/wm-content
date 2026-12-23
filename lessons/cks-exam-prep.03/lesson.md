# CKS exam technique: contexts, speed and the documentation you may use

Two candidates know the same material. One passes comfortably; the other runs out of time after an API server edit that wouldn't come back and two tasks done on the wrong host. The difference is a routine. Hands-on exams reward people who work the same careful way on every task.

## A five-step routine for every task

1. **Read the whole task**, including the infobox with the host name and any context, and note exactly what must be true at the end.
2. **Go to the right place**: `ssh <host>` from base, then `sudo -i` if you need node files. If the task names a kubectl context, run `kubectl config use-context <name>`.
3. **Back up** anything you will edit: `cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml.bak`. Never leave the backup in the manifests folder.
4. **Make the change** with the fastest safe method.
5. **Verify like the grader**, then `exit` back to base before the next task.

## Speed without risk

- **Generate YAML instead of typing it**: `kubectl run`, `kubectl create deployment|role|rolebinding|secret|ingress ... --dry-run=client -o yaml > file.yaml`, then edit.
- **`kubectl explain`** shows fields and their documentation: `kubectl explain pod.spec.securityContext.seccompProfile`.
- **vim settings** for YAML: `:set et ts=2 sw=2` (or put `set et ts=2 sw=2 ai` in `~/.vimrc`); `:set paste` before pasting from the docs.
- **`yq`** is installed on task hosts: `yq '.spec.containers[0].securityContext' pod.yaml`.
- **`kubectl replace --force -f file.yaml`** deletes and recreates an object, useful for pod spec changes that can't be applied in place.
- **Search the docs** with the site's search box, then copy the example closest to the task.

## When the API server doesn't come back

Many tasks edit `/etc/kubernetes/manifests/kube-apiserver.yaml`. If `kubectl` stops answering:

```bash
crictl ps -a | grep kube-apiserver         # Exited or missing?
crictl logs <container-id> 2>&1 | tail     # the API server's own complaint
journalctl -u kubelet | tail -20           # manifest parse errors appear here
ls /var/log/pods/ | grep apiserver         # logs survive restarts
```

Typical causes: a typo in a flag, a file referenced by a flag that isn't mounted into the pod (every new file needs a `volume` and a `volumeMount`), or YAML indentation. If you can't see the fault within a few minutes, restore the backup, get the cluster healthy, and come back to the task later.

## The documentation, by topic

You can't bring bookmarks, so know where things are:

| Topic | Where in the allowed docs |
|---|---|
| NetworkPolicy, Ingress TLS, RBAC, service accounts, Pod Security, seccomp, AppArmor, audit, encryption at rest, RuntimeClass, ValidatingAdmissionPolicy, kubeadm upgrade | kubernetes.io/docs (Concepts, Tasks and Reference sections) |
| Falco rules and fields | falco.org/docs |
| Cilium policies and encryption | docs.cilium.io |
| Istio PeerAuthentication | istio.io/latest/docs |
| etcdctl | etcd.io/docs |
| SBOM generation with bom | kubernetes-sigs.github.io/bom |

## Managing two hours

- With 15 to 20 tasks, you have about **six to eight minutes per task**. Tasks have different weights, shown with each one.
- **Do quick wins first.** If a task is taking much longer than its weight deserves, flag it and move on.
- **Partial credit exists**: a task half done is worth more than a task not started.
- Keep **10 to 15 minutes** at the end to return to flagged tasks.

## A worked example

A task: "On host cks-node3, ensure pods in namespace `team-a` use the RuntimeDefault seccomp profile." You `ssh cks-node3`, set the context if given, list the pods' owners, and edit the Deployment templates (not the pods) to add `seccompProfile: {type: RuntimeDefault}`. You wait for the rollout, then check one new pod with `kubectl get pod -o jsonpath='{.spec.securityContext}'`, and `exit`.

## Try it

1. Add the vim settings to `~/.vimrc` on your lab's control plane node.
2. Generate a Role, a RoleBinding and an Ingress with `--dry-run=client -o yaml` without looking anything up.
3. Break a copy of the API server manifest on purpose (a misspelt flag), watch it fail with `crictl`, read the error, and restore the backup.
4. Clean up: make sure the API server is healthy (`kubectl get nodes`).

## Exam tips

- Every task: right host, right context, backup, change, verify, exit.
- New files referenced by API server flags need a volume and volumeMount.
- `crictl` and `journalctl -u kubelet` work when `kubectl` doesn't.
- Change Deployments, not their pods; pods are replaced.
- Watch the clock: move on from a task that is eating your time.

## Key terms

- **Context**: a kubeconfig entry that selects a cluster, user and namespace.
- **Dry run**: generating an object without creating it (`--dry-run=client -o yaml`).
- **crictl**: the command-line client for the container runtime.
- **Partial credit**: marks for the parts of a task you completed.
