# Lab: Configure an app with a ConfigMap, a Secret, resources, probes and scheduling rules

**Goal:** give a Pod its settings from a ConfigMap and a Secret, set resource requests and limits and read the QoS class, add health checks and see what a failing readiness probe does, then steer Pods with a taint, a toleration and a nodeSelector.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`, with the `web` Deployment from the previous lab. No cost beyond Codespace time. About 25 minutes.

## Before you start

Continue in the `kcna-lab` folder. `kubectl get deploy web` shows `3/3` ready. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes.

## 1. A ConfigMap and a Secret

1. Create both from literal values:

   ```bash
   kubectl create configmap app-config --from-literal=GREETING="Hello from a ConfigMap"
   kubectl create secret generic app-secret --from-literal=API_TOKEN="not-a-real-token"
   ```

2. Run a Pod that uses them as environment variables and as files:

   ```bash
   cat > config-pod.yaml <<'YAML'
   apiVersion: v1
   kind: Pod
   metadata:
     name: config-demo
   spec:
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "sleep 3600"]
         env:
           - name: GREETING
             valueFrom:
               configMapKeyRef:
                 name: app-config
                 key: GREETING
           - name: API_TOKEN
             valueFrom:
               secretKeyRef:
                 name: app-secret
                 key: API_TOKEN
         volumeMounts:
           - name: config
             mountPath: /etc/app
             readOnly: true
     volumes:
       - name: config
         configMap:
           name: app-config
   YAML
   kubectl apply -f config-pod.yaml
   kubectl wait --for=condition=Ready pod/config-demo --timeout=60s
   kubectl exec config-demo -- sh -c 'echo "$GREETING / $API_TOKEN"; cat /etc/app/GREETING; echo'
   ```

   It prints `Hello from a ConfigMap / not-a-real-token`, then the greeting again from the mounted file `/etc/app/GREETING`. Each key of the ConfigMap became one file.
3. See that a Secret is only encoded:

   ```bash
   kubectl get secret app-secret -o jsonpath='{.data.API_TOKEN}'; echo
   kubectl get secret app-secret -o jsonpath='{.data.API_TOKEN}' | base64 -d; echo
   ```

   The first line is base64 text, the second the original value. Anyone who can read the Secret object can read the value, which is why RBAC on Secrets and encryption at rest matter.

## 2. Requests, limits and QoS

4. Add resources and health checks to `web` by replacing `web.yaml`:

   ```bash
   cat > web.yaml <<'YAML'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
     labels:
       app: web
   spec:
     replicas: 3
     selector:
       matchLabels:
         app: web
     template:
       metadata:
         labels:
           app: web
       spec:
         containers:
           - name: nginx
             image: nginx:1.27
             ports:
               - containerPort: 80
             resources:
               requests:
                 cpu: 50m
                 memory: 64Mi
               limits:
                 cpu: 200m
                 memory: 128Mi
             readinessProbe:
               httpGet:
                 path: /
                 port: 80
               periodSeconds: 5
             livenessProbe:
               httpGet:
                 path: /
                 port: 80
               periodSeconds: 10
   YAML
   kubectl apply -f web.yaml
   kubectl rollout status deployment/web
   kubectl get pods -l app=web -o custom-columns=NAME:.metadata.name,QOS:.status.qosClass
   ```

   Every Pod shows `Burstable`: requests are set but lower than limits. If requests equalled limits for CPU and memory, the class would be `Guaranteed`; with no requests or limits at all, `BestEffort`, the first to be evicted when a node runs short of memory.

## 3. A failing readiness probe

5. Point the readiness probe at a page that doesn't exist:

   ```bash
   kubectl patch deployment web --type=json \
     -p '[{"op":"replace","path":"/spec/template/spec/containers/0/readinessProbe/httpGet/path","value":"/missing"}]'
   sleep 20
   kubectl get pods -l app=web
   ```

   A new Pod shows `0/1` in READY with `0` restarts: nginx answers `/missing` with 404, so the Pod never becomes ready and would receive no Service traffic. The liveness probe still passes, so nothing restarts. The rollout waits, and the old ready Pods keep running, which is how a bad change is contained. `kubectl describe pod` on the new Pod shows `Readiness probe failed: HTTP probe failed with statuscode: 404`.
6. Fix it by applying the file again:

   ```bash
   kubectl apply -f web.yaml
   kubectl rollout status deployment/web
   ```

## 4. Taints, tolerations and a nodeSelector

7. Taint one worker and scale up:

   ```bash
   kubectl taint nodes kcna-worker2 lab=blocked:NoSchedule
   kubectl scale deployment web --replicas=6
   kubectl get pods -l app=web -o wide
   ```

   Pods that were already on `kcna-worker2` stay (NoSchedule affects only new placements), but every new Pod lands on `kcna-worker`.
8. Let `web` onto the tainted node and pin it there:

   ```bash
   kubectl patch deployment web -p '{"spec":{"template":{"spec":{"tolerations":[{"key":"lab","operator":"Equal","value":"blocked","effect":"NoSchedule"}],"nodeSelector":{"kubernetes.io/hostname":"kcna-worker2"}}}}}'
   kubectl rollout status deployment/web
   kubectl get pods -l app=web -o wide
   ```

   Now all six Pods run on `kcna-worker2`. The toleration only allows the node; the nodeSelector is what requires it.
9. Undo the scheduling rules and the taint:

   ```bash
   kubectl taint nodes kcna-worker2 lab=blocked:NoSchedule-
   kubectl patch deployment web --type=json \
     -p '[{"op":"remove","path":"/spec/template/spec/tolerations"},{"op":"remove","path":"/spec/template/spec/nodeSelector"}]'
   kubectl apply -f web.yaml
   kubectl rollout status deployment/web
   ```

   The JSON patch removes the toleration and nodeSelector. They have to be removed explicitly: `kubectl apply` only deletes fields that an earlier apply of the file set, and these came from `kubectl patch`. Applying the file then sets 3 replicas again.

## Check your work

- `config-demo` printed the ConfigMap and Secret values.
- `web` Pods report the `Burstable` QoS class and pass their probes (`3/3` ready).
- You saw the taint keep new Pods off `kcna-worker2` until the toleration and nodeSelector sent them there.

## Clean up

```bash
kubectl delete pod config-demo
kubectl delete configmap app-config
kubectl delete secret app-secret
kubectl describe node kcna-worker2 | grep Taints
```

The last command shows `Taints: <none>`. Deleting the busybox Pod takes about 30 seconds: its shell ignores the stop signal, so Kubernetes waits out the grace period. Keep `web` and the cluster for the next lab. Stop the Codespace when you take a break; the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`.
