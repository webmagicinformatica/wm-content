# Lab: Debug a DNS failure caused by an egress policy, and inspect a node with kubectl debug

**Goal:** find out why a Pod can no longer reach a Service by name, prove it is DNS, trace it to a NetworkPolicy, fix it with the smallest rule, then open a shell on a node with `kubectl debug node` and read the kubelet's logs.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`, with the `web` Deployment and Service. No cost beyond Codespace time. About 20 minutes.

## Before you start

Continue in the `kcna-lab` folder; `kubectl get deploy web` shows `3/3` and `kubectl get svc web` exists. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Watch the lessons "kubectl debug: ephemeral containers, debugging copies and node shells" and "Troubleshooting access to an app" first.

## 1. It works

1. Start a client Pod and call `web` by name:

   ```bash
   kubectl run client --image=busybox:1.37 --labels=role=client --restart=Never -- sleep 3600
   kubectl wait --for=condition=Ready pod/client --timeout=60s
   kubectl exec client -- wget -qO- -T 5 http://web | head -4
   ```

   You see the start of the nginx welcome page.

## 2. Break it

2. A teammate adds a "lock down outbound traffic" policy for client Pods. Apply it:

   ```bash
   cat > egress-lockdown.yaml <<'YAML'
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: client-egress
   spec:
     podSelector:
       matchLabels:
         role: client
     policyTypes:
       - Egress
     egress:
       - to:
           - podSelector:
               matchLabels:
                 app: web
         ports:
           - port: 80
             protocol: TCP
   YAML
   kubectl apply -f egress-lockdown.yaml
   kubectl exec client -- wget -qO- -T 5 http://web | head -4
   ```

   After up to a minute (the DNS lookups time out one by one; `-T 5` doesn't limit them), the call fails with `wget: bad address 'web'`. The policy seems to allow traffic to `web` on port 80, so what's wrong?

## 3. Find the cause

3. Split the problem: is it the network to `web`, or the name? Call the Service by its IP, then look up the name:

   ```bash
   WEB_IP=$(kubectl get svc web -o jsonpath='{.spec.clusterIP}')
   kubectl exec client -- wget -qO- -T 5 "http://$WEB_IP" | head -4
   kubectl exec client -- nslookup -timeout=3 web
   ```

   By IP it works, so the path to `web` is open. `nslookup` times out (`connection timed out; no servers could be reached`): the Pod can't reach its DNS server.
4. Check that DNS itself is healthy, so you don't chase the wrong thing:

   ```bash
   kubectl -n kube-system get pods -l k8s-app=kube-dns
   kubectl -n kube-system get endpointslices -l kubernetes.io/service-name=kube-dns
   kubectl exec client -- cat /etc/resolv.conf
   ```

   Both CoreDNS Pods are `Running` and the `kube-dns` Service has endpoints; the Pod's `nameserver` is the `kube-dns` Service IP. CoreDNS is fine.
5. Look at the policies that select the client:

   ```bash
   kubectl get networkpolicy
   kubectl describe networkpolicy client-egress
   ```

   Once a policy with `Egress` selects a Pod, **only** the listed egress is allowed. The policy allows TCP 80 to `web` Pods, but not UDP and TCP 53 to CoreDNS in `kube-system`, so every DNS query is dropped. This is the most common NetworkPolicy mistake.

## 4. Fix it with the smallest rule

6. Add an egress rule for DNS to CoreDNS only:

   ```bash
   cat > egress-fixed.yaml <<'YAML'
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: client-egress
   spec:
     podSelector:
       matchLabels:
         role: client
     policyTypes:
       - Egress
     egress:
       - to:
           - podSelector:
               matchLabels:
                 app: web
         ports:
           - port: 80
             protocol: TCP
       - to:
           - namespaceSelector:
               matchLabels:
                 kubernetes.io/metadata.name: kube-system
             podSelector:
               matchLabels:
                 k8s-app: kube-dns
         ports:
           - port: 53
             protocol: UDP
           - port: 53
             protocol: TCP
   YAML
   kubectl apply -f egress-fixed.yaml
   kubectl exec client -- nslookup -timeout=3 web
   kubectl exec client -- wget -qO- -T 5 http://web | head -4
   kubectl exec client -- wget -qO- -T 5 http://example.com | head -2
   ```

   `nslookup` answers with the `web` Service IP (busybox may also print `server can't find` lines for the other search domains; the `Name` and `Address` lines are the answer), the call to `web` works again, and the call to `example.com` resolves but then fails: the policy still blocks everything else, as intended. The `namespaceSelector` and `podSelector` are in the same list item, so both must match.

## 5. A shell on a node

7. Open a debugging Pod on a worker node. It runs in the node's network and process namespaces and mounts the node's root file system at `/host`:

   ```bash
   kubectl debug node/kcna-worker -it --image=busybox:1.37
   ```

   At the prompt inside the debug Pod, run:

   ```bash
   chroot /host journalctl -u kubelet --no-pager -n 5
   chroot /host crictl ps | head -5
   exit
   ```

   You see the last five kubelet log lines and the containers running on that node. Use this when a node is `NotReady` or a Pod fails before its container starts. The debug Pod stays behind after you exit.

## Check your work

- With the lockdown policy, the call by IP worked and the lookup by name timed out.
- With the fixed policy, `nslookup web` answers and `wget http://web` works.
- You read kubelet logs from a `kubectl debug node` shell.

## Clean up

```bash
kubectl delete -f egress-fixed.yaml
kubectl delete pod client
kubectl get pods -o name | grep node-debugger | xargs -r kubectl delete
```

Keep `web` and its Service. Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **The first call in step 2 still works.** NetworkPolicy changes can take a few seconds. Run the `wget` again. If it never fails, check the client Pod has the label: `kubectl get pod client --show-labels` should show `role=client`.
- **`nslookup` prints `server can't find web`.** That is an answer, not a timeout: DNS is reachable. Use the short name `web` from a Pod in the `kcna` namespace, or the full name `web.kcna.svc.cluster.local`.
- **`chroot: can't execute 'journalctl'`.** Run `chroot /host ls /var/log` and read the container logs under `/var/log/pods` instead.
