# Troubleshooting the control plane: API server, scheduler, controller manager and etcd

You run `kubectl get pods` and get "connection refused". Or every new Pod stays `Pending` with no events at all. Or you scale a Deployment and nothing happens. Each of these points to a different control plane component. On a kubeadm cluster those components are static Pods on the control plane node, so you can find and fix them even when kubectl doesn't answer. This page shows how.

## Map the symptom to the component

| Symptom | Likely component |
|---|---|
| kubectl: "connection refused" or timeouts to port 6443 | API server, or etcd behind it |
| New Pods stay `Pending`, no node assigned and no scheduling events | Scheduler |
| Deployments don't create ReplicaSets or Pods; deleted Pods aren't replaced | Controller manager |
| The API server starts, then fails or restarts; errors about storage | etcd |

The API server needs etcd. If etcd is down, the API server can't serve requests either, so "connection refused" can be an etcd problem one step further back.

## Where the components live

On kubeadm clusters, the kubelet on each control plane node runs four static Pods from files in `/etc/kubernetes/manifests`:

```text
etcd.yaml  kube-apiserver.yaml  kube-controller-manager.yaml  kube-scheduler.yaml
```

When the API server works, see them with `kubectl get pods -n kube-system` and read their logs with `kubectl logs -n kube-system <pod>`. When it doesn't, use the runtime directly on the node:

```bash
sudo crictl ps -a | grep -E 'kube-|etcd'
sudo crictl logs <container-id>
```

`-a` shows exited containers too, which is where a crashing component is.

## Classic breakages

- **A typo in a flag name or value**: the component exits at once, and its log names the flag.
- **A wrong certificate or key path**: the log says it can't open the file.
- **A wrong etcd endpoint** in the API server, such as port 2380 (etcd's peer port) instead of 2379 (its client port).
- **A bad volume mount**: a `hostPath` that doesn't exist, so the files the flags point to aren't inside the container.
- **Broken YAML**: the kubelet can't parse the manifest at all, so no container is created. Nothing shows in `crictl ps -a`; the kubelet's log has the parse error.

## Fixing a manifest

Edit the file in `/etc/kubernetes/manifests` and save it. The kubelet notices the change and recreates the component. There's no `kubectl apply` and no restart command. Watch it come back:

```bash
watch sudo crictl ps --name kube-apiserver
watch kubectl get pods -n kube-system      # once the API server answers
```

Keep backup copies **outside** the manifests folder (for example in `/root`). The kubelet reads every manifest file in that folder, so a backup there can start a second, conflicting copy.

## When the container doesn't even start

If `crictl ps -a` shows nothing for a component:

```bash
sudo journalctl -u kubelet --no-pager | grep -i kube-apiserver | tail
sudo ls /var/log/pods/ | grep kube-system_kube-apiserver
```

The kubelet's log shows manifest parse errors and failures to create the Pod. The files under `/var/log/pods` keep the output of earlier runs.

## Health endpoints

Once the API server answers, ask it how it's doing:

```bash
kubectl get --raw='/readyz?verbose'
```

Each check is listed with `ok` or `failed`, including the etcd check. Run it again after every fix: when each line reads `ok`, the API server and its link to etcd are healthy again. For etcd itself, use etcdctl with the certificates from `etcd.yaml`:

```bash
sudo etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  endpoint health
```

## Worked example: the API server won't start

```bash
kubectl get pods
# The connection to the server 192.168.64.10:6443 was refused - did you specify the right host or port?

sudo crictl ps -a --name kube-apiserver
sudo crictl logs <container-id> 2>&1 | tail -3
# Error: unknown flag: --etcd-server
```

Someone shortened `--etcd-servers` to `--etcd-server`. Fix the flag in `/etc/kubernetes/manifests/kube-apiserver.yaml`, save, and watch `crictl ps` until a new `kube-apiserver` container is `Running`. After a minute, `kubectl get nodes` answers again. The `2>&1` is there because the component writes its log to stderr.

## Try it

1. On a test control plane node, copy `kube-scheduler.yaml` to `/root/kube-scheduler.yaml.bak`.
2. Change one flag name in `/etc/kubernetes/manifests/kube-scheduler.yaml`, for example `--kubeconfig` to `--kubeconfg`.
3. Create a Pod and see it stay `Pending`. Find the cause with `kubectl logs -n kube-system` or `crictl logs`.
4. Clean up: copy the backup back into `/etc/kubernetes/manifests/kube-scheduler.yaml`, check the scheduler is `Running`, and delete the test Pod.

## Exam tips

- Match the symptom to the component first; it saves time.
- When kubectl is down, `crictl ps -a` and `crictl logs` are your view of the control plane.
- Edit the static Pod manifest, save, and wait: the kubelet does the restart.
- Compare a broken manifest with a working one, such as the same file on another control plane node or the kubeadm defaults in the docs.
- `kubectl get --raw='/readyz?verbose'` names the failing check.

## Key terms

- **Control plane**: the API server, scheduler, controller manager and etcd.
- **Static Pod manifest**: a file in `/etc/kubernetes/manifests` that the kubelet runs directly.
- **readyz**: the API server endpoint that reports whether it is ready to serve.
- **etcd client port**: 2379, where the API server and etcdctl connect.
