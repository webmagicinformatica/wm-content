# Troubleshooting cluster networking: kube-proxy, the CNI plugin, CoreDNS and NetworkPolicies

"The frontend can't reach the API." That one sentence could mean a broken Pod network, a Service with no endpoints, a DNS failure or a NetworkPolicy doing its job too well. Guessing wastes time. A short set of tests, run in order, tells you which layer is broken, because each layer depends on the one below it. This page gives you those tests and what each failure points to.

## The layers, bottom to top

1. **Pod to Pod by IP**: the CNI plugin's job.
2. **Pod to Service IP**: kube-proxy (or a replacement) and the Service's EndpointSlices.
3. **Pod to Service name**: CoreDNS.
4. **Policy**: NetworkPolicies can block any of the above, even when everything else is correct.

Test from the bottom up. If Pod IPs fail, there's no point debugging DNS yet.

## A test Pod and the test grid

Start a throwaway Pod in the same namespace as the client app, with a few network tools:

```bash
kubectl run nettest -n shop --rm -it --image=busybox:1.28 --restart=Never -- sh
```

(`nicolaka/netshoot` is a larger image with many more tools, if your cluster can pull it.) Inside the Pod, with a backend Pod at `10.244.2.20` and a Service `api` at `10.96.120.15`:

```bash
wget -qO- -T 2 http://10.244.2.20:8080      # Pod IP and container port
wget -qO- -T 2 http://10.96.120.15:80       # Service IP and Service port
nslookup api.shop.svc.cluster.local         # Service name
```

Use the container's port for the Pod IP test and the Service's port for the Service IP test; mixing them up gives false failures. Run the same tests from a Pod in another namespace too. Write each result down in a small grid:

| Test | Same namespace | Other namespace |
|---|---|---|
| Pod IP | ok / fail | ok / fail |
| Service IP | ok / fail | ok / fail |
| Service name | ok / fail | ok / fail |

The first failing row is the broken layer. A failure only from one namespace usually means a NetworkPolicy.

## Pod IP fails: the CNI plugin

- Are the plugin's Pods running on every node? `kubectl get pods -A -o wide` and look for the plugin's DaemonSet (for Calico, `calico-node`).
- Is its configuration present on the node? `ls /etc/cni/net.d`.
- Does the Pod range overlap the node network? Compare the plugin's Pod range with the nodes' IPs from `kubectl get nodes -o wide`.
- Does it fail only across nodes? Then check routes and tunnels between nodes, and firewalls on the node network.

## Service IP fails, Pod IP works: kube-proxy and endpoints

- Does the Service have endpoints? `kubectl get endpointslices -n shop -l kubernetes.io/service-name=api`. Empty means the selector doesn't match or the Pods aren't Ready.
- Are the ports right? The Service's `port` is what clients call; `targetPort` must be the port the container really listens on. A wrong `targetPort` leaves endpoints in place but connections fail.
- Is kube-proxy running? `kubectl get pods -n kube-system -l k8s-app=kube-proxy`, then `kubectl logs -n kube-system <kube-proxy-pod>`. Its settings, including the mode, are in the `kube-proxy` ConfigMap.

## Service name fails, IP works: CoreDNS

- Are the CoreDNS Pods running? `kubectl get pods -n kube-system -l k8s-app=kube-dns`.
- Does the `kube-dns` Service have endpoints?
- Was the Corefile in the `coredns` ConfigMap changed recently? Check the CoreDNS logs for errors.

## Everything looks right but traffic is blocked: NetworkPolicies

```bash
kubectl get networkpolicy -A
kubectl describe networkpolicy -n shop
```

Policies add up: once any policy selects a Pod for egress, only what some policy allows can leave it. A common trap is a default-deny egress policy that also blocks DNS. Allow UDP and TCP port 53 to CoreDNS:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
  namespace: shop
spec:
  podSelector: {}
  policyTypes: ["Egress"]
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          kubernetes.io/metadata.name: kube-system
      podSelector:
        matchLabels:
          k8s-app: kube-dns
    ports:
    - protocol: UDP
      port: 53
    - protocol: TCP
      port: 53
```

NetworkPolicies only work if the CNI plugin enforces them; most common plugins do.

## Worked example

From a test Pod in `shop`: the Pod IP works, the Service IP works, the Service name times out. The same name lookup works from a Pod in `default`. CoreDNS is fine, then, because it answers other namespaces. `kubectl get networkpolicy -n shop` shows an egress policy that allows traffic to the `api` Pods on port 8080 but has no rule for DNS. Adding the `allow-dns` policy above fixes it, and the test grid turns all ok.

## Try it

1. Create a namespace `shop` with a Deployment and Service (`kubectl create deployment api --image=nginx -n shop` and `kubectl expose deployment api --port=80 -n shop`).
2. Run the three tests from a test Pod in `shop`.
3. Apply a default-deny egress policy (`podSelector: {}`, `policyTypes: ["Egress"]`, no rules) and run the tests again.
4. Apply `allow-dns` and test once more: the name now resolves, but the Pod IP and Service IP tests still time out, because the default deny still blocks them.
5. Clean up: `kubectl delete namespace shop`.

## Exam tips

- Test in order: Pod IP, Service IP, Service name. The first failure names the layer.
- Compare `port` and `targetPort` with the container's real port.
- An egress policy without a DNS rule breaks every name lookup.
- `kubectl get endpointslices` answers "does this Service have backends" in one command.

## Key terms

- **Test grid**: a small table of tests and results that shows which layer fails.
- **targetPort**: the container port a Service sends traffic to.
- **Default deny**: a NetworkPolicy that selects Pods and allows nothing.
- **netshoot**: a container image full of network tools for testing.
