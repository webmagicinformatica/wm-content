# Lab: Services, EndpointSlices and DNS on your cluster

**Goal**

Put a Deployment behind a ClusterIP Service and a NodePort Service, and watch its EndpointSlice follow the Pods as you scale. Compare what DNS returns for a normal Service and for a headless one, resolve a Pod by name, and switch on CoreDNS query logging so you can see your own lookups arrive.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 30 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready` (`kubectl get nodes` on `cp1`).
- Everything in this lab runs on `cp1`: `multipass shell cp1`.

## Run the app and give it a ClusterIP Service

1. Create a Deployment with three nginx Pods:

   ```bash
   kubectl create deployment web --image=nginx:1.27 --replicas=3
   kubectl get pods -l app=web -o wide
   ```

   After a few seconds three `web-...` Pods are `Running`, spread over `w1` and `w2`, each with its own Pod IP from `10.244.0.0/16`.

2. Expose it on port 80:

   ```bash
   kubectl expose deployment web --port=80
   kubectl get service web
   ```

   TYPE is `ClusterIP`, with one virtual IP from the Service range (`10.96.0.0/12` by default) and PORT(S) `80/TCP`. That IP only works inside the cluster.

## Add a NodePort Service

1. A NodePort Service opens the same port on every node. Create it from YAML so you can choose the port:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Service
   metadata:
     name: web-np
   spec:
     type: NodePort
     selector:
       app: web
     ports:
     - port: 80
       targetPort: 80
       nodePort: 30080
   EOF
   kubectl get service web-np
   ```

   PORT(S) shows `80:30080/TCP`.

2. Call it from `cp1` through `w1`'s address:

   ```bash
   W1_IP=$(getent hosts w1 | awk '{print $1}')
   curl -s http://$W1_IP:30080 | grep '<title>'
   ```

   You see `<title>Welcome to nginx!</title>`. The same works through `w2` and `cp1`, because kube-proxy opens the port on every node.

## Watch the EndpointSlice

1. List the slice that belongs to the `web` Service:

   ```bash
   kubectl get endpointslices -l kubernetes.io/service-name=web
   ```

   One slice, named `web-` plus a random suffix, with ADDRESSTYPE `IPv4`, PORTS `80` and the three Pod IPs under ENDPOINTS.

2. Scale up and look again:

   ```bash
   kubectl scale deployment web --replicas=5
   kubectl get endpointslices -l kubernetes.io/service-name=web
   ```

   Once the new Pods are ready, ENDPOINTS shows three IPs and `+ 2 more...`. The EndpointSlice controller added them; you changed nothing on the Service.

3. Scale back to three and check the slice drops the extra two:

   ```bash
   kubectl scale deployment web --replicas=3
   kubectl get endpointslices -l kubernetes.io/service-name=web -o wide
   ```

   Three IPs again. (The old Endpoints API still exists but is deprecated; use EndpointSlices.)

## Check kube-proxy's mode

```bash
kubectl -n kube-system get configmap kube-proxy -o jsonpath='{.data.config\.conf}' | grep 'mode:'
```

kubeadm leaves it as `mode: ""`. Empty means the default for Linux, `iptables`. The other current choice is `nftables`; `ipvs` is deprecated. To see what kube-proxy actually uses, read its log:

```bash
kubectl -n kube-system logs -l k8s-app=kube-proxy --tail=-1 | grep -iE 'using .*prox'
```

You see a line such as `Using iptables proxy` (older versions write `Using iptables Proxier`).

## Compare a ClusterIP and a headless Service in DNS

1. Create a headless Service for the same Pods. `clusterIP: None` is what makes it headless:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Service
   metadata:
     name: web-headless
   spec:
     clusterIP: None
     selector:
       app: web
     ports:
     - port: 80
   EOF
   kubectl get service web-headless
   ```

   CLUSTER-IP shows `None`.

2. Start a test Pod with DNS tools:

   ```bash
   kubectl run dns-test --image=busybox:1.36 --restart=Never -- sleep 3600
   kubectl wait --for=condition=Ready pod/dns-test --timeout=120s
   ```

   It prints `pod/dns-test condition met`.

3. Look up both Services by their full names:

   ```bash
   kubectl exec dns-test -- nslookup web.default.svc.cluster.local
   kubectl exec dns-test -- nslookup web-headless.default.svc.cluster.local
   ```

   The first answer comes from `10.96.0.10` (CoreDNS) and holds one address: the ClusterIP of `web`. The second holds three addresses: the Pod IPs themselves, with no virtual IP in between. A `No answer` line for the IPv6 (AAAA) query is normal on this IPv4-only cluster. BusyBox's `nslookup` can be unreliable with short names, so this lab uses full names.

## Resolve a Pod by name and read resolv.conf

1. Every Pod gets a name made from its IP with dashes:

   ```bash
   POD_IP=$(kubectl get pod -l app=web -o jsonpath='{.items[0].status.podIP}')
   echo $POD_IP
   kubectl exec dns-test -- nslookup ${POD_IP//./-}.default.pod.cluster.local
   ```

   For a Pod IP like `10.244.1.7`, the name `10-244-1-7.default.pod.cluster.local` resolves back to `10.244.1.7`.

2. Read the Pod's DNS settings:

   ```bash
   kubectl exec dns-test -- cat /etc/resolv.conf
   ```

   You see `nameserver 10.96.0.10`, a `search` line starting `default.svc.cluster.local svc.cluster.local cluster.local`, and `options ndots:5`. The kubelet wrote this file; the search list is why `web` alone would work from an app in `default`. Extra search domains copied from the VM may follow.

## Log queries in CoreDNS

1. Open the CoreDNS configuration:

   ```bash
   kubectl -n kube-system edit configmap coredns
   ```

   Add a line with the word `log` right above `errors`, inside the `.:53 {` block, so the start of the Corefile reads:

   ```
   .:53 {
       log
       errors
       health {
   ```

   Keep the indentation as spaces, save and quit. kubectl prints `configmap/coredns edited`.

2. Restart CoreDNS so it reads the change now:

   ```bash
   kubectl -n kube-system rollout restart deployment coredns
   kubectl -n kube-system rollout status deployment coredns
   ```

   It ends with `deployment "coredns" successfully rolled out`.

3. Make a query and find it in the logs:

   ```bash
   kubectl exec dns-test -- nslookup web.default.svc.cluster.local
   kubectl logs -n kube-system -l k8s-app=kube-dns --tail=50 | grep web.default
   ```

   You see `[INFO]` lines from `dns-test`'s IP, such as `"A IN web.default.svc.cluster.local. udp ..." NOERROR`. Either CoreDNS Pod may have answered; the selector reads both.

**Check your work**

- `curl http://$W1_IP:30080` returns the nginx welcome page.
- `nslookup` of `web-headless.default.svc.cluster.local` returns three Pod IPs, and of `web.default.svc.cluster.local` one IP.
- `kubectl logs -n kube-system -l k8s-app=kube-dns` shows your query.

**Clean up**

1. Delete the test Pod, the Deployment and the Services:

   ```bash
   kubectl delete pod dns-test
   kubectl delete deployment web
   kubectl delete service web web-np web-headless
   ```

2. Run `kubectl -n kube-system edit configmap coredns` again, delete the `log` line, save, and restart CoreDNS:

   ```bash
   kubectl -n kube-system rollout restart deployment coredns
   kubectl -n kube-system rollout status deployment coredns
   ```

   It ends with `successfully rolled out`, and CoreDNS stops logging every query. Keep the cluster for the next lab.
