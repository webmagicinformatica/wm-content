# Lab: Back up etcd, break the cluster, restore it

**Goal**

Take a snapshot of etcd, the cluster's database, make a change after it, then restore the snapshot and prove the cluster went back in time: the namespace created before the backup exists, and the one created after it doesn't. Finish by checking when your cluster's certificates expire.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 35 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready` (`kubectl get nodes` on `cp1`).
- Everything in this lab runs on `cp1`: `multipass shell cp1`, then use `sudo` where shown.
- A restore replaces the whole cluster state. On this practice cluster that's what we want; on a real one, a restore is a last resort.

## Mark the "before" state

```bash
kubectl create namespace before-backup
kubectl -n before-backup create configmap marker --from-literal=when=before
kubectl get ns
```

You see `before-backup` in the list.

## Find etcd's endpoint and certificates

The exam often gives you these paths, but you should be able to find them yourself. They're flags in the etcd static Pod manifest:

```bash
sudo grep -E 'listen-client-urls|cert-file|key-file|trusted-ca-file|data-dir' \
  /etc/kubernetes/manifests/etcd.yaml
```

You'll see, among others:

- `--listen-client-urls=https://127.0.0.1:2379,...`
- `--trusted-ca-file=/etc/kubernetes/pki/etcd/ca.crt`
- `--cert-file=/etc/kubernetes/pki/etcd/server.crt`
- `--key-file=/etc/kubernetes/pki/etcd/server.key`
- `--data-dir=/var/lib/etcd`

## Install etcdctl and etcdutl

kubeadm runs etcd in a container, so the tools aren't on the node. Install the release that matches your cluster's etcd version.

1. Read the version from the etcd Pod's image:

   ```bash
   kubectl -n kube-system get pod etcd-cp1 -o jsonpath='{.spec.containers[0].image}{"\n"}'
   ```

   It prints something like `registry.k8s.io/etcd:3.6.5-0`. The version is the part before `-0`.

2. Download that release and install both tools. Set your version:

   ```bash
   ETCD_VER=3.6.5
   ARCH=$(dpkg --print-architecture)
   curl -LO "https://github.com/etcd-io/etcd/releases/download/v${ETCD_VER}/etcd-v${ETCD_VER}-linux-${ARCH}.tar.gz"
   tar xzf "etcd-v${ETCD_VER}-linux-${ARCH}.tar.gz"
   sudo install -m 755 "etcd-v${ETCD_VER}-linux-${ARCH}/etcdctl" "etcd-v${ETCD_VER}-linux-${ARCH}/etcdutl" /usr/local/bin/
   etcdctl version
   etcdutl version
   ```

   Both print the version you chose.

## Take the snapshot

1. Save it to `/opt/backup/etcd-snap.db`:

   ```bash
   sudo mkdir -p /opt/backup
   sudo etcdctl --endpoints=https://127.0.0.1:2379 \
     --cacert=/etc/kubernetes/pki/etcd/ca.crt \
     --cert=/etc/kubernetes/pki/etcd/server.crt \
     --key=/etc/kubernetes/pki/etcd/server.key \
     snapshot save /opt/backup/etcd-snap.db
   ```

   It ends with `Snapshot saved at /opt/backup/etcd-snap.db`. `sudo` is needed because the key files are readable by root only.

2. Check the file:

   ```bash
   sudo etcdutl snapshot status /opt/backup/etcd-snap.db -w table
   ```

   A table shows a hash, a revision, the total number of keys and the size (a few MB).

## Make a change after the backup

```bash
kubectl create namespace after-backup
kubectl get ns
```

Both `before-backup` and `after-backup` exist now. If the restore works, `after-backup` will disappear.

## Restore the snapshot

1. Restore into a **new** data directory. This never touches the running database:

   ```bash
   sudo etcdutl snapshot restore /opt/backup/etcd-snap.db --data-dir /var/lib/etcd-restore
   sudo ls /var/lib/etcd-restore
   ```

   You see a `member` folder.

2. Stop the API server and etcd. Moving their manifests out of the manifests folder makes the kubelet stop both static Pods. The API server must be down during a restore, or its cache keeps serving objects the snapshot doesn't have:

   ```bash
   sudo mv /etc/kubernetes/manifests/kube-apiserver.yaml /etc/kubernetes/manifests/etcd.yaml /root/
   watch -n2 'sudo crictl ps --name "etcd|kube-apiserver"'
   ```

   When the list is empty (up to a minute), press Ctrl+C. `kubectl` doesn't answer now; that's expected.

3. Swap the data directories. The old database is kept as `/var/lib/etcd-old`, and the restored one takes its place, so etcd's manifest and kubeadm's configuration stay unchanged:

   ```bash
   sudo mv /var/lib/etcd /var/lib/etcd-old
   sudo mv /var/lib/etcd-restore /var/lib/etcd
   sudo ls /var/lib/etcd
   ```

   You see a `member` folder.

4. Start etcd first, then the API server:

   ```bash
   sudo mv /root/etcd.yaml /etc/kubernetes/manifests/
   watch -n2 'sudo crictl ps --name etcd'
   ```

   When the `etcd` container has been `Running` for about 30 seconds, press Ctrl+C and bring back the API server:

   ```bash
   sudo mv /root/kube-apiserver.yaml /etc/kubernetes/manifests/
   ```

5. Check the API server answers again:

   ```bash
   kubectl get nodes
   ```

   It can take a minute or two. If it still fails after three minutes, restart the kubelet with `sudo systemctl restart kubelet` and wait another minute. Once the nodes answer, restart the kubelet on each node (`sudo systemctl restart kubelet` on `cp1`, `w1` and `w2`), so every component reconnects to the restored state.

## Prove the restore

```bash
kubectl get ns
kubectl -n before-backup get configmap marker -o jsonpath='{.data.when}{"\n"}'
kubectl get pods -A
```

`before-backup` exists and its ConfigMap prints `before`. `after-backup` is gone: the cluster is back at the moment of the snapshot. All nodes are `Ready` and the system Pods are `Running`.

## Check certificate expiry

While you're on the control plane, note when your certificates expire:

```bash
sudo kubeadm certs check-expiration
```

Most certificates expire one year after you ran `kubeadm init` (or after the last upgrade, which renewed them); the CAs last ten years. Write the date down.

**Check your work**

- `/opt/backup/etcd-snap.db` exists and `etcdutl snapshot status` reads it.
- After the restore, `kubectl get ns` lists `before-backup` but not `after-backup`.
- `kubectl get nodes` shows all three nodes `Ready`.

**Clean up**

- Keep `/opt/backup/etcd-snap.db`; it's small.
- Once you're sure the cluster is healthy, remove the old database: `sudo rm -rf /var/lib/etcd-old`.
- Delete the marker namespace: `kubectl delete namespace before-backup`.
