# Review: services and networking, storage and troubleshooting

This lesson reviews the other three domains: Services and Networking (20%), Storage (10%) and Troubleshooting (30%). Together they're 60% of the exam. Like the previous review, it's a checklist: for each kind of task, the fastest way to do it and, just as important, the fastest way to prove it's done. On a performance-based exam, a task you haven't checked is a task you might have lost.

## Services and networking

### Services and EndpointSlices

```bash
kubectl expose deployment web --port 80 --target-port 8080
kubectl expose deployment web --port 80 --type NodePort --name web-np
kubectl get endpointslices -l kubernetes.io/service-name=web
```

A Service with no endpoints almost always means its selector doesn't match the Pods' labels, or the Pods aren't Ready. Compare `kubectl get svc web -o wide` with `kubectl get pods --show-labels`.

### DNS names

A Service is reachable at `<service>.<namespace>.svc.cluster.local`, and just `<service>` from the same namespace. Test from a throwaway Pod:

```bash
kubectl run tmp --rm -it --image busybox:1.36 --restart Never -- nslookup web.default.svc.cluster.local
```

### Network Policies

The moment a Pod is selected by any policy for ingress (or egress), everything not explicitly allowed in that direction is blocked. Two classic traps: a default-deny egress policy also blocks DNS, so allow UDP and TCP port 53 to CoreDNS; and selectors in `from` combine differently depending on whether `namespaceSelector` and `podSelector` sit in the same list item (AND) or separate items (OR). Copy the examples from the **Network Policies** doc page and change the labels.

### Gateway API and Ingress

A **Gateway** listens on a port and hostname; an **HTTPRoute** attaches to it with `parentRefs` and routes paths or hosts to Services. Ingress does the same in one object, through an Ingress controller and its `ingressClassName`. The gateway-api.sigs.k8s.io site is allowed in the exam, and its guides have ready-to-edit HTTPRoute examples for path matching, header matching and traffic splitting with weights.

Test either one with curl and a Host header, so you don't need real DNS:

```bash
curl -s -H 'Host: shop.example.com' http://<gateway-or-node-ip>:<port>/api
```

Check the status too: `kubectl get gateway` should show the Gateway Programmed, and `kubectl describe httproute` should show the route Accepted by its parent.

## Storage

- **StorageClass**: names a provisioner and parameters; one may be marked default. `kubectl get sc` shows which.
- **PV**: a piece of storage, created by an admin or provisioned dynamically.
- **PVC**: a request for storage with a size, access mode and optionally a StorageClass.
- **Access modes**: ReadWriteOnce (one node), ReadOnlyMany, ReadWriteMany, ReadWriteOncePod (one Pod).

What proves it works? `kubectl get pvc` shows **Bound**, and the Pod that mounts it is Running. A PVC stuck in **Pending** means no PV matches (size, access mode, StorageClass) or no provisioner can create one; `kubectl describe pvc` says which. With `volumeBindingMode: WaitForFirstConsumer`, Pending is normal until a Pod uses the claim. Reclaim policies matter too: `Delete` removes the volume with the claim, `Retain` keeps it for an admin to clean up.

## Troubleshooting

### The order

Work from the outside in, and don't skip steps:

1. `kubectl get nodes`: are all nodes Ready?
2. `kubectl get pods -n kube-system`: is the control plane healthy? Is CoreDNS running? Is the CNI running on every node?
3. `kubectl get events -A --sort-by .lastTimestamp`: what changed recently?
4. `kubectl describe` the failing object: its Events section usually names the problem.
5. `kubectl logs` (and `--previous` for a crashed container).
6. On the node, the services underneath.

### Three places to look on a node

When kubectl isn't enough, or doesn't answer at all, `ssh` to the node and `sudo -i`:

| Where | Commands |
|---|---|
| system services | `systemctl status kubelet containerd`, `journalctl -u kubelet -n 50` |
| containers | `crictl ps -a`, `crictl logs <id>`, `crictl pods` |
| files | `/etc/kubernetes/manifests/*.yaml`, `/var/lib/kubelet/config.yaml`, `/etc/kubernetes/*.conf` |

A NotReady node is usually a stopped kubelet, a stopped container runtime, a bad kubelet setting, or a broken CNI. A control plane component that's missing from `kube-system` is usually a typo in its static Pod manifest: find it with `crictl ps -a` and read its logs.

## Verify every task before moving on

| Task type | Proof |
|---|---|
| Service | endpoints exist; curl from a test Pod |
| DNS | `nslookup` from a test Pod |
| Network Policy | allowed traffic works **and** blocked traffic fails |
| Gateway / Ingress | curl with the Host header; status Accepted |
| PVC | Bound, and the Pod Running |
| Node fix | Ready, and survives `systemctl restart kubelet` |
| Control plane fix | `kubectl get pods -n kube-system` all Running |

If a fix lives in a file, make sure it persists: a change made only to a running process is gone after a restart, and the grader may check after one.

## Self-test

Can you, in under five minutes each: expose a Deployment and resolve it by DNS; write a default-deny policy that still allows DNS; route `/api` to one Service with an HTTPRoute; bind a PVC to a PV you created; bring a NotReady node back; and fix a broken API server manifest?
