# Lab: Troubleshoot Service traffic: endpoints, ports, kube-proxy and a NetworkPolicy

**Goal**

Fix four faults that each stop a Service from answering, the way the exam presents them: a selector that matches nothing, a wrong `targetPort`, kube-proxy missing from a node, and a NetworkPolicy that drops the traffic. For each, find the cause by following the path from the client to the Pod.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 30 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready`, CoreDNS is running, and the lab "Repair a broken cluster" is finished (nothing is still broken).
- Open a terminal on `cp1` with `multipass shell cp1`.
- Watch the lessons "Troubleshooting cluster networking" and "Troubleshooting access to an app" first.

## Set up the app and a client

1. Create a namespace with an app, its Service and a client Pod:

   ```bash
   kubectl create namespace net
   kubectl -n net create deployment api --image=nginx:1.28 --replicas=2
   kubectl -n net expose deployment api --port=80
   kubectl -n net run client --image=busybox:1.37 --restart=Never -- sleep 3600
   kubectl -n net rollout status deployment/api
   kubectl -n net wait --for=condition=Ready pod/client
   kubectl -n net exec client -- wget -qO- -T 3 http://api | head -4
   ```

   You see the start of the nginx welcome page. Keep this `wget` line handy: it is your test after each fix.

The path to check, in order: **DNS** (does the name resolve?) → **Service** (right port and `targetPort`?) → **endpoints** (does the selector match Ready Pods?) → **kube-proxy** (are the Service rules on the client's node?) → **NetworkPolicy** (is the traffic allowed?) → **Pod** (is the app listening?).

## Fault 1: the selector matches nothing

2. Break it:

   ```bash
   kubectl -n net patch service api -p '{"spec":{"selector":{"app":"api-v2"}}}'
   kubectl -n net exec client -- wget -qO- -T 3 http://api | head -4
   ```

   `wget` fails (`download timed out` or `connection refused`).
3. Diagnose: the name resolves (`kubectl -n net exec client -- nslookup api` answers), so look at the endpoints:

   ```bash
   kubectl -n net get endpointslices -l kubernetes.io/service-name=api
   kubectl -n net get service api -o jsonpath='{.spec.selector}{"\n"}'
   kubectl -n net get pods --show-labels
   ```

   The EndpointSlice's ENDPOINTS column is `<unset>`: no Pod has the label `app=api-v2`. The Pods are labelled `app=api`.
4. Fix it and test:

   ```bash
   kubectl -n net patch service api -p '{"spec":{"selector":{"app":"api"}}}'
   kubectl -n net exec client -- wget -qO- -T 3 http://api | head -4
   ```

## Fault 2: the wrong targetPort

5. Break it:

   ```bash
   kubectl -n net patch service api --type=json -p='[{"op":"replace","path":"/spec/ports/0/targetPort","value":8080}]'
   kubectl -n net exec client -- wget -qO- -T 3 http://api | head -4
   ```

   It fails with `connection refused`.
6. Diagnose: endpoints exist this time, but look at their port:

   ```bash
   kubectl -n net get endpointslices -l kubernetes.io/service-name=api -o wide
   kubectl -n net describe service api | grep -E 'Port|TargetPort|Endpoints'
   POD_IP=$(kubectl -n net get pod -l app=api -o jsonpath='{.items[0].status.podIP}')
   kubectl -n net exec client -- wget -qO- -T 3 http://$POD_IP:80 | head -2
   ```

   The endpoints point at port `8080`, but calling a Pod IP directly on port `80` works: nginx listens on 80. "Refused" means the packet arrived and nothing listened; "timed out" usually means something dropped it.
7. Fix it:

   ```bash
   kubectl -n net patch service api --type=json -p='[{"op":"replace","path":"/spec/ports/0/targetPort","value":80}]'
   kubectl -n net exec client -- wget -qO- -T 3 http://api | head -4
   ```

## Fault 3: kube-proxy missing on a node

8. Note which node the client runs on, then keep kube-proxy off that node with a node selector no node has:

   ```bash
   CLIENT_NODE=$(kubectl -n net get pod client -o jsonpath='{.spec.nodeName}')
   echo "$CLIENT_NODE"
   kubectl -n kube-system get ds kube-proxy -o yaml > kube-proxy-backup.yaml
   kubectl -n kube-system patch ds kube-proxy -p '{"spec":{"template":{"spec":{"nodeSelector":{"broken":"yes"}}}}}'
   kubectl -n kube-system get pods -l k8s-app=kube-proxy -o wide
   ```

   After a few seconds no kube-proxy Pods are left. Services that already worked may keep working for a while, because the rules kube-proxy wrote stay in the kernel; a new Service shows the fault at once.
9. Create a new Service and test it:

   ```bash
   kubectl -n net expose deployment api --name=api2 --port=80
   kubectl -n net exec client -- wget -qO- -T 3 http://api2 | head -4
   ```

   The name resolves (CoreDNS works), the EndpointSlice has both Pods, and the Pod IPs answer directly, yet `api2` times out: nothing on the node translates the ClusterIP to a Pod.
10. Diagnose on the client's node:

    ```bash
    kubectl -n kube-system get ds kube-proxy
    kubectl -n kube-system get ds kube-proxy -o jsonpath='{.spec.template.spec.nodeSelector}{"\n"}'
    ```

    DESIRED is `0` and the template has the `broken: yes` selector. To confirm, open a new terminal on your computer (not inside `cp1`) and `multipass shell` to the node you noted; there, `sudo iptables-save | grep -c api2` prints `0` if kube-proxy runs in iptables mode, or `sudo nft list ruleset | grep -c api2` prints `0` in nftables mode: no rules for the new Service.
11. Fix it and test:

    ```bash
    kubectl -n kube-system patch ds kube-proxy --type=json -p='[{"op":"remove","path":"/spec/template/spec/nodeSelector/broken"}]'
    kubectl -n kube-system rollout status ds kube-proxy
    kubectl -n net exec client -- wget -qO- -T 3 http://api2 | head -4
    ```

    kube-proxy runs on every node again, and `api2` answers.

## Fault 4: a NetworkPolicy

12. Break it:

    ```bash
    cat <<'EOF' | kubectl apply -f -
    apiVersion: networking.k8s.io/v1
    kind: NetworkPolicy
    metadata:
      name: api-only-from-frontend
      namespace: net
    spec:
      podSelector:
        matchLabels:
          app: api
      policyTypes: ["Ingress"]
      ingress:
        - from:
            - podSelector:
                matchLabels:
                  role: frontend
          ports:
            - port: 80
    EOF
    kubectl -n net exec client -- wget -qO- -T 3 http://api | head -4
    ```

    It times out.
13. Diagnose: DNS, endpoints, ports and kube-proxy are all fine now, so list the policies that select the `api` Pods and compare their rules with the client's labels:

    ```bash
    kubectl -n net get networkpolicy
    kubectl -n net describe networkpolicy api-only-from-frontend
    kubectl -n net get pod client --show-labels
    ```

    Only Pods labelled `role=frontend` may connect; `client` has only `run=client`. Calico enforces the policy.
14. Fix it the least-privilege way, by labelling the client rather than deleting the policy:

    ```bash
    kubectl -n net label pod client role=frontend
    kubectl -n net exec client -- wget -qO- -T 3 http://api | head -4
    ```

**Check your work**

- After each fix, `wget http://api` (or `api2`) from `client` printed the nginx page.
- You can name the clue for each fault: empty endpoints, refused on the endpoint port, no kube-proxy rules for a new Service, and a policy whose `from` doesn't match the client.

**Clean up**

```bash
kubectl delete namespace net
kubectl -n kube-system get ds kube-proxy
```

Check kube-proxy's DESIRED equals the number of nodes (3). If not, restore it with `kubectl replace -f kube-proxy-backup.yaml` (delete the `resourceVersion` line from the file first). Then remove the backup with `rm kube-proxy-backup.yaml`. Keep the cluster for the final mock exam; stop the VMs with `multipass stop --all` between sessions.

**Troubleshooting**

- **`api2` works even without kube-proxy.** Some Calico setups replace kube-proxy with an eBPF data plane. Check with `kubectl get felixconfiguration default -o yaml | grep -i bpf`; in that case fault 3 doesn't apply to your cluster, so restore kube-proxy and move on.
- **The `remove` patch fails.** Check the selector with `kubectl -n kube-system get ds kube-proxy -o jsonpath='{.spec.template.spec.nodeSelector}'`. The default kubeadm kube-proxy has `kubernetes.io/os: linux` there, which must stay.
- **Fault 1's `wget` still works.** Wait a few seconds for the EndpointSlice to update, then test again.
