# Hardening the API server, kubelet and etcd: the flags that matter

A cluster can pass every application review and still be wide open, because one kubelet answers anonymous requests on port 10250. The control plane and node components each have a small number of settings that decide how exposed they are. Knowing those settings, and where they live, turns most hardening work into a few careful edits.

## Where the settings live on a kubeadm cluster

| Component | Runs as | Settings in |
|---|---|---|
| kube-apiserver, kube-controller-manager, kube-scheduler, etcd | Static pods on the control plane node | `/etc/kubernetes/manifests/*.yaml` (the `command` list) |
| kubelet | A systemd service on every node | `/var/lib/kubelet/config.yaml` (a `KubeletConfiguration`), plus flags in the systemd drop-in |

For the kubelet, a setting passed as a command-line flag overrides the same setting in the config file. Most kubeadm clusters keep almost everything in the file, which is where you should change it.

## The API server

- `--anonymous-auth=false`: requests without credentials are rejected instead of treated as `system:anonymous`. (kubeadm leaves it at the default of true so health checks work; where you turn it off, make sure probes still succeed, or use the structured authentication configuration to allow anonymous access only to health endpoints.)
- `--authorization-mode=Node,RBAC`: never `AlwaysAllow`.
- `--enable-admission-plugins=NodeRestriction` (plus any others the cluster needs): stops a kubelet from changing other nodes or labelling itself into special roles.
- `--profiling=false`: turns off the profiling endpoint that exposes internal detail.
- TLS: `--tls-cert-file`, `--tls-private-key-file`, `--client-ca-file`, and `--kubelet-client-certificate` / `--kubelet-client-key` so it authenticates to kubelets.
- Audit logging: `--audit-policy-file` and `--audit-log-path`.

## The kubelet

In `/var/lib/kubelet/config.yaml`:

```yaml
authentication:
  anonymous:
    enabled: false
  webhook:
    enabled: true
  x509:
    clientCAFile: /etc/kubernetes/pki/ca.crt
authorization:
  mode: Webhook
readOnlyPort: 0
protectKernelDefaults: true
rotateCertificates: true
```

- **Anonymous off, webhook authentication on**: every request needs a valid identity.
- **Authorization mode Webhook**: the kubelet asks the API server (SubjectAccessReview) whether the caller may do this.
- **readOnlyPort: 0**: closes the old unauthenticated read-only port 10255.
- **protectKernelDefaults**: the kubelet fails instead of changing kernel settings it disagrees with.
- **rotateCertificates**: the kubelet renews its client certificate before it expires.

Apply changes with `systemctl restart kubelet`.

## etcd

etcd holds every object, including Secrets. In `/etc/kubernetes/manifests/etcd.yaml`:

- `--client-cert-auth=true` with `--trusted-ca-file`: clients must present a certificate signed by the etcd CA.
- `--peer-client-cert-auth=true` with `--peer-trusted-ca-file`: the same between etcd members.
- `--cert-file` / `--key-file` and `--peer-cert-file` / `--peer-key-file`: TLS everywhere.
- Listen addresses limited to what is needed (`--listen-client-urls` on localhost and the node address).
- The data directory (`/var/lib/etcd`) owned by the etcd user (or root on kubeadm) with permissions of 700.

## Controller manager and scheduler

- `--bind-address=127.0.0.1`: their health and metrics ports (10257 and 10259) are only reachable from the node itself.
- `--profiling=false`.
- Controller manager: `--use-service-account-credentials=true` so each controller uses its own identity, and `--service-account-private-key-file` set.

## A worked example: verifying after a change

Editing a manifest is the easy part. Proving the component came back is the part that saves you:

```bash
cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/
vim /etc/kubernetes/manifests/kube-apiserver.yaml      # e.g. add --profiling=false
crictl ps -a | grep kube-apiserver                       # new container, Running
kubectl get --raw /readyz?verbose | tail -3              # readyz check passed
```

If the container keeps exiting, read why: `crictl logs <container-id>` for the component, and `journalctl -u kubelet | tail` when the kubelet cannot even parse the manifest (a YAML indentation error, for example). Restore the backup if you are stuck.

## Try it

1. On a test kubeadm cluster, open `/etc/kubernetes/manifests/kube-apiserver.yaml` and list which of the API server settings above are already set.
2. Open `/var/lib/kubelet/config.yaml` on a worker and check `anonymous`, `authorization.mode` and `readOnlyPort`.
3. From the worker, try `curl -sk https://localhost:10250/pods`: with anonymous access off, you get `401 Unauthorized`.
4. Nothing to clean up if you only read the files.

## Exam tips

- API server, controller manager, scheduler and etcd are fixed in their manifests; the kubelet in `config.yaml` plus a restart.
- A flag that takes a file (`--audit-policy-file`, `--encryption-provider-config`) also needs a volume and volumeMount in the manifest.
- `crictl ps -a` and `crictl logs` work even when the API server is down; `kubectl` doesn't.
- Know the ports: 6443 API server, 10250 kubelet, 10255 read-only kubelet, 2379-2380 etcd, 10257 controller manager, 10259 scheduler.

## Key terms

- **Static pod manifest**: the YAML file the kubelet runs a control plane component from.
- **KubeletConfiguration**: the kubelet's configuration file format.
- **NodeRestriction**: an admission plugin that limits what each kubelet may change.
- **Webhook authorization**: the kubelet asking the API server whether a request is allowed.
