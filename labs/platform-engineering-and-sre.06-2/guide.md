# Lab: A chaos experiment with Chaos Mesh

## Goal

Run two small, controlled chaos experiments against podinfo and test a hypothesis for each: one that keeps killing podinfo pods, and one that adds 300 ms of network latency to one pod. You'll write an experiment card first, watch the SLIs in Prometheus while each fault runs, and record whether each hypothesis held and one improvement.

## Where and cost

- **Where:** your `platform-lab` Codespace with the kind cluster, Prometheus, the SLO rules and podinfo.
- **Time:** about 35 minutes.
- **Cost:** free within your monthly Codespaces hours. Stop the Codespace when you finish.

## Before you start

Continue in your `platform-lab` Codespace. Check that everything is running, and start the Prometheus port-forward in its own terminal:

```bash
bash scripts/cluster.sh
kubectl get pods -n demo
kubectl get pods -n monitoring
```

If you reset the cluster, run `bash scripts/rebuild.sh` first.

```bash
kubectl port-forward -n monitoring svc/kps-prometheus 9090:9090
```

Open the Prometheus UI from the **PORTS** tab (port 9090). Traffic in this lab comes from k6 running inside the cluster, because a port-forward to podinfo would break each time a pod is killed.

## Install Chaos Mesh

Chaos Mesh is a CNCF project that injects faults into Kubernetes workloads using custom resources. kind nodes use the containerd runtime, so tell Chaos Mesh where its socket is:

```bash
helm repo add chaos-mesh https://charts.chaos-mesh.org
helm repo update
helm install chaos-mesh chaos-mesh/chaos-mesh \
  --namespace chaos-mesh --create-namespace \
  --set chaosDaemon.runtime=containerd \
  --set chaosDaemon.socketPath=/run/containerd/containerd.sock \
  --set dashboard.create=false \
  --set controllerManager.replicaCount=1 \
  --set dnsServer.create=false \
  --wait --timeout 10m
kubectl get pods -n chaos-mesh
```

You see a `chaos-controller-manager` pod and one `chaos-daemon` pod per worker node, all `Running`. The extra settings keep the install small for a Codespace: one controller instead of three, no Chaos Mesh dashboard (this lab uses resources and Prometheus), and no DNS fault server (this lab doesn't inject DNS faults).

## Write the experiment card

Create `chaos/experiment-card.md` before you inject anything:

```bash
mkdir -p chaos
cat > chaos/experiment-card.md <<'EOT'
# Chaos experiments: podinfo

## Steady state
- Availability SLI (`1 - slo:sli_error:ratio_rate5m{sloth_service="podinfo"}`) at 1, above the 0.995 target.
- For quick checks during a fault, the 1-minute availability SLI query from the Prometheus lab.
- Latency SLI (share of requests under 250 ms, 1m window) close to 1.
- k6 at 20 requests per second with `http_req_failed` at 0%.

## Experiment 1: pod kill
- Hypothesis: if one podinfo pod is killed every 30 seconds for 3 minutes, availability stays above 99.5%
  and the page alert doesn't fire.
- Blast radius: one pod at a time, namespace `demo` only, lab cluster.
- Duration: 3 minutes.
- Abort: pause the Schedule if the 1-minute availability SLI in Prometheus falls below 0.95.
- Result:

## Experiment 2: network latency
- Hypothesis: if one of the podinfo pods gets 300 ms of extra latency for 3 minutes, the latency SLI
  drops by about the share of traffic that pod serves, and the availability alert doesn't fire.
- Blast radius: one pod, namespace `demo` only.
- Duration: 3 minutes (set in the resource).
- Abort: delete the NetworkChaos resource if the 1-minute availability SLI falls below 0.95.
- Result:

## Improvement
EOT
```

Each experiment gets its own k6 run, so each k6 summary belongs to one fault. Check the steady state first, with two minutes of traffic:

```bash
kubectl run k6 -n demo --rm -i --restart=Never --quiet --image=grafana/k6 -- \
  run --quiet -e BASE_URL=http://podinfo.demo:9898 -e DURATION=2m - < load/traffic.js
```

While it runs, run the availability and latency SLI queries on the Prometheus **Query** page. Both should be at or near `1`, and k6's summary at the end shows `http_req_failed` at `0.00%`.

## Experiment 1: kill a pod every 30 seconds

Start four minutes of traffic in one terminal:

```bash
kubectl run k6 -n demo --rm -i --restart=Never --quiet --image=grafana/k6 -- \
  run --quiet -e BASE_URL=http://podinfo.demo:9898 -e DURATION=4m - < load/traffic.js
```

In another terminal, apply a **Schedule**. It creates a new PodChaos experiment on a timetable, and each one kills one podinfo pod:

```bash
cat > chaos/pod-kill.yaml <<'EOT'
apiVersion: chaos-mesh.org/v1alpha1
kind: Schedule
metadata:
  name: kill-podinfo
  namespace: demo
spec:
  schedule: "@every 30s"
  type: PodChaos
  historyLimit: 3
  concurrencyPolicy: Forbid
  podChaos:
    action: pod-kill
    mode: one
    selector:
      namespaces:
        - demo
      labelSelectors:
        app.kubernetes.io/name: podinfo
EOT
kubectl apply -f chaos/pod-kill.yaml
```

Watch the pods in another terminal with `kubectl get pods -n demo -w`. Every 30 seconds one podinfo pod is terminated and the Deployment creates a replacement, which joins the Service once its readiness probe passes.

Every minute, re-run the 1-minute availability SLI query. If it falls below 0.95, abort at once (next command). After **3 minutes**, stop the experiment the same way, by pausing the Schedule. Pausing stops new pod kills and keeps the PodChaos records, so you can read them later:

```bash
kubectl annotate schedule kill-podinfo -n demo experiment.chaos-mesh.org/pause=true
kubectl get schedule,podchaos -n demo
```

You see the Schedule and up to three PodChaos objects it created, one per kill it kept in its history.

Look at the results:

- The availability SLI and the `Alerts` page in Prometheus. Did the SLI stay above 0.995? Did the page alert fire?
- Prometheus only counts requests that podinfo answered. A request in flight when its pod was killed never reaches podinfo's metrics, so the server-side SLI can look perfect while users saw errors. k6 measures from the client side: when its run ends, compare its `http_req_failed` with the SLI.

Write the result under **Experiment 1** in the card.

## Experiment 2: add latency to one pod

Start another four minutes of traffic in one terminal:

```bash
kubectl run k6 -n demo --rm -i --restart=Never --quiet --image=grafana/k6 -- \
  run --quiet -e BASE_URL=http://podinfo.demo:9898 -e DURATION=4m - < load/traffic.js
```

In another terminal, apply a **NetworkChaos** resource. It adds a delay to the network traffic of the selected pod for a fixed duration:

```bash
cat > chaos/latency.yaml <<'EOT'
apiVersion: chaos-mesh.org/v1alpha1
kind: NetworkChaos
metadata:
  name: podinfo-latency
  namespace: demo
spec:
  action: delay
  mode: one
  selector:
    namespaces:
      - demo
    labelSelectors:
      app.kubernetes.io/name: podinfo
  delay:
    latency: "300ms"
    jitter: "0ms"
    correlation: "0"
  duration: "3m"
EOT
kubectl apply -f chaos/latency.yaml
kubectl describe networkchaos podinfo-latency -n demo | tail -20
```

The events at the end show the fault being applied to one pod. Watch the latency SLI on the **Query** page:

```promql
sum(rate(http_request_duration_seconds_bucket{job="podinfo", path=~"root|status|delay", le="0.25"}[1m]))
/ sum(rate(http_request_duration_seconds_count{job="podinfo", path=~"root|status|delay"}[1m]))
```

Note that podinfo measures its own handling time, and the delay is added on the network, so the server-side histogram may barely move. k6's `http_req_duration` p95 at the end of its run, measured from the client, shows the delay clearly. That's another reason to measure SLIs as close to the user as you can. Also check the **Alerts** page: the availability burn-rate rules don't react at all, because slow responses still succeed. Only a latency SLO would catch this.

After three minutes the fault ends by itself. Write the result under **Experiment 2**.

## Record the results

Both experiments are listed:

```bash
kubectl get podchaos,networkchaos -n demo
```

You see up to three `PodChaos` objects created by the Schedule, and `podinfo-latency`. Finish the card:

- For each experiment: did the hypothesis hold? What did the client see compared with the server-side SLI?
- **Improvement:** one specific change, for example "add a PodDisruptionBudget and a third replica", "add a latency SLO with a burn-rate alert" or "measure the SLI at the ingress or with a synthetic probe, not only in the pod".

Commit:

```bash
git add chaos && git commit -m "Chaos experiments with Chaos Mesh" && git push
```

## Check your work

- `kubectl get podchaos,networkchaos -n demo` shows both experiments.
- You looked at the SLIs in Prometheus during each experiment.
- `chaos/experiment-card.md` records the result of both hypotheses and one improvement.

## Clean up

Make sure no fault is still active:

```bash
kubectl delete -f chaos/pod-kill.yaml --ignore-not-found
kubectl delete -f chaos/latency.yaml --ignore-not-found
kubectl delete podchaos --all -n demo
kubectl delete pod k6 -n demo --ignore-not-found
```

Chaos Mesh can stay installed; later labs don't use it, so `helm uninstall chaos-mesh -n chaos-mesh` is fine if you want the resources back. Stop the Codespace when you take a break. `bash scripts/reset.sh` deletes the kind cluster and everything the labs made.
