# CoreDNS in depth: DNS names, the Corefile, Pod DNS policies and fixing DNS

An app logs "could not resolve host" every time it calls another Service, but calling the Service's IP works. That is a DNS problem, and in a Kubernetes cluster DNS means CoreDNS. This page covers the names CoreDNS answers, how a Pod finds it, where its configuration lives and how to fix it when it breaks.

## The names a cluster answers

| Name | Answer |
|---|---|
| `web.shop.svc.cluster.local` | The ClusterIP of Service `web` in namespace `shop` |
| `web.shop.svc.cluster.local` for a headless Service (`clusterIP: None`) | One A record per ready Pod |
| `db-0.db.shop.svc.cluster.local` | One Pod of a StatefulSet behind headless Service `db` |
| `10-244-1-10.shop.pod.cluster.local` | A Pod by its IP, written with dashes |

`cluster.local` is the default cluster domain. Inside the same namespace, the short name `web` is enough; from another namespace, use `web.shop`.

## How a Pod finds CoreDNS

The kubelet writes each Pod's `/etc/resolv.conf` when the Pod starts. In a Pod in namespace `shop` it looks like this:

```text
search shop.svc.cluster.local svc.cluster.local cluster.local
nameserver 10.96.0.10
options ndots:5
```

- **nameserver** is the ClusterIP of the `kube-dns` Service.
- **search** lists the suffixes tried for short names, starting with the Pod's own namespace.
- **ndots:5** means a name with fewer than five dots is first tried with each search suffix. So `web.shop` becomes `web.shop.svc.cluster.local` on the second try.

## Why ndots matters

Because of `ndots:5`, a lookup of an outside name such as `api.example.com` (two dots) is first tried as `api.example.com.shop.svc.cluster.local`, then with the other suffixes, and only then as written. Each try is a query to CoreDNS. That is harmless but adds traffic. Apps that call many outside names can lower `ndots` in `dnsConfig`, or write names with a trailing dot (`api.example.com.`), which is always tried as written.

## CoreDNS and the Corefile

CoreDNS runs as a Deployment named `coredns` in `kube-system`, behind a Service still named `kube-dns` for compatibility. Its configuration, the Corefile, lives in the `coredns` ConfigMap:

```bash
kubectl -n kube-system get configmap coredns -o yaml
```

An excerpt of a kubeadm cluster's Corefile:

```text
.:53 {
    errors
    health
    ready
    kubernetes cluster.local in-addr.arpa ip6.arpa {
       pods insecure
       fallthrough in-addr.arpa ip6.arpa
       ttl 30
    }
    forward . /etc/resolv.conf
    cache 30
    loop
    reload
}
```

Three plugins matter most:

- **kubernetes** answers names in the cluster domain from Services and Pods.
- **forward** sends every other name upstream, here to the servers in the node's own `/etc/resolv.conf`.
- **cache** keeps answers for up to 30 seconds.

The **reload** plugin picks up a changed ConfigMap on its own after a short delay. To apply it at once, run `kubectl -n kube-system rollout restart deployment coredns`.

## Pod DNS policies

`dnsPolicy` on a Pod decides which resolver it uses:

- **ClusterFirst** (the default): use CoreDNS.
- **Default**: inherit the node's resolver settings, so cluster names don't resolve.
- **None**: ignore both and use only the Pod's `dnsConfig`.
- **ClusterFirstWithHostNet**: for Pods with `hostNetwork: true` that still need cluster names.

`dnsConfig` adds nameservers, search domains or options, such as a lower `ndots` value:

```yaml
spec:
  dnsConfig:
    options:
    - name: ndots
      value: "2"
```

## Worked example: fixing DNS

Test from a throwaway Pod:

```bash
kubectl run dnstest --image=busybox:1.36 --rm -it --restart=Never -- nslookup kubernetes.default.svc.cluster.local
```

A working cluster answers with the `kubernetes` Service's ClusterIP. If it times out, work through the usual causes:

1. **CoreDNS Pods not running**: `kubectl -n kube-system get pods -l k8s-app=kube-dns`, then their logs.
2. **A broken Corefile edit**: a typo makes CoreDNS fail to start or crash; the logs name the line.
3. **No endpoints**: `kubectl -n kube-system get endpointslices -l kubernetes.io/service-name=kube-dns`.
4. **A NetworkPolicy blocking port 53**: a default-deny egress policy also blocks DNS unless you allow UDP and TCP 53 to CoreDNS.
5. **Upstream unreachable**: cluster names work but external names like `example.com` fail; check the `forward` target and the node's own resolver settings.

The pattern tells you the layer: if even `kubernetes.default` fails, look at CoreDNS, its Service or a policy; if only outside names fail, look upstream.

## Try it

1. Create a Service: `kubectl create deployment web --image=nginx` and `kubectl expose deployment web --port=80`.
2. Run the test Pod with `nslookup web.default.svc.cluster.local` and compare the answer with `kubectl get svc web`.
3. Run `cat /etc/resolv.conf` in a test Pod and find the search list and `ndots`.
4. Clean up: `kubectl delete service web` and `kubectl delete deployment web`.

## Exam tips

- The full form is `<service>.<namespace>.svc.cluster.local`; write it in full when a task asks for an exact name.
- With busybox's `nslookup`, look up full names such as `kubernetes.default.svc.cluster.local`; its handling of short names and search domains is unreliable.
- If names fail but IPs work, check CoreDNS Pods, the Corefile and NetworkPolicies on port 53, in that order.
- The ConfigMap is `coredns`; the Service is `kube-dns`. Both are in `kube-system`.

## Key terms

- **CoreDNS**: the cluster DNS server, configured by a Corefile.
- **Corefile**: CoreDNS's configuration, a list of plugins per zone.
- **Search list**: suffixes added to short names before lookup.
- **ndots**: how many dots a name needs before it's tried as is first.
- **kube-dns Service**: the Service in `kube-system` that fronts the CoreDNS Pods; its ClusterIP is every Pod's nameserver.
- **dnsPolicy**: the Pod field that picks CoreDNS, the node's resolver or only `dnsConfig`.
- **Headless Service**: a Service with no ClusterIP whose DNS name returns Pod IPs.
