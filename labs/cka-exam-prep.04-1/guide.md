# Lab: Upgrade the cluster from v1.36 to v1.37

**Goal**

Upgrade your three-node cluster by one minor version, from v1.36 to v1.37, the way the exam expects: the control plane first, then each worker, one node at a time, without taking an application down. A PodDisruptionBudget proves it: at least two of three nginx Pods stay ready throughout.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 40 minutes.
- **Cost:** free.

**Before you start**

- Your cluster runs v1.36 (from the kubeadm lab) and all three nodes are `Ready`.
- Open three terminals: `multipass shell cp1`, `multipass shell w1` and `multipass shell w2`.
- An upgrade can fail halfway. In a real cluster you'd back up etcd first; the next lab teaches that, so on this practice cluster you can go ahead.

## Check where you start

1. On `cp1`:

   ```bash
   kubectl get nodes
   kubeadm version -o short
   kubectl version
   ```

   All nodes show `v1.36.x`, and so do kubeadm and the server.

2. Run a test application with a disruption budget:

   ```bash
   kubectl create deployment web --image=nginx:1.27 --replicas=3
   kubectl create poddisruptionbudget web-pdb --selector=app=web --min-available=2
   kubectl get pdb web-pdb
   ```

   After the Pods start, ALLOWED DISRUPTIONS shows `1`: a drain may evict only one `web` Pod at a time.

3. In a fourth terminal on `cp1`, keep an eye on it for the whole lab:

   ```bash
   kubectl get deploy web -w
   ```

   READY should never drop below `2/3`.

## Upgrade kubeadm on cp1

1. Point the package repository at v1.37:

   ```bash
   sudo sed -i 's/v1.36/v1.37/' /etc/apt/sources.list.d/kubernetes.list
   sudo apt-get update
   apt-cache madison kubeadm | head -3
   ```

   You see `1.37.x-1.1` versions. Pick the newest, for example `1.37.1-1.1`, and use your version wherever this lab says `1.37.1`.

2. Upgrade only kubeadm:

   ```bash
   V=1.37.1-1.1
   sudo apt-mark unhold kubeadm
   sudo apt-get install -y kubeadm=$V
   sudo apt-mark hold kubeadm
   kubeadm version -o short
   ```

   It prints `v1.37.1`.

## Plan and apply on cp1

1. Ask kubeadm what it will do:

   ```bash
   sudo kubeadm upgrade plan
   ```

   It checks the cluster's health, then lists the components and the version you can upgrade to, with the command to run, for example `kubeadm upgrade apply v1.37.1`.

2. Apply it:

   ```bash
   sudo kubeadm upgrade apply v1.37.1
   ```

   Answer `y` when asked. After a few minutes it ends with a message that the cluster was upgraded to `v1.37.1`. It has rewritten the static Pod manifests for etcd, the API server, the controller manager and the scheduler, upgraded CoreDNS and kube-proxy, and renewed the control plane certificates.

3. Check:

   ```bash
   kubectl version
   kubectl get nodes
   ```

   The server is `v1.37.1`, but every node still shows `v1.36.x`. The VERSION column is the **kubelet's** version, and no kubelet has been upgraded yet.

## Upgrade the kubelet on cp1

1. Drain the node:

   ```bash
   kubectl drain cp1 --ignore-daemonsets
   ```

   `cp1` normally runs no `web` Pods, so this finishes quickly.

2. Upgrade the kubelet and kubectl, then restart the kubelet:

   ```bash
   sudo apt-mark unhold kubelet kubectl
   sudo apt-get install -y kubelet=$V kubectl=$V
   sudo apt-mark hold kubelet kubectl
   sudo systemctl daemon-reload
   sudo systemctl restart kubelet
   ```

3. Bring it back:

   ```bash
   kubectl uncordon cp1
   kubectl get nodes
   ```

   `cp1` shows `Ready` and `v1.37.1`. The workers still show `v1.36.x`, which the version skew policy allows: a kubelet may be up to three minor versions older than the API server, never newer.

## Upgrade w1

1. On `w1`, switch the repository and upgrade kubeadm:

   ```bash
   sudo sed -i 's/v1.36/v1.37/' /etc/apt/sources.list.d/kubernetes.list
   sudo apt-get update
   V=1.37.1-1.1
   sudo apt-mark unhold kubeadm
   sudo apt-get install -y kubeadm=$V
   sudo apt-mark hold kubeadm
   ```

2. On `cp1`, drain `w1`:

   ```bash
   kubectl drain w1 --ignore-daemonsets
   ```

   The `web` Pods on `w1` are evicted one at a time and rescheduled on `w2`. If the drain pauses with `Cannot evict pod as it would violate the pod's disruption budget`, that's the budget at work: it waits until a replacement Pod is ready, then continues. If it stops with `cannot delete Pods with local storage`, run it again with `--delete-emptydir-data` added; some add-ons keep scratch data in `emptyDir` volumes.

3. On `w1`, update the node's kubelet configuration:

   ```bash
   sudo kubeadm upgrade node
   ```

   It ends with a message that the configuration for this node was successfully upgraded.

4. Still on `w1`, upgrade the kubelet and kubectl and restart:

   ```bash
   sudo apt-mark unhold kubelet kubectl
   sudo apt-get install -y kubelet=$V kubectl=$V
   sudo apt-mark hold kubelet kubectl
   sudo systemctl daemon-reload
   sudo systemctl restart kubelet
   ```

5. On `cp1`:

   ```bash
   kubectl uncordon w1
   kubectl get nodes
   ```

   `w1` is `Ready` at `v1.37.1`.

## Upgrade w2

Repeat every step of the previous part for `w2`: the repository and kubeadm on `w2`, `kubectl drain w2 --ignore-daemonsets` on `cp1`, `kubeadm upgrade node` and the packages on `w2`, then `kubectl uncordon w2` on `cp1`.

While `w2` drains, the `web` Pods move to `w1`, which is already upgraded.

## Check the system Pods

On `cp1`:

```bash
kubectl get pods -n kube-system
kubectl get pods -n calico-system
```

Everything is `Running`. Calico isn't part of a kubeadm upgrade; in a real cluster, check its release notes for the new Kubernetes version and upgrade it separately if needed.

**Check your work**

- `kubectl get nodes` shows `cp1`, `w1` and `w2` all `Ready` at `v1.37.x`.
- `kubectl get deploy web` shows `3/3`, and the watch terminal never showed fewer than `2/3` ready during the drains.
- `kubectl get pdb web-pdb` shows ALLOWED DISRUPTIONS `1`.

**Clean up**

```bash
kubectl delete deployment web
kubectl delete pdb web-pdb
```

Keep the cluster at v1.37: the following labs use it.
