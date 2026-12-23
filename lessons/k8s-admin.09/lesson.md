# Backing up and restoring etcd: etcdctl snapshot save and etcdutl snapshot restore

Someone deletes a namespace by mistake, or an upgrade goes wrong and the cluster's data is damaged. On a cluster you built with kubeadm, the way back is an etcd snapshot. This page shows how to take one, check it and restore the cluster from it.

## Why etcd is the backup that matters

etcd is the key-value store behind the Kubernetes API. Every object you create, from Pods and Deployments to Secrets and RBAC rules, is stored there. The API server is the only component that talks to it.

That makes an etcd snapshot the single most important backup of a cluster's state. Keep it together with the cluster's certificates in `/etc/kubernetes/pki`, because a restored etcd is only useful to a control plane that trusts it.

A snapshot is a save point. When you restore it, the cluster goes back to exactly that moment, and everything created after it is gone.

## Find the endpoint and the certificates

On a kubeadm cluster, etcd runs as a static Pod on each control plane node. Its manifest, `/etc/kubernetes/manifests/etcd.yaml`, tells you everything `etcdctl` needs:

| Flag in etcd.yaml | Used by etcdctl as | Usual kubeadm value |
|---|---|---|
| `--listen-client-urls` | `--endpoints` | `https://127.0.0.1:2379` |
| `--trusted-ca-file` | `--cacert` | `/etc/kubernetes/pki/etcd/ca.crt` |
| `--cert-file` | `--cert` | `/etc/kubernetes/pki/etcd/server.crt` |
| `--key-file` | `--key` | `/etc/kubernetes/pki/etcd/server.key` |
| `--data-dir` | where the data lives | `/var/lib/etcd` |

```bash
sudo grep -E -- '--(listen-client-urls|trusted-ca-file|cert-file|key-file|data-dir)=' /etc/kubernetes/manifests/etcd.yaml
```

etcd only accepts clients with a certificate signed by its own CA, so all three TLS flags are required.

## Take a snapshot

```bash
sudo mkdir -p /opt/backup
sudo etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /opt/backup/etcd-snap.db
```

The command prints `Snapshot saved at /opt/backup/etcd-snap.db`. Then check the file with `etcdutl`, which works on files and needs no connection:

```bash
sudo etcdutl snapshot status /opt/backup/etcd-snap.db --write-out=table
```

The table shows a hash, the revision, the number of keys and the size. If `etcdctl` or `etcdutl` isn't installed on the node, download the etcd release that matches your cluster's etcd version: it contains both.

## Restore a snapshot

Restoring is done with `etcdutl snapshot restore`. The old `etcdctl snapshot restore` and `etcdctl snapshot status` were removed in etcd 3.6, the version current Kubernetes runs. The restore writes a brand new data directory; it never touches the running one.

```bash
sudo etcdutl snapshot restore /opt/backup/etcd-snap.db --data-dir /var/lib/etcd-restore
```

Now point the etcd static Pod at the new directory. In `etcd.yaml`, find the `hostPath` volume named `etcd-data` and change its path:

```yaml
  volumes:
  - hostPath:
      path: /var/lib/etcd-restore
      type: DirectoryOrCreate
    name: etcd-data
```

The container still mounts it at `/var/lib/etcd`, so `--data-dir` can stay as it is. When you save the file, the kubelet restarts etcd with the restored data. The API server reconnects after a minute or two; until then `kubectl` may refuse connections. Watch with `sudo crictl ps` until the etcd and kube-apiserver containers are running again.

## Stop writers during a restore

Anything written to the cluster during a restore is lost or confuses the controllers. On a real cluster, stop the API servers first: move the `kube-apiserver.yaml` manifest out of `/etc/kubernetes/manifests` on every control plane node, restore, then move it back. Controllers then reconcile the cluster towards the restored state.

## Managed Kubernetes

On a managed service you don't reach etcd at all: the provider runs it and backs it up. There, backing up your workloads is a job for a tool such as Velero, which exports Kubernetes objects and volume snapshots through the API.

## Try it

1. On a kubeadm control plane node, create a namespace `before-backup`.
2. Read the etcd flags from `/etc/kubernetes/manifests/etcd.yaml` and save a snapshot to `/opt/backup/etcd-snap.db` (create the folder first).
3. Check it with `etcdutl snapshot status`.
4. Create a namespace `after-backup`, then restore the snapshot into `/var/lib/etcd-restore` and change the `etcd-data` hostPath.
5. When the API server answers, run `kubectl get ns`: `before-backup` is there and `after-backup` is not.
6. Clean up: delete the `before-backup` namespace. Keep the backup file somewhere safe or delete it.

## Exam tips

- Copy the endpoint and the three certificate paths from `etcd.yaml` instead of typing them from memory: tasks may use non-default paths.
- Save the snapshot to exactly the path the task names; the checker looks there.
- Restore with `etcdutl snapshot restore --data-dir` to a new directory, then change the `etcd-data` hostPath in the manifest.
- After editing the manifest, be patient: the API server can take a minute or two to answer. Check with `crictl ps` rather than editing again.
- A restore removes everything created after the snapshot; that's expected, not a failure.

## Key terms

- **etcd**: the consistent key-value store that holds all Kubernetes API objects.
- **Snapshot**: a point-in-time copy of the etcd database in one file.
- **etcdctl**: the etcd client that talks to a running member (used for `snapshot save`).
- **etcdutl**: the etcd utility that works on files offline (used for `snapshot status` and `snapshot restore`).
- **Data directory**: where an etcd member keeps its database on disk (`/var/lib/etcd` on kubeadm clusters).
