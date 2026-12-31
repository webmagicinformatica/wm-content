# Lab: Repair a broken cluster

**Goal**

Break your cluster in five realistic ways, one at a time, and fix each one: a stopped kubelet, a bad scheduler flag, a wrong etcd address for the API server, CoreDNS scaled to zero and a Service pointing at the wrong port. For each, note the symptom from kubectl, find the cause on the right node, fix it and prove the fix. Also read a node's files with `kubectl debug` instead of ssh.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 45 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready`, and you have an etcd snapshot from the etcd lab in `/opt/backup` in case something goes badly wrong.
- Open terminals on `cp1` and `w2`.
- Before editing any static Pod manifest, copy it **outside** `/etc/kubernetes/manifests`. The kubelet runs every file in that folder, backups included.
- Do one break at a time, and fix it before moving to the next.

## Prepare a test application

On `cp1`:

```bash
kubectl create deployment web --image=nginx:1.27 --replicas=2
kubectl expose deployment web --port=80 --target-port=80
kubectl run client --image=busybox:1.36 -- sleep 36000
kubectl exec client -- wget -qO- -T3 http://web | head -4
```

You see the start of the nginx welcome page. You'll use `client` to test DNS and the Service.

## Break 1: a node goes NotReady

1. **Break it.** On `w2`:

   ```bash
   sudo systemctl stop kubelet
   ```

2. **Symptom.** On `cp1`, after about a minute:

   ```bash
   kubectl get nodes
   kubectl describe node w2 | grep -A6 Conditions
   ```

   `w2` is `NotReady`, and the conditions say `Kubelet stopped posting node status`.

3. **Cause.** On `w2`:

   ```bash
   systemctl status kubelet
   sudo journalctl -u kubelet -n 20 --no-pager
   ```

   The service is `inactive (dead)`, and the journal ends with the kubelet stopping.

4. **Fix and prove.** On `w2`:

   ```bash
   sudo systemctl enable --now kubelet
   ```

   On `cp1`, `kubectl get nodes` shows `w2` `Ready` again within a minute. `enable` makes sure it also starts after a reboot.

## Break 2: the scheduler won't start

1. **Break it.** On `cp1`:

   ```bash
   sudo cp /etc/kubernetes/manifests/kube-scheduler.yaml /root/kube-scheduler.yaml.bak
   sudo sed -i 's/    - --leader-elect=true/    - --leader-elect=true\n    - --this-flag-does-not-exist=true/' \
     /etc/kubernetes/manifests/kube-scheduler.yaml
   ```

2. **Symptom.** After 30 seconds:

   ```bash
   kubectl create deployment after-break --image=nginx:1.27
   kubectl get pods -l app=after-break
   kubectl -n kube-system get pods | grep scheduler
   ```

   The new Pod stays `Pending` with no node, and its `describe` shows no scheduling events at all. The scheduler Pod shows `CrashLoopBackOff` or `Error`.

3. **Cause.** Read the container's own output:

   ```bash
   sudo crictl ps -a --name kube-scheduler
   sudo crictl logs <container-id> 2>&1 | tail -3
   ```

   Use the newest container's ID. It says `unknown flag: --this-flag-does-not-exist`.

4. **Fix and prove.**

   ```bash
   sudo cp /root/kube-scheduler.yaml.bak /etc/kubernetes/manifests/kube-scheduler.yaml
   ```

   Within a minute the scheduler Pod is `Running`, and the `after-break` Pod is scheduled and `Running`.

## Break 3: the API server can't reach etcd

1. **Break it.** Point the API server at the wrong etcd port (2380 is etcd's peer port, not its client port):

   ```bash
   sudo cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml.bak
   sudo sed -i 's#--etcd-servers=https://127.0.0.1:2379#--etcd-servers=https://127.0.0.1:2380#' \
     /etc/kubernetes/manifests/kube-apiserver.yaml
   ```

2. **Symptom.** After a minute, kubectl itself fails:

   ```bash
   kubectl get nodes
   ```

   You get `The connection to the server ...:6443 was refused` or a timeout. kubectl can't help you now.

3. **Cause.** Go to the runtime:

   ```bash
   sudo crictl ps -a --name kube-apiserver
   sudo crictl logs <newest-container-id> 2>&1 | grep -i etcd | tail -3
   sudo grep etcd-servers /etc/kubernetes/manifests/kube-apiserver.yaml
   ```

   The logs show that it can't connect to etcd (failed connections to `127.0.0.1:2380`, or `etcd grpc connection not ready`), and the manifest shows the wrong port. Compare with etcd's own `--listen-client-urls` in `etcd.yaml`.

4. **Fix and prove.**

   ```bash
   sudo cp /root/kube-apiserver.yaml.bak /etc/kubernetes/manifests/kube-apiserver.yaml
   ```

   After one to two minutes `kubectl get nodes` answers again with three `Ready` nodes.

## Break 4: DNS stops resolving

1. **Break it.**

   ```bash
   kubectl -n kube-system scale deployment coredns --replicas=0
   ```

2. **Symptom.**

   ```bash
   kubectl exec client -- nslookup kubernetes.default.svc.cluster.local
   ```

   It fails, for example with `connection timed out; no servers could be reached`.

3. **Cause.** Check the DNS Service and the Pods behind it:

   ```bash
   kubectl -n kube-system get svc kube-dns
   kubectl -n kube-system get endpointslices -l kubernetes.io/service-name=kube-dns
   kubectl -n kube-system get deploy coredns
   ```

   The Service exists, but its EndpointSlice has no endpoints, and the Deployment shows `0/0`.

4. **Fix and prove.**

   ```bash
   kubectl -n kube-system scale deployment coredns --replicas=2
   kubectl -n kube-system rollout status deployment coredns
   sleep 10
   kubectl exec client -- nslookup kubernetes.default.svc.cluster.local
   ```

   The lookup returns the address of the `kubernetes` Service, usually `10.96.0.1`.

## Break 5: a Service that doesn't answer

1. **Break it.**

   ```bash
   kubectl patch service web -p '{"spec":{"ports":[{"port":80,"targetPort":8080}]}}'
   ```

2. **Symptom.**

   ```bash
   kubectl exec client -- wget -qO- -T3 http://web
   ```

   It fails with `Connection refused` or a timeout, although the `web` Pods are `Running`.

3. **Cause.** Compare the Service with its endpoints and the Pods:

   ```bash
   kubectl describe service web | grep -E 'TargetPort|Endpoints'
   kubectl exec deploy/web -- grep listen /etc/nginx/conf.d/default.conf
   ```

   The Service sends traffic to port `8080`, but nginx listens on `80`. The endpoints exist (the selector matches), so the problem is the port, not the labels.

4. **Fix and prove.**

   ```bash
   kubectl patch service web -p '{"spec":{"ports":[{"port":80,"targetPort":80}]}}'
   kubectl exec client -- wget -qO- -T3 http://web | head -4
   ```

   The nginx page is back.

## Read a node's files without ssh

`kubectl debug node/...` starts a Pod on that node with the node's root filesystem mounted at `/host`:

```bash
kubectl debug node/w1 -it --image=busybox:1.36
```

In the shell that opens:

```bash
cat /host/etc/kubernetes/kubelet.conf | head -12
grep staticPodPath /host/var/lib/kubelet/config.yaml
exit
```

You see the kubelet's kubeconfig (its `server:` line names the API server) and the static Pod path. This works even when you can't ssh to a node.

**Check your work**

- `kubectl get nodes` shows 3 nodes `Ready`.
- The `after-break` Deployment's Pod was scheduled and runs.
- `kubectl exec client -- nslookup kubernetes.default.svc.cluster.local` resolves.
- `kubectl exec client -- wget -qO- http://web` returns the nginx page.

**Clean up**

```bash
kubectl get pods | grep node-debugger
kubectl delete pod $(kubectl get pods -o name | grep node-debugger | cut -d/ -f2)
kubectl delete deployment web after-break
kubectl delete service web
kubectl delete pod client
```

Keep the backups in `/root` and the cluster: the final mock exam uses it.
