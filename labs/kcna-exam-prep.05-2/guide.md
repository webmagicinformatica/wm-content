# Lab: Autoscale a Deployment with metrics-server and a HorizontalPodAutoscaler

**Goal:** install metrics-server so the cluster has the Metrics API, read live CPU and memory with `kubectl top`, then put a HorizontalPodAutoscaler (HPA) on a CPU-hungry Deployment, load it and watch it scale out and back in.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`. No cost beyond Codespace time. About 20 minutes, most of it watching.

## Before you start

Continue in the `kcna-lab` folder; the cluster is running and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Watch the lesson "Autoscaling: the Metrics API, HorizontalPodAutoscaler, VerticalPodAutoscaler and node autoscaling" first.

## 1. Install metrics-server

1. Install metrics-server, pinned to a release. kind's kubelets use self-signed serving certificates, so on kind (and only on a lab cluster like this) metrics-server needs `--kubelet-insecure-tls`:

   ```bash
   kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/download/v0.9.2/components.yaml
   kubectl -n kube-system patch deployment metrics-server --type=json \
     -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
   kubectl -n kube-system rollout status deployment/metrics-server
   kubectl get apiservices v1beta1.metrics.k8s.io
   ```

   The APIService shows `True` under `AVAILABLE`: metrics-server now serves the `metrics.k8s.io` API through the API server.
2. After about a minute, read the numbers:

   ```bash
   kubectl top nodes
   kubectl top pods
   ```

   You see CPU in millicores (`m`) and memory for each node and each Pod in `kcna`. If kubectl says metrics are not available yet, wait another 30 seconds.

## 2. A Deployment to scale

3. Run the CPU-heavy sample app from the Kubernetes HPA walkthrough. It needs a CPU request, because the HPA measures usage as a percentage of the request:

   ```bash
   cat > php-apache.yaml <<'YAML'
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: php-apache
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: php-apache
     template:
       metadata:
         labels:
           app: php-apache
       spec:
         containers:
           - name: php-apache
             image: registry.k8s.io/hpa-example
             ports:
               - containerPort: 80
             resources:
               requests:
                 cpu: 200m
               limits:
                 cpu: 500m
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: php-apache
   spec:
     selector:
       app: php-apache
     ports:
       - port: 80
   YAML
   kubectl apply -f php-apache.yaml
   kubectl rollout status deployment/php-apache
   ```

4. Add an HPA that keeps average CPU at 50% of the request, with 1 to 5 replicas:

   ```bash
   cat > php-hpa.yaml <<'YAML'
   apiVersion: autoscaling/v2
   kind: HorizontalPodAutoscaler
   metadata:
     name: php-apache
   spec:
     scaleTargetRef:
       apiVersion: apps/v1
       kind: Deployment
       name: php-apache
     minReplicas: 1
     maxReplicas: 5
     metrics:
       - type: Resource
         resource:
           name: cpu
           target:
             type: Utilization
             averageUtilization: 50
   YAML
   kubectl apply -f php-hpa.yaml
   kubectl get hpa php-apache
   ```

   After a minute, TARGETS shows something like `cpu: 0%/50%` and REPLICAS `1`. If it shows `<unknown>/50%`, wait: the HPA needs a first reading from the Metrics API.

## 3. Load it and watch

5. Start a load generator in the background:

   ```bash
   kubectl run load --image=busybox:1.37 --restart=Never -- /bin/sh -c "while sleep 0.01; do wget -q -O- http://php-apache; done"
   kubectl get hpa php-apache -w
   ```

   Within a minute or two TARGETS climbs well above 50% and REPLICAS rises to 3, 4 or 5. The HPA controller checks every 15 seconds and computes `desired = ceil(current replicas × current usage / target)`. Press **Ctrl+C** when the replicas stop changing, and look at the reasons:

   ```bash
   kubectl describe hpa php-apache | tail -8
   kubectl top pods -l app=php-apache
   ```

   The events show `New size: 3; reason: cpu resource utilization (percentage of request) above target` (the numbers may differ).
6. Stop the load and watch it scale in:

   ```bash
   kubectl delete pod load
   kubectl get hpa php-apache -w
   ```

   Usage drops to near 0% at once, but REPLICAS stays up for about five minutes before it returns to `1`. That is the HPA's default scale-down stabilization window, which stops it from flapping. Press **Ctrl+C** when it shows `1`, or move on without waiting.

The VerticalPodAutoscaler changes requests instead of replica counts and is a separate add-on; node autoscaling (Cluster Autoscaler or Karpenter) adds nodes when Pods can't be scheduled. A kind cluster has neither.

## Check your work

- `kubectl top nodes` printed CPU and memory for three nodes.
- `kubectl describe hpa php-apache` shows at least one scale-up event.
- After the load stopped, the replicas went back down (or you saw the stabilization window holding them).

## Clean up

```bash
kubectl delete pod load --ignore-not-found
kubectl delete -f php-hpa.yaml -f php-apache.yaml
```

Keep metrics-server; `kubectl top` is useful in later labs. Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **`error: Metrics API not available`.** metrics-server isn't ready. Run `kubectl -n kube-system logs deploy/metrics-server`; if you see TLS errors about the kubelet certificate, the `--kubelet-insecure-tls` patch didn't apply. Run the patch command again.
- **TARGETS stays `<unknown>`.** The Deployment has no CPU request, or metrics-server isn't ready yet. Check `kubectl get deploy php-apache -o jsonpath='{.spec.template.spec.containers[0].resources}'`.
- **The replicas don't rise.** Check the load Pod is `Running` with `kubectl logs load` (it prints `OK!` lines). On a busy Codespace the load may be lower; run a second load Pod named `load2`.
