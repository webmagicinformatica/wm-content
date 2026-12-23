# Upgrading a kubeadm cluster to stay ahead of vulnerabilities

A security advisory lands for a vulnerability in the API server. The fix is in the latest patch releases of the three supported minor versions. Your cluster is two minor versions behind the oldest of them, so there is no patched release for you at all. Upgrading isn't only about new features: it is how security fixes reach you.

## Why upgrading is a security control

- The Kubernetes project maintains the **three most recent minor versions**. Security fixes are released as patch versions of those only.
- Each minor version gets roughly a year of patch support, so a cluster that is never upgraded falls out of support within about a year.
- Read the release notes and the security announcements (the Kubernetes security announcement mailing list and the official CVE feed in the documentation) before an upgrade, and check deprecated APIs your manifests still use.

## The rules you must not break

- **Upgrade one minor version at a time**: v1.36 to v1.37, never v1.35 straight to v1.37. Patch versions within a minor can be skipped.
- **Control plane first, then nodes.** The kubelet may be older than the API server (up to three minor versions), but **never newer**.
- kubectl should be within one minor version of the API server.
- Back up etcd before upgrading a production cluster.

## Step 1: the control plane node

On kubeadm clusters, packages come from `pkgs.k8s.io`, which has a separate repository for each minor version. Point it at the new minor first:

```bash
sed -i 's/v1.36/v1.37/' /etc/apt/sources.list.d/kubernetes.list
apt-get update
apt-cache madison kubeadm | head -3            # see the 1.37 patch versions
apt-mark unhold kubeadm
apt-get install -y kubeadm='1.37.*'            # or the exact patch version
apt-mark hold kubeadm
kubeadm version
kubeadm upgrade plan                           # checks, and shows the target
kubeadm upgrade apply v1.37.x                  # use the version the plan shows
```

`kubeadm upgrade apply` upgrades the static pod manifests of the API server, controller manager, scheduler and etcd, renews the control plane certificates, and updates cluster add-ons such as CoreDNS and kube-proxy.

Then upgrade the kubelet and kubectl on the same node:

```bash
kubectl drain cp1 --ignore-daemonsets
apt-mark unhold kubelet kubectl
apt-get install -y kubelet='1.37.*' kubectl='1.37.*'
apt-mark hold kubelet kubectl
systemctl daemon-reload && systemctl restart kubelet
kubectl uncordon cp1
```

On clusters with several control plane nodes, the others run `kubeadm upgrade node` instead of `apply`.

## Step 2: each worker node, one at a time

```bash
# on the worker
sed -i 's/v1.36/v1.37/' /etc/apt/sources.list.d/kubernetes.list && apt-get update
apt-mark unhold kubeadm && apt-get install -y kubeadm='1.37.*' && apt-mark hold kubeadm
kubeadm upgrade node
# from a machine with kubectl
kubectl drain worker1 --ignore-daemonsets --delete-emptydir-data
# on the worker
apt-mark unhold kubelet kubectl && apt-get install -y kubelet='1.37.*' kubectl='1.37.*' && apt-mark hold kubelet kubectl
systemctl daemon-reload && systemctl restart kubelet
# from a machine with kubectl
kubectl uncordon worker1
```

`kubectl drain` cordons the node (no new pods) and evicts its pods so they move elsewhere; DaemonSet pods stay, which is why `--ignore-daemonsets` is needed. Pod disruption budgets are respected, so a drain can wait until it is safe.

## Before you start: a short checklist

- Read the release notes of the target minor version, especially "Urgent upgrade notes" and removed APIs. The `kubectl convert` plugin (installed separately as `kubectl-convert`) and API deprecation warnings in `kubectl` output help you find manifests that need changes.
- Check that every add-on you run (the CNI plugin, ingress controller, storage drivers, admission webhooks) supports the target version. A CNI plugin that doesn't support the new version can leave every node NotReady.
- Take an etcd snapshot (`etcdctl snapshot save`) and keep copies of `/etc/kubernetes`.
- Make sure workloads can survive a node draining: more than one replica, and pod disruption budgets that allow at least one pod to move.

## If something goes wrong

- `kubeadm upgrade apply` checks the cluster first and stops before changing anything if a check fails; read its message, fix the cause, and run it again.
- If it fails part way, it rolls back the control plane manifests it changed, and keeps backups under `/etc/kubernetes/tmp`.
- If a node won't become Ready after the kubelet upgrade, read `journalctl -u kubelet` on that node: a configuration flag removed in the new version is a common cause.
- Never try to fix a failed upgrade by installing a newer kubelet than the API server.

## A worked example: verifying

```bash
kubectl get nodes
# NAME      STATUS   ROLES           VERSION
# cp1       Ready    control-plane   v1.37.x
# worker1   Ready    <none>          v1.37.x
kubectl get pods -A | grep -v Running        # anything unhealthy?
```

The `VERSION` column is the kubelet's version. If a node shows `Ready,SchedulingDisabled`, you forgot to uncordon it.

## Try it

1. On a test kubeadm cluster, run `kubeadm upgrade plan` and read what it would do (it changes nothing).
2. Run `apt-cache madison kubeadm` and see which versions the current repository offers.
3. If you have a disposable cluster one minor behind, follow the steps above on the control plane, then one worker.
4. Nothing to clean up after the plan; after a real upgrade, take a fresh snapshot.

## Exam tips

- Order: repository, kubeadm, `upgrade plan`, `upgrade apply` (first control plane) or `upgrade node` (others), drain, kubelet and kubectl, restart, uncordon.
- `kubectl drain` and `uncordon` run where kubectl works; package commands run on the node itself.
- Upgrade only to the version the task names, and only the nodes it names.
- Don't forget `systemctl daemon-reload` and `systemctl restart kubelet`, then check `kubectl get nodes`.

## Key terms

- **Minor version**: the middle number (1.**37**.2); patch versions are the last number.
- **Version skew**: the allowed version difference between components.
- **Drain / cordon / uncordon**: evict pods and stop scheduling, or allow scheduling again.
- **kubeadm upgrade apply**: upgrades the control plane components on the first control plane node.
