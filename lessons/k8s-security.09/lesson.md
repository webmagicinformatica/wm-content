# The CIS Kubernetes Benchmark with kube-bench: read a finding, fix the setting

An auditor asks whether your clusters follow the CIS Kubernetes Benchmark. You open the benchmark and find a document with well over a hundred numbered checks. Reading it line by line against every node would take days. kube-bench does the reading for you and leaves you with the short list that actually fails.

## What it is and why it matters

The **Center for Internet Security (CIS)** publishes benchmarks: consensus checklists of secure settings. The **CIS Kubernetes Benchmark** covers:

- **Control plane components**: the API server, controller manager and scheduler flags, and the permissions on their manifest and configuration files.
- **etcd**: TLS between clients and peers, and the data directory.
- **Control plane configuration**: authentication and logging, such as audit logs.
- **Worker nodes**: kubelet settings and the permissions on kubelet files.
- **Policies**: RBAC, service accounts, Pod Security, network policies and Secrets.

Each check has a number (for example `1.2.x` for API server checks, `4.2.x` for kubelet checks), a description, how to audit it and how to fix it. Some checks are **automated** (a tool can decide), others are **manual** (a person must judge).

**kube-bench**, an open-source tool from Aqua Security, runs the automated checks on a node and reports the result of each one.

## How kube-bench works

You can run kube-bench as a binary on a node or as a Kubernetes Job that mounts the node's directories. The project ships Job manifests for control plane and worker nodes:

```bash
kubectl apply -f https://raw.githubusercontent.com/aquasecurity/kube-bench/main/job-master.yaml
kubectl logs job/kube-bench-master
```

Useful options when you run the binary:

- `kube-bench run --targets master` (or `node`, `etcd`, `controlplane`, `policies`) runs one group.
- `kube-bench run --check 1.2.17` runs one check by number.
- kube-bench detects the Kubernetes version and picks the matching benchmark version.

Each result is **PASS**, **FAIL**, **WARN** (usually a manual check) or **INFO**. A remediation section at the end explains how to fix every failure, and a summary counts each status.

## Where the fixes go

Most findings point to one of three places:

| Finding about | Where to fix it | How it takes effect |
|---|---|---|
| API server, controller manager, scheduler, etcd flags | `/etc/kubernetes/manifests/<component>.yaml` on the control plane node | The kubelet sees the file change and recreates the static pod |
| Kubelet settings | `/var/lib/kubelet/config.yaml` (or kubelet flags) on each node | `systemctl restart kubelet` |
| File permissions and owners | The files named in the check | Immediately (`chmod`, `chown`) |

Always back up a manifest before editing it, and keep the backup **outside** `/etc/kubernetes/manifests`: the kubelet would try to run any YAML file left in that folder as another static pod.

## A worked example

A run on the control plane node shows:

```
[FAIL] 1.2.15 Ensure that the --profiling argument is set to false (Automated)
```

The remediation says: edit the API server pod specification file `/etc/kubernetes/manifests/kube-apiserver.yaml` on the control plane node and set `--profiling=false`.

```bash
cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml.bak
vim /etc/kubernetes/manifests/kube-apiserver.yaml     # add - --profiling=false under command
watch crictl ps                                        # the kube-apiserver container restarts
kube-bench run --targets master --check 1.2.15         # now PASS
```

On a worker, a kubelet failure such as "Ensure that the --anonymous-auth argument is set to false" is fixed in the kubelet configuration file:

```yaml
authentication:
  anonymous:
    enabled: false
```

followed by `systemctl restart kubelet`.

The exact check numbers change between benchmark versions, so search the output by the description, not by number.

## Other ways to check

Trivy can run compliance reports against a cluster with `trivy k8s --compliance=k8s-cis-1.23 --report summary` (the available compliance specs are listed in its documentation). Managed services such as EKS, AKS and GKE have their own CIS benchmark versions, because the provider runs the control plane.

## Try it

1. On a test kubeadm cluster, apply the kube-bench master Job and read its logs.
2. Pick one FAIL line and read its remediation text.
3. Back up the file, apply the fix, and wait for the component to restart.
4. Run the check again and confirm it passes.
5. Clean up: `kubectl delete job kube-bench-master`, and keep your backup in `/root`.

## Exam tips

- Tasks often give you kube-bench output or a list of failing checks. Fix exactly what is listed, in the file the remediation names.
- After editing a static pod manifest, wait for the pod to come back (`crictl ps`, `kubectl get pods -n kube-system`) before moving on.
- After editing `/var/lib/kubelet/config.yaml`, restart the kubelet and check `systemctl status kubelet`.
- Never leave a backup YAML inside `/etc/kubernetes/manifests`.

## Key terms

- **CIS Kubernetes Benchmark**: a numbered checklist of secure Kubernetes settings.
- **kube-bench**: a tool that runs the benchmark's automated checks on a node.
- **Remediation**: the fix kube-bench prints for each failing check.
- **Static pod**: a pod the kubelet runs from a file in its manifest folder, used for control plane components.
