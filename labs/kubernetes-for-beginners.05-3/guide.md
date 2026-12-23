# Lab: Lock down traffic with NetworkPolicies

**Goal:** confirm the cluster enforces NetworkPolicies, deny all incoming traffic in the namespace, then allow only the paths the app needs: anyone to the web front end, the web and named clients to the API, and only the API to Redis. Finally limit where the API itself may connect, keeping DNS working.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. kind's network plugin, kindnet, enforces NetworkPolicies. No cost beyond Codespace time. About 20 minutes.

## Before you start

Continue from the previous lab: `web` (NodePort 30080), `api`, the `redis` StatefulSet, the `clear-done` CronJob and the Gateway run in `tasklist`. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

## 1. Before any policy: everything can reach Redis

1. Start a throwaway Pod that has `redis-cli` and ping Redis from it:

   ```bash
   kubectl run intruder --rm -it --restart=Never --image=redis:8.12 -- redis-cli -t 3 -h redis -p 6379 PING
   ```

   It prints `PONG`. With no NetworkPolicy, any Pod in the cluster can reach any other Pod.

## 2. Deny all incoming traffic

2. Create `k8s/netpol/policies.yaml` with only the first policy for now. An empty `podSelector` selects every Pod in the namespace, and listing `Ingress` with no rules allows nothing in:

   ```yaml
   # 1. Nothing may reach any Pod in this namespace unless another policy allows it.
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: default-deny-ingress
   spec:
     podSelector: {}
     policyTypes: ["Ingress"]
   ```

   ```bash
   kubectl apply -f k8s/netpol/policies.yaml
   curl -s -m 5 -o /dev/null -w "%{http_code}\n" localhost:30080/api/tasks
   ```

   The request times out and prints `000`: the web Pods no longer accept connections. The app is broken, which proves the cluster enforces policies. (Probes still work: traffic from a Pod's own node, which is where the kubelet runs probes, is always allowed.)

## 3. Allow only what the app needs

3. Replace `k8s/netpol/policies.yaml` with the full set. Policies add up: a Pod's allowed traffic is the union of every policy that selects it:

   ```yaml
   # 1. Nothing may reach any Pod in this namespace unless another policy allows it.
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: default-deny-ingress
   spec:
     podSelector: {}
     policyTypes: ["Ingress"]
   ---
   # 2. The web front end accepts traffic from anywhere on its port (NodePort and Gateway).
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: web-allow-http
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: web
     policyTypes: ["Ingress"]
     ingress:
     - ports:
       - port: 8080
   ---
   # 3. The API accepts traffic from the web Pods, from API clients in this namespace, and from the Gateway's proxy.
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: api-allow-clients
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: api
     policyTypes: ["Ingress"]
     ingress:
     - from:
       - podSelector:
           matchLabels:
             app.kubernetes.io/name: web
       - podSelector:
           matchLabels:
             tasklist.example.com/api-client: "true"
       - namespaceSelector:
           matchLabels:
             kubernetes.io/metadata.name: envoy-gateway-system
       ports:
       - port: 8080
   ---
   # 4. Redis accepts traffic only from the API Pods.
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: redis-allow-api
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: redis
     policyTypes: ["Ingress"]
     ingress:
     - from:
       - podSelector:
           matchLabels:
             app.kubernetes.io/name: api
       ports:
       - port: 6379
   ```

   The API allows three sources in one `from` list, and each list item is an OR: Pods labelled `web`, Pods labelled `tasklist.example.com/api-client: "true"` in this namespace, or any Pod in the `envoy-gateway-system` namespace (the Gateway's proxy). Every namespace has the label `kubernetes.io/metadata.name` with its own name, which makes namespaces easy to select.

4. The `clear-done` CronJob calls the API, so its Pods need the client label. In `k8s/batch/clear-done-cronjob.yaml`, add labels to the Job's Pod template (under `jobTemplate.spec.template`, above its `spec`):

   ```yaml
         template:
           metadata:
             labels:
               tasklist.example.com/api-client: "true"
           spec:
   ```

5. Apply both and test the app again:

   ```bash
   kubectl apply -f k8s/netpol/policies.yaml -f k8s/batch/clear-done-cronjob.yaml
   kubectl get networkpolicies
   curl -s -o /dev/null -w "%{http_code}\n" localhost:30080/api/tasks
   kubectl create job clear-test --from=cronjob/clear-done
   kubectl wait --for=condition=complete job/clear-test --timeout=60s && kubectl logs job/clear-test
   ```

   You see four policies, the app answers `200` again, and the test Job prints `{"removed":...}`. If you still have the Gateway port-forward from the previous lab, `localhost:8888/api/info` works too.

## 4. Prove that strangers are blocked

6. Try Redis again from a Pod without the right labels, and then from a Pod that pretends to be the web front end:

   ```bash
   kubectl run intruder --rm -it --restart=Never --image=redis:8.12 -- redis-cli -t 3 -h redis -p 6379 PING
   kubectl run intruder --rm -it --restart=Never --image=redis:8.12 --labels=app.kubernetes.io/name=web -- redis-cli -t 3 -h redis -p 6379 PING
   ```

   Both fail with `Could not connect to Redis at redis:6379: Connection timed out` after about three seconds (`-t 3` sets the timeout), because Redis only accepts the API's Pods. The second test shows that labels are the identity a NetworkPolicy sees: anyone who can create Pods with any labels in the namespace can match a policy, so RBAC and Pod Security matter too.

7. Call the API directly from an unlabelled Pod, then from a labelled one:

   ```bash
   kubectl run probe --rm -it --restart=Never --image=busybox:1.37 -- wget -qO- -T 3 http://api:8080/api/info
   kubectl run probe --rm -it --restart=Never --image=busybox:1.37 --labels=tasklist.example.com/api-client=true -- wget -qO- -T 3 http://api:8080/api/info
   ```

   The first prints `wget: download timed out`; the second prints the API's JSON.

## 5. Limit the API's outgoing traffic, keeping DNS

8. Create `k8s/netpol/api-egress.yaml`. Once a policy with `Egress` selects a Pod, everything outgoing that isn't listed is denied, including DNS lookups, so DNS to CoreDNS (labelled `k8s-app: kube-dns` in `kube-system`) must be allowed explicitly:

   ```yaml
   # The API may only talk to Redis and to the cluster DNS.
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: api-egress
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: api
     policyTypes: ["Egress"]
     egress:
     - to:
       - podSelector:
           matchLabels:
             app.kubernetes.io/name: redis
       ports:
       - port: 6379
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
   ```

   ```bash
   kubectl apply -f k8s/netpol/api-egress.yaml
   POD=$(kubectl get pods -l app.kubernetes.io/name=api -o jsonpath='{.items[0].metadata.name}')
   scripts/call.sh $POD GET /readyz
   kubectl exec $POD -c api -- python -c "import urllib.request as u; print(u.urlopen('http://web', timeout=3).status)"
   ```

   `/readyz` answers `200 ready`: the API still resolves `redis` and reaches it. The second command fails with a timeout error: the API may not open connections to the web Pods. Check the app end to end once more with `curl -s localhost:30080/api/tasks`.

9. Commit:

   ```bash
   git add k8s && git commit -m "NetworkPolicies" && git push
   ```

## Check your work

- With the policies in place, the app works end to end through the NodePort, and the labelled CronJob reaches the API.
- An unlabelled Pod can't reach Redis or the API, and a Pod labelled as `web` still can't reach Redis.
- The API resolves names and reaches Redis, but can't connect to the web Pods.

## Clean up

Delete the test Job. Keep the policies for the rest of the labs:

```bash
kubectl delete job clear-test --interactive=false
```

Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or recreate it from `kind/cluster.yaml`.
