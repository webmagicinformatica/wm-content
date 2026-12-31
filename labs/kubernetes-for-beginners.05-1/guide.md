# Lab: Services and DNS for the app

**Goal:** expose the web front end outside the cluster with a NodePort Service, break and fix a Service selector, find Services and StatefulSet Pods by DNS name, watch EndpointSlices follow scaling and readiness, and check which mode kube-proxy uses.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, namespace `tasklist`. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue from the previous lab: `api`, `web`, the `redis` StatefulSet and their Services run in `tasklist`. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

## 1. Reach the web front end with a NodePort

1. Change the `web` Service in `k8s/web/web.yaml` to a NodePort on port `30080`. The kind cluster file maps port `30080` of the control plane node to the Codespace, and a NodePort is open on every node. Replace the Service part of the file with:

   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     name: web
     labels:
       app.kubernetes.io/name: web
   spec:
     type: NodePort
     selector:
       app.kubernetes.io/name: web
     ports:
     - name: http
       port: 80
       targetPort: http
       nodePort: 30080
   ```

   ```bash
   kubectl apply -f k8s/web/
   kubectl get svc
   ```

   `web` now shows `TYPE NodePort` and `PORT(S) 80:30080/TCP`. `api`, `redis` (ClusterIP) and `redis-headless` (`CLUSTER-IP None`) are unchanged.

2. Call the app through the node port:

   ```bash
   curl -s localhost:30080/api/info; echo
   curl -s -X POST -H 'Content-Type: application/json' -d '{"title":"Reached through a NodePort"}' localhost:30080/api/tasks; echo
   ```

   The request goes Codespace → control plane node port `30080` → kube-proxy's rules → a `web` Pod → nginx → the `api` Service → an API Pod. You get the API's `info` JSON and the new task. To see the page in a browser, open the **Ports** tab in VS Code, select **Forward a Port**, enter `30080` and open the forwarded address.

## 2. A Service with no endpoints

3. Break the `api` Service: in `k8s/api/service.yaml` change the selector to `app.kubernetes.io/name: apis` (a typo) and apply it:

   ```bash
   kubectl apply -f k8s/api/service.yaml
   sleep 3
   curl -s -o /dev/null -w "%{http_code}\n" localhost:30080/api/tasks
   kubectl get endpointslices -l kubernetes.io/service-name=api
   kubectl describe svc api | grep -E "Selector|Endpoints"
   ```

   The web front end returns `502` (nginx can't reach any API Pod). The EndpointSlice shows `ENDPOINTS <unset>`, and `describe` shows the selector `app.kubernetes.io/name=apis` with no endpoints.

4. Compare the selector with the Pods' labels, then fix the typo and apply again:

   ```bash
   kubectl get pods -l app.kubernetes.io/name=apis
   kubectl get pods -l app.kubernetes.io/name=api
   ```

   The first returns no Pods, the second returns three. Change the selector back to `api`, then:

   ```bash
   kubectl apply -f k8s/api/service.yaml
   kubectl get endpointslices -l kubernetes.io/service-name=api -o wide
   curl -s -o /dev/null -w "%{http_code}\n" localhost:30080/api/tasks
   ```

   The EndpointSlice lists three IPs on port `8080` and the app answers `200` again.

## 3. DNS names

5. Start a throwaway debug Pod with DNS tools and look up the Services:

   ```bash
   kubectl run dns --rm -it --restart=Never --image=busybox:1.37 -- sh
   ```

   At the `/ #` prompt:

   ```bash
   cat /etc/resolv.conf
   nslookup api.tasklist.svc.cluster.local
   nslookup redis-headless.tasklist.svc.cluster.local
   nslookup redis-0.redis-headless.tasklist.svc.cluster.local
   nslookup kubernetes.default.svc.cluster.local
   exit
   ```

   `resolv.conf` has the cluster DNS Service's IP as `nameserver`, the search list `tasklist.svc.cluster.local svc.cluster.local cluster.local` and `options ndots:5`. `api` returns its ClusterIP. The headless `redis-headless` returns the Pod's IP, not a virtual IP, and so does `redis-0.redis-headless`. `kubernetes` in the `default` namespace is the API server's Service. busybox's `nslookup` is simple and doesn't always apply the search list, so full names are the reliable test with it.

   Applications use the system resolver, which does apply the search list. Check short names from the API container:

   ```bash
   kubectl exec deploy/api -- python -c "import socket; [print(n, socket.gethostbyname(n)) for n in ['api', 'redis-0.redis-headless', 'kubernetes.default']]"
   ```

   `api` and `redis-0.redis-headless` resolve within the Pod's own namespace. A name in another namespace needs at least `<service>.<namespace>`, such as `kubernetes.default`.

## 4. Endpoints follow scaling and readiness

6. Scale the API to five replicas and watch the EndpointSlice grow:

   ```bash
   kubectl scale deployment api --replicas=5
   kubectl get endpointslices -l kubernetes.io/service-name=api -o wide -w
   ```

   Two more IPs appear as the new Pods become Ready. Stop the watch with **Ctrl+C**.

7. Make one Pod unready and see it leave, then bring it back:

   ```bash
   POD=$(kubectl get pods -l app.kubernetes.io/name=api -o jsonpath='{.items[0].metadata.name}')
   scripts/call.sh $POD POST /admin/ready/off
   sleep 15
   kubectl get endpointslices -l kubernetes.io/service-name=api -o jsonpath='{range .items[*].endpoints[*]}{.targetRef.name}{" ready="}{.conditions.ready}{"\n"}{end}'
   scripts/call.sh $POD POST /admin/ready/on
   ```

   The Pod is still listed in the slice, but with `ready=false`, so kube-proxy sends it no traffic. Scale back to the number in your file with `kubectl apply -f k8s/api/` (three replicas).

## 5. How Services are implemented

8. Check which mode kube-proxy runs in:

   ```bash
   kubectl -n kube-system get configmap kube-proxy -o jsonpath='{.data.config\.conf}' | grep '^mode'
   kubectl -n kube-system get pods -l k8s-app=kube-proxy -o wide
   ```

   The first command prints `mode: iptables`, kind's default (kind can also run kube-proxy in `nftables` mode, the recommended mode on Linux today; `ipvs` is deprecated). There is one kube-proxy Pod per node: each programs its node's rules for every Service.

9. Commit:

   ```bash
   git add k8s && git commit -m "NodePort for web" && git push
   ```

## Check your work

- `curl -s localhost:30080/api/info` returns the API's JSON through the `web` NodePort.
- You found the cause of the empty EndpointSlice and fixed the selector.
- From a Pod, `api` and `api.tasklist.svc.cluster.local` resolve to the ClusterIP, and `redis-0.redis-headless` resolves to the Redis Pod's IP.
- An unready Pod stays in the EndpointSlice with `ready=false`.

## Clean up

Nothing extra to delete: the debug Pods were removed with `--rm`. Keep the Services for the next lab. Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or recreate it from `kind/cluster.yaml`.
