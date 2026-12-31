# Lab: Find podinfo's limit with k6 and scale it with an autoscaler

## Goal

Find out how much load one podinfo replica can take before its p95 latency crosses 250 ms, then add a HorizontalPodAutoscaler and show that the service keeps p95 under 250 ms at a load that broke a single replica. You finish with a short capacity plan that includes headroom.

## Where and cost

- **Where:** your `platform-lab` Codespace with the kind cluster and podinfo.
- **Time:** about 35 minutes.
- **Cost:** free within your monthly Codespaces hours. Stop the Codespace when you finish.

## Before you start

Continue in your `platform-lab` Codespace. Make sure the cluster and podinfo are running, and that you have `load/traffic.js` from the Prometheus lab:

```bash
bash scripts/cluster.sh
kubectl get pods -n demo
ls load/traffic.js
```

If you reset the cluster since the last lab, run `bash scripts/rebuild.sh` first.

In this lab k6 runs **inside the cluster**, as a short-lived pod that calls podinfo's Service. A port-forward always sends traffic to one pod, so it can't show what happens when the autoscaler adds pods.

## Install metrics-server

The autoscaler needs CPU measurements, which come from metrics-server. On kind, the kubelets use self-signed certificates, so metrics-server needs the `--kubelet-insecure-tls` flag. Use it only on lab clusters like this one.

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl patch deployment metrics-server -n kube-system --type=json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
kubectl rollout status deployment metrics-server -n kube-system
```

Wait about a minute, then check:

```bash
kubectl top pods -n demo
```

You see CPU in millicores (`m`) and memory for each podinfo pod. If it says `metrics not available yet`, wait another minute.

## Give podinfo a CPU budget

1. Open `apps/podinfo/podinfo.yaml` in the editor.
2. Change the `resources` block of the podinfo container to:

```yaml
          resources:
            requests:
              cpu: 10m
              memory: 64Mi
            limits:
              cpu: 20m
              memory: 128Mi
```

3. Apply it and scale to a single replica for the first test:

```bash
kubectl apply -f apps/podinfo/podinfo.yaml
kubectl scale deployment podinfo -n demo --replicas=1
kubectl rollout status deployment podinfo -n demo
```

The CPU limit of 20m (a fiftieth of a core) makes the limit easy to reach in a Codespace: podinfo is so light that with much more CPU it stays fast at every rate this test can send. Real services get much more.

## Find the limit of one replica

The load tests call podinfo's `/api/info` endpoint (`-e TARGET=/api/info`) instead of the home page. Its requests carry the path label `api_info`, which your SLI queries leave out, so a load test doesn't flood the SLO data with thousands of easy, successful requests. That matters for the next lab, where the burn-rate alert has to notice errors.

Run a series of one-minute tests at rising request rates. Each line runs k6 in a pod, feeds it the script on standard input, and deletes the pod when it finishes:

```bash
for rate in 50 100 200 400; do
  echo "=== $rate requests per second"
  kubectl run k6 -n demo --rm -i --restart=Never --quiet --image=grafana/k6 -- \
    run --quiet -e BASE_URL=http://podinfo.demo:9898 -e TARGET=/api/info -e RATE=$rate -e DURATION=1m - < load/traffic.js \
    | grep -E "http_req_duration|http_req_failed|dropped_iterations"
done
```

While it runs, watch CPU in a second terminal with `kubectl top pods -n demo` (repeat it every 20 seconds or so).

For each rate, note the `p(95)` value from the `http_req_duration` line. As the rate rises, CPU hits the 20m limit, Kubernetes throttles the container, and requests start to queue. At some rate p95 jumps above 250 ms, and `dropped_iterations` may appear: k6 couldn't keep up the rate because responses were too slow.

Write down the highest rate that kept p95 under 250 ms. That is your **per-pod limit**. If even 400 stays fast, add 800 to the list and run again; if 50 is already slow, try 25.

Create `capacity/podinfo.md` with a small table:

```markdown
| Requests per second | p95 (one replica) | Errors |
|---|---|---|
| 50 | ... | ... |
| 100 | ... | ... |
```

## Add an autoscaler

Create `apps/podinfo/hpa.yaml`:

```bash
cat > apps/podinfo/hpa.yaml <<'EOT'
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: podinfo
  namespace: demo
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: podinfo
  minReplicas: 2
  maxReplicas: 6
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 60
EOT
kubectl apply -f apps/podinfo/hpa.yaml
```

The autoscaler compares each pod's CPU use with its **request** (10m), so it adds pods when the average pod uses more than 6m. It keeps between 2 and 6 replicas.

In a second terminal, watch it:

```bash
kubectl get hpa -n demo -w
```

## Run the test again

Pick the first rate that broke one replica (the one where p95 went over 250 ms). Replace `400` below with that rate. First, a four-minute warm-up so the autoscaler has time to react, then a one-minute measured run at the same rate:

```bash
RATE=400
kubectl run k6 -n demo --rm -i --restart=Never --quiet --image=grafana/k6 -- \
  run --quiet -e BASE_URL=http://podinfo.demo:9898 -e TARGET=/api/info -e RATE=$RATE -e DURATION=4m - < load/traffic.js \
  | grep -E "http_req_duration|dropped_iterations"
kubectl run k6 -n demo --rm -i --restart=Never --quiet --image=grafana/k6 -- \
  run --quiet -e BASE_URL=http://podinfo.demo:9898 -e TARGET=/api/info -e RATE=$RATE -e DURATION=1m - < load/traffic.js \
  | grep -E "http_req_duration|dropped_iterations"
```

In the watch terminal, `REPLICAS` grows above 2 within a minute or two as `TARGETS` (shown as `cpu: <use>%/60%`) goes over 60%. During the warm-up p95 may still be high: scaling takes time, because new pods must be scheduled, start and pass their readiness probe. In the measured run, with more replicas sharing the load, p95 should be back under 250 ms.

After the test, the autoscaler waits about five minutes before it scales back down, to avoid flapping.

## Add to the rebuild script

So that `scripts/rebuild.sh` also restores this lab's work:

```bash
cat >> scripts/rebuild.sh <<'EOT'
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl patch deployment metrics-server -n kube-system --type=json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
kubectl apply -f apps/podinfo/hpa.yaml
EOT
```

## Write the capacity plan

Add a paragraph to `capacity/podinfo.md`, for example:

```markdown
One podinfo pod (20m CPU) serves about N requests per second with p95 under 250 ms.
We plan for a peak of P requests per second. At 70% of the per-pod limit that needs
X pods, plus one spare (N+1), so the autoscaler minimum is X+1 and the maximum is 6.
Scaling takes about a minute, so for known launches we raise the minimum in advance.
```

Fill in N from your table, choose a peak P, and work out X. Commit:

```bash
git add . && git commit -m "podinfo capacity test and autoscaler" && git push
```

## Check your work

- The second run kept p95 under 250 ms at a rate that pushed one replica over 250 ms.
- `kubectl get hpa -n demo` showed `REPLICAS` above 2 during the test.
- `capacity/podinfo.md` has the table and a capacity plan with headroom.

## Clean up

Keep the autoscaler, metrics-server and podinfo: later labs run on the same cluster. If a k6 pod was left behind after an interrupted run, delete it with `kubectl delete pod k6 -n demo`. Stop the Codespace when you take a break. `bash scripts/reset.sh` deletes the kind cluster and everything the labs made.
