# Lab: Customise CoreDNS and a Pod's DNS settings

**Goal**

Change how the cluster resolves names: add a static host record and a name rewrite to the CoreDNS Corefile, add a separate server block for a private zone, then override one Pod's DNS with `dnsPolicy: None` and `dnsConfig`, and see what `ndots` does to lookups.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 25 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready`, and you did the lab "Services, EndpointSlices and DNS on your cluster" (its clean-up removed the `web` Service and the `log` plug-in; this lab adds both again).
- Open a terminal on `cp1` with `multipass shell cp1`.
- Watch the lesson "DNS and service discovery with CoreDNS" first.

## Back up and read the Corefile

1. Save a copy (without its `resourceVersion`, so you can put it back later), then read the configuration:

   ```bash
   kubectl -n kube-system get configmap coredns -o yaml | grep -v '^  resourceVersion:' > coredns-backup.yaml
   kubectl -n kube-system get configmap coredns -o jsonpath='{.data.Corefile}'
   ```

   One server block `.:53` with plug-ins in order: `errors`, `health`, `ready`, `kubernetes cluster.local in-addr.arpa ip6.arpa` (answers for Services and Pods), `prometheus :9153`, `forward . /etc/resolv.conf` (everything else goes to the node's resolvers), `cache 30`, `loop`, `reload` and `loadbalance`.
2. Create a `web` Service to look up, and a test Pod:

   ```bash
   kubectl create deployment web --image=nginx:1.28 --replicas=2
   kubectl expose deployment web --port=80
   kubectl run dnstest --image=busybox:1.37 --restart=Never -- sleep 3600
   kubectl wait --for=condition=Ready pod/dnstest
   kubectl exec dnstest -- nslookup legacy-db.internal
   ```

   The lookup fails with `NXDOMAIN` (or `can't find`): no such name exists yet.

## Add records and a rewrite

3. Edit the ConfigMap:

   ```bash
   kubectl -n kube-system edit configmap coredns
   ```

   Inside the `.:53 { ... }` block, add a line `log` just above `errors` (it logs every query), then add these lines just above the `kubernetes cluster.local ...` line, keeping the same indentation as the other plug-ins:

   ```text
   hosts {
      10.10.0.42 legacy-db.internal
      fallthrough
   }
   rewrite name web.shop.example web.default.svc.cluster.local
   ```

   Then, after the closing `}` of the `.:53` block, add a second server block for a private zone:

   ```text
   corp.example:53 {
       errors
       hosts {
          10.20.0.10 intranet.corp.example
       }
   }
   ```

   Save and quit. `log` writes each query to CoreDNS's output; `hosts` answers from a static list (`fallthrough` passes other names on); `rewrite` changes the question before the `kubernetes` plug-in sees it; the new server block handles only names under `corp.example`.
4. The `reload` plug-in picks up the change by itself within a couple of minutes (the kubelet must first update the mounted file). To apply it at once, restart CoreDNS:

   ```bash
   kubectl -n kube-system rollout restart deployment coredns
   kubectl -n kube-system rollout status deployment coredns
   kubectl -n kube-system logs deploy/coredns | head -5
   ```

   The log starts with the server blocks it serves: `.:53` and `corp.example.:53`. If CoreDNS crash-loops instead, the Corefile has a syntax error: read `kubectl -n kube-system logs deploy/coredns`, fix it with `kubectl edit` again, or restore the backup with `kubectl replace -f coredns-backup.yaml`.
5. Test all three:

   ```bash
   kubectl exec dnstest -- nslookup legacy-db.internal
   kubectl exec dnstest -- nslookup web.shop.example
   kubectl exec dnstest -- nslookup intranet.corp.example
   kubectl exec dnstest -- nslookup web.default.svc.cluster.local
   ```

   `legacy-db.internal` answers `10.10.0.42`; `web.shop.example` answers with the `web` Service's ClusterIP; `intranet.corp.example` answers `10.20.0.10`; and `web.default.svc.cluster.local` still resolves to the same ClusterIP.

## A Pod with its own DNS settings

6. Look at the default settings a Pod gets (`dnsPolicy: ClusterFirst`):

   ```bash
   kubectl exec dnstest -- cat /etc/resolv.conf
   ```

   `nameserver` is the `kube-dns` Service IP, `search` lists `default.svc.cluster.local svc.cluster.local cluster.local` and the node's domain, and `options ndots:5`: any name with fewer than five dots is tried with each search domain first. That's why `web` works, and why a lookup of `example.com` makes several queries before the real one.
7. Run a Pod that ignores cluster DNS and sets its own:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: dns-custom
   spec:
     dnsPolicy: "None"
     dnsConfig:
       nameservers: ["1.1.1.1"]
       searches: ["corp.example"]
       options:
         - name: ndots
           value: "1"
     containers:
       - name: app
         image: busybox:1.37
         command: ["sleep", "3600"]
   EOF
   kubectl wait --for=condition=Ready pod/dns-custom
   kubectl exec dns-custom -- cat /etc/resolv.conf
   kubectl exec dns-custom -- nslookup web
   kubectl exec dns-custom -- nslookup kubernetes.io
   ```

   `resolv.conf` has exactly your settings. `web` no longer resolves (the public resolver doesn't know cluster names), while `kubernetes.io` does. `dnsPolicy: Default` would use the node's resolvers instead; `ClusterFirstWithHostNet` is for Pods with `hostNetwork: true`.
8. Watch the queries in CoreDNS's log (the `log` plug-in you added in step 3):

   ```bash
   kubectl exec dnstest -- nslookup example.com > /dev/null
   kubectl -n kube-system logs -l k8s-app=kube-dns --prefix --tail 8
   ```

   The query went to one of the two CoreDNS Pods, so look in its lines. You see `example.com.default.svc.cluster.local.`, `example.com.svc.cluster.local.` and other search-domain tries answered `NXDOMAIN` before `example.com.` itself: the cost of `ndots:5`.

**Check your work**

- `legacy-db.internal`, `web.shop.example` and `intranet.corp.example` resolve from `dnstest`.
- `dns-custom`'s `/etc/resolv.conf` has `1.1.1.1` and `ndots:1`, and it can't resolve `web`.

**Clean up**

Restore the original Corefile and remove the Pods:

```bash
kubectl replace -f coredns-backup.yaml
kubectl -n kube-system rollout restart deployment coredns
kubectl delete pod dnstest dns-custom
kubectl delete deployment web
kubectl delete service web
rm coredns-backup.yaml
```

Keep the cluster for the next lab; stop the VMs with `multipass stop --all` between sessions.

**Troubleshooting**

- **CoreDNS Pods are in `CrashLoopBackOff` after the edit.** A brace or plug-in name is wrong. `kubectl -n kube-system logs deploy/coredns --previous` names the line. Restore the backup and try again.
- **Step 8 shows no query lines.** The `log` line is missing from the `.:53` block, or the restart in step 4 didn't run. Check with `kubectl -n kube-system get configmap coredns -o jsonpath='{.data.Corefile}'`.
- **`legacy-db.internal` still fails after the restart.** The `hosts` block must be inside the `.:53 { }` block, not after it.
- **`kubectl replace` reports a conflict.** The backup still has a `resourceVersion` line. Delete it from `coredns-backup.yaml` and run the command again.
