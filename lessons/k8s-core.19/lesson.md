# DNS and service discovery with CoreDNS

Your web Pod calls `http://api` and it works. Move the same code to another namespace and the call fails with "bad address", although the `api` Service is running. Nothing is wrong with the Service. The name was resolved by the cluster's DNS, and a short name only finds Services in the caller's own namespace. Knowing how cluster DNS builds and searches names turns this from a mystery into a one-minute fix.

Think of **CoreDNS** as the cluster's phone book: within your own office, the first name is enough; to reach another office, you add the office name.

## CoreDNS

**CoreDNS** is the cluster DNS server. It runs as a Deployment in the `kube-system` namespace, behind a Service that is still called `kube-dns` for compatibility. (kube-dns the software, the older DNS server, is deprecated; CoreDNS is the default.) CoreDNS watches Services and EndpointSlices through the API and answers queries for them. Names outside the cluster are forwarded to an upstream resolver.

## The names

Every Service gets a DNS name:

```
<service>.<namespace>.svc.cluster.local
```

For a Service `api` in namespace `shop`, that is `api.shop.svc.cluster.local` (`cluster.local` is the default cluster domain). The answer depends on the Service:

| Service | Record | Answer |
|---|---|---|
| Normal (ClusterIP) | A / AAAA | The Service's virtual IP |
| Headless | A / AAAA | One record per ready Pod IP |
| StatefulSet Pod behind a headless Service | A / AAAA | `db-0.db.shop.svc.cluster.local` returns that Pod's IP |
| Named port | SRV | `_http._tcp.api.shop.svc.cluster.local` returns the port number and the target name |

## Short names and the search list

Why does plain `api` work? Look inside a Pod at `/etc/resolv.conf`:

```
search shop.svc.cluster.local svc.cluster.local cluster.local
nameserver 10.96.0.10
options ndots:5
```

- **nameserver** is the virtual IP of the `kube-dns` Service. The address depends on your cluster.
- **search** lists domains to try appended to a short name. From a Pod in `shop`, `api` is tried as `api.shop.svc.cluster.local` first, so Services in the same namespace answer to their short name. From another namespace, use `api.shop`, which the second search domain completes.
- **ndots:5** means a name with fewer than five dots is tried with the search domains first. That makes short names work, but a lookup of an outside name such as `www.example.com` first tries several cluster names that fail. If that matters for a busy app, write outside names with a trailing dot (`www.example.com.`) or lower `ndots` for that Pod.

## dnsPolicy and dnsConfig

A Pod's `dnsPolicy` decides where its resolv.conf comes from:

- **ClusterFirst** (default): use cluster DNS, as above.
- **Default**: use the node's own DNS settings, with no cluster names.
- **ClusterFirstWithHostNet**: cluster DNS for Pods that use the host network.
- **None**: nothing is set; you supply everything in `dnsConfig`.

`dnsConfig` adds name servers, search domains or options to whatever the policy gives:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: dns-client
spec:
  dnsPolicy: ClusterFirst
  dnsConfig:
    options:
    - name: ndots
      value: "2"
  containers:
  - name: client
    image: busybox:1.37
    command: ["sleep", "3600"]
```

## Debugging name resolution

When a name doesn't resolve, work through these in order:

1. **Ask from inside the cluster** with a throwaway Pod:
   `kubectl run dns-test --rm -it --restart=Never --image=busybox:1.37 -- nslookup api.shop.svc.cluster.local`
   If the full name works and the short name doesn't, you're in a different namespace.
2. **Check the Service exists where you think**: `kubectl get service api -n shop`. A Service in the wrong namespace is the most common cause.
3. **Check CoreDNS is healthy**: `kubectl get pods -n kube-system -l k8s-app=kube-dns` and `kubectl logs -n kube-system -l k8s-app=kube-dns`.
4. **Check the Pod's resolv.conf**: `kubectl exec <pod> -- cat /etc/resolv.conf`.

A name that resolves but doesn't connect is not a DNS problem: look at the Service's endpoints instead.

## What about environment variables?

When a Pod starts, the kubelet also sets environment variables for each Service in its namespace, such as `API_SERVICE_HOST` and `API_SERVICE_PORT`. They only include Services that existed **before** the Pod started, and they never update. Use DNS to discover Services; treat these variables as a leftover from early Kubernetes.

## Try it

You need a cluster and kubectl.

1. Create a namespace and a Service: `kubectl create namespace shop`, `kubectl create deployment api --image=nginx:1.29 -n shop` and `kubectl expose deployment api --port=80 -n shop`.
2. Resolve it from the `default` namespace: `kubectl run dns-test --rm -it --restart=Never --image=busybox:1.37 -- nslookup api.shop.svc.cluster.local`. You get the Service's ClusterIP.
3. Try the short name `api` the same way. It fails, because `default` is a different namespace.
4. Read a Pod's search list: `kubectl run dns-conf --rm -it --restart=Never --image=busybox:1.37 -- cat /etc/resolv.conf`.
5. Clean up: `kubectl delete namespace shop`.

## Common mistakes

- Using a short name across namespaces.
- Looking for a `coredns` Service: the Service is called `kube-dns`.
- Treating a connection failure as a DNS failure, or the reverse.
- Relying on Service environment variables, which go stale.

## Key terms

- **CoreDNS**: the cluster DNS server, running in `kube-system`.
- **Service DNS name**: `<service>.<namespace>.svc.cluster.local`.
- **Search domains**: suffixes tried after a short name.
- **ndots**: how many dots a name needs before it is tried as a full name first.
- **SRV record**: a DNS record that returns a port and a target name.
