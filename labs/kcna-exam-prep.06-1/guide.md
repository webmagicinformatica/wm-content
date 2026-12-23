# Lab: Reach an app through a Service and DNS, then lock it down with a NetworkPolicy

**Goal:** expose the `web` Deployment with a Service, reach it by DNS name, compare NodePort and headless Services, then block and selectively allow traffic with NetworkPolicies.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`, with the `web` Deployment (3 Pods). kind's default network plugin, kindnet, enforces NetworkPolicies. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue in the `kcna-lab` folder. `kubectl get deploy web` shows `3/3` ready. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes.

## 1. A ClusterIP Service and DNS

1. Expose `web` inside the cluster:

   ```bash
   kubectl expose deployment web --port=80
   kubectl get service web
   kubectl get endpointslices -l kubernetes.io/service-name=web
   ```

   The Service has TYPE `ClusterIP` and a virtual IP in CLUSTER-IP. Its EndpointSlice lists the three Pod IPs on port 80: the Service's selector, `app=web`, matched the Pods.
2. Start a client Pod and call the Service by name:

   ```bash
   kubectl run client --image=busybox:1.37 -- sleep 3600
   kubectl wait --for=condition=Ready pod/client --timeout=60s
   kubectl exec client -- wget -qO- -T 3 http://web | head -4
   kubectl exec client -- wget -qO- -T 3 http://web.kcna | head -4
   kubectl exec client -- nslookup web.kcna.svc.cluster.local
   ```

   The two calls print the start of the nginx welcome page. `web` works from the same namespace, `web.kcna` from any namespace, and the full name is `web.kcna.svc.cluster.local`. `nslookup` answers with the Service's cluster IP, served by CoreDNS. Busybox `nslookup` may also print `*** Can't find ...: No answer` for the IPv6 (AAAA) lookup; the IPv4 `Address` lines are the answer that matters.

## 2. A NodePort Service

3. Change the Service type and find the port:

   ```bash
   kubectl patch service web -p '{"spec":{"type":"NodePort"}}'
   PORT=$(kubectl get service web -o jsonpath='{.spec.ports[0].nodePort}'); echo "$PORT"
   NODE_IP=$(kubectl get node kcna-worker -o jsonpath='{.status.addresses[?(@.type=="InternalIP")].address}')
   curl -s "http://$NODE_IP:$PORT" | head -4
   ```

   The port is in the range 30000 to 32767, and `curl` from the Codespace prints the welcome page: every node now listens on that port and forwards to the Service. On a computer where the node IPs aren't reachable (Docker Desktop on macOS or Windows), run the call inside a node instead: `docker exec kcna-worker curl -s "http://$NODE_IP:$PORT" | head -4`.
4. Put the Service back to ClusterIP by recreating it:

   ```bash
   kubectl delete service web
   kubectl expose deployment web --port=80
   ```

## 3. A headless Service

5. Create a Service with no cluster IP and compare the DNS answers:

   ```bash
   kubectl expose deployment web --name=web-headless --port=80 --cluster-ip=None
   kubectl exec client -- nslookup web-headless.kcna.svc.cluster.local
   kubectl get pods -l app=web -o wide
   ```

   The headless Service returns three addresses, the Pod IPs shown by `kubectl get pods -o wide`, where `web` returned one virtual IP. Headless Services are how StatefulSets give each Pod its own DNS name. Busybox `nslookup` may also print `*** Can't find ...: No answer` for the IPv6 (AAAA) lookup; the IPv4 `Address` lines are the answer that matters.

## 4. Default deny, then allow

6. Block all incoming traffic to every Pod in the namespace:

   ```bash
   cat > deny-all.yaml <<'YAML'
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: default-deny-ingress
   spec:
     podSelector: {}
     policyTypes:
       - Ingress
   YAML
   kubectl apply -f deny-all.yaml
   kubectl exec client -- wget -qO- -T 3 http://web
   ```

   After about three seconds the call fails with `download timed out`. The empty `podSelector` selects every Pod, and with no ingress rules nothing is allowed in. DNS still works, because CoreDNS runs in `kube-system`, which this policy doesn't cover.
7. Allow traffic to `web` only from Pods labelled `access=web`:

   ```bash
   cat > allow-web.yaml <<'YAML'
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: allow-web-from-labelled
   spec:
     podSelector:
       matchLabels:
         app: web
     policyTypes:
       - Ingress
     ingress:
       - from:
           - podSelector:
               matchLabels:
                 access: web
         ports:
           - protocol: TCP
             port: 80
   YAML
   kubectl apply -f allow-web.yaml
   kubectl exec client -- wget -qO- -T 3 http://web
   kubectl label pod client access=web
   kubectl exec client -- wget -qO- -T 3 http://web | head -4
   ```

   Before the label the call still times out; after it, the welcome page comes back. Policies add up: traffic is allowed if any policy that selects the Pod allows it.

## Check your work

- `client` reaches `web` by `web`, `web.kcna` and `web.kcna.svc.cluster.local`.
- `web-headless` returns the three Pod IPs.
- With both policies in place, only Pods labelled `access=web` can reach `web`.

## Clean up

Delete what the next labs don't need, and keep `web` and its Service:

Deleting a busybox Pod takes about 30 seconds: its shell ignores the stop signal, so Kubernetes waits out the grace period.

```bash
kubectl delete networkpolicy default-deny-ingress allow-web-from-labelled
kubectl delete service web-headless
kubectl delete pod client
```

Keep the cluster for the next lab. Stop the Codespace when you take a break; the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`.
