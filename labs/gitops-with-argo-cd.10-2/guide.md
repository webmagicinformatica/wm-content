# Lab: Blue-green with an AnalysisTemplate that blocks a bad release

**Goal.** Switch the `web` Rollout from canary to **blue-green**: the new version starts next to the old one behind a **preview** Service, an automatic check tests it, and users only move when you promote it. You write the check as an **AnalysisTemplate** that runs curl three times against the preview Service, release a good version and watch it pass, then release a bad one and watch the analysis stop it before any user sees it.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster, Argo CD and Argo Rollouts from the previous lab. No cloud account and no cost. Time: about 35 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app get rollouts-demo | grep -E "Sync Status|Health Status"
kubectl argo rollouts get rollout web -n rollouts-demo | head -8
```

`rollouts-demo` should be `Synced` and `Healthy`, running `argoproj/rollouts-demo:yellow (stable)`. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`. If `kubectl argo rollouts` isn't found, run `bash scripts/install-tools.sh` again.

## 1. How this release will work

| Moment | Active Service `web` (users) | Preview Service `web-preview` | What happens |
|---|---|---|---|
| Before | yellow pods | yellow pods | Normal running |
| New version pushed | yellow pods | new pods | New ReplicaSet starts at full size; nobody uses it yet |
| Pre-promotion analysis | yellow pods | new pods | Jobs curl `web-preview` three times |
| Analysis passed | yellow pods | new pods | Rollout waits for you (`autoPromotionEnabled: false`) |
| Promoted | new pods | new pods | The active Service switches in one step; old pods scale down 30 s later |
| Analysis failed | yellow pods | yellow pods | Rollout aborts; new pods scale down; users never noticed |

Argo Rollouts does the switching by editing each Service's selector: it adds the label `rollouts-pod-template-hash` with the hash of the ReplicaSet the Service should point at.

## 2. Add the preview Service

Replace `service.yaml` with two Services:

```bash
cat > apps/rollouts-demo/service.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
  ports:
    - name: http
      port: 80
      targetPort: 8080
---
apiVersion: v1
kind: Service
metadata:
  name: web-preview
spec:
  selector:
    app: web
  ports:
    - name: http
      port: 80
      targetPort: 8080
EOF
```

Both selectors look the same in Git. The Rollout controller adds the ReplicaSet hash to each one in the cluster. Argo CD doesn't treat that as drift, because it only compares the fields your manifest sets.

## 3. Write the AnalysisTemplate

An **AnalysisTemplate** describes a check. Each **metric** has a **provider** that produces a measurement. The **job** provider runs a Kubernetes Job: if the Job succeeds, the measurement succeeds; if it fails, the measurement fails. This one curls the preview Service's `/color` endpoint, the endpoint the demo page calls to ask each version for its colour:

```bash
cat > apps/rollouts-demo/analysis.yaml <<'EOF'
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata:
  name: preview-smoke-test
spec:
  args:
    - name: service
  metrics:
    - name: http-check
      initialDelay: 15s
      count: 3
      interval: 10s
      failureLimit: 0
      provider:
        job:
          spec:
            backoffLimit: 0
            template:
              spec:
                restartPolicy: Never
                containers:
                  - name: curl
                    image: curlimages/curl:8.17.0
                    args: ["-fsS", "--max-time", "5", "http://{{args.service}}/color"]
EOF
```

- `args` declares an input, `service`, that the Rollout fills in. `{{args.service}}` is Argo Rollouts' own placeholder syntax.
- `initialDelay: 15s` waits a little before the first measurement. When the analysis starts, the controller has only just pointed `web-preview` at the new pods, and the cluster needs a moment to route the Service to them; without the delay, the first curl can fail to connect even for a good version.
- `count: 3` and `interval: 10s` take three measurements, ten seconds apart: three Jobs, three curls.
- `failureLimit: 0` means a single failed measurement fails the whole analysis.
- `curl -f` exits with an error on any HTTP status of 400 or above, so a `500` fails the Job. `backoffLimit: 0` stops Kubernetes from retrying a failed Job.

Add it to the kustomization:

```bash
cat > apps/rollouts-demo/kustomization.yaml <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - rollout.yaml
  - service.yaml
  - analysis.yaml
EOF
```

## 4. Convert the Rollout to blue-green

Replace `rollout.yaml`. The pod template is unchanged (still yellow); only `strategy` is different:

```bash
cat > apps/rollouts-demo/rollout.yaml <<'EOF'
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: web
spec:
  replicas: 5
  revisionHistoryLimit: 3
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: web
          image: argoproj/rollouts-demo:yellow
          ports:
            - name: http
              containerPort: 8080
          readinessProbe:
            httpGet:
              path: /
              port: 8080
          resources:
            requests:
              cpu: 5m
              memory: 16Mi
  strategy:
    blueGreen:
      activeService: web
      previewService: web-preview
      autoPromotionEnabled: false
      prePromotionAnalysis:
        templates:
          - templateName: preview-smoke-test
        args:
          - name: service
            value: web-preview
      scaleDownDelaySeconds: 30
EOF
```

- `activeService` is what users reach; `previewService` reaches the new version before promotion.
- `autoPromotionEnabled: false` makes the Rollout pause before switching, even when the analysis passes. A person (or a pipeline) promotes.
- `prePromotionAnalysis` runs the template against the preview, passing `web-preview` as the `service` argument. If it fails, the Rollout aborts.
- `scaleDownDelaySeconds: 30` keeps the old pods for 30 seconds after the switch, so a quick rollback is instant and requests in flight can finish.

Notice the readiness probe checks `/`, the static page, not `/color`. Readiness says "this pod is up"; the analysis says "this version behaves". Keeping them separate lets a misbehaving version start, so the analysis can catch it.

```bash
git add apps/rollouts-demo
git commit -m "rollouts-demo: blue-green with a pre-promotion analysis"
git push
argocd app get rollouts-demo --refresh > /dev/null
sleep 20
argocd app get rollouts-demo | grep -E "Sync Status|Health Status"
kubectl argo rollouts get rollout web -n rollouts-demo | head -8
kubectl -n rollouts-demo get svc web web-preview -o custom-columns=NAME:.metadata.name,SELECTOR:.spec.selector
```

The app is `Synced` and `Healthy`. The plugin shows **Strategy** `BlueGreen` and `yellow (stable, active)`. Both Services' selectors now include `rollouts-pod-template-hash` with the same hash: with no release in progress, preview and active point at the same pods.

## 5. Release a good version: green

In a second terminal, keep a view open:

```bash
kubectl argo rollouts get rollout web -n rollouts-demo --watch
```

In the first terminal, release green:

```bash
sed -i 's/rollouts-demo:yellow/rollouts-demo:green/' apps/rollouts-demo/rollout.yaml
git commit -am "rollouts-demo: release green"
git push
argocd app get rollouts-demo --refresh > /dev/null
```

In the watch view:

1. A new ReplicaSet starts five pods, marked `preview`. The active one is still yellow.
2. When they're ready, an **AnalysisRun** called `web-<hash>-<revision>-pre` appears under the new revision. After the 15-second delay, Jobs named `...http-check.1`, `.2`, `.3` run ten seconds apart, each turning `✔ Successful`.
3. The AnalysisRun shows `✔ Successful`, and the Rollout shows **Status** `॥ Paused` with **Message** `BlueGreenPause`: the check passed and it is waiting for you.

Press **Ctrl+C** in the watch terminal when you see that. Check from the first terminal:

```bash
kubectl -n rollouts-demo get analysisrun
argocd app get rollouts-demo | grep -E "Sync Status|Health Status"
kubectl get --raw /api/v1/namespaces/rollouts-demo/services/web:80/proxy/color; echo
kubectl get --raw /api/v1/namespaces/rollouts-demo/services/web-preview:80/proxy/color; echo
```

- The AnalysisRun's **STATUS** is `Successful`.
- Argo CD shows the app `Synced` and `Suspended`. In the UI, the AnalysisRun and its three Jobs appear in the tree under the Rollout.
- `kubectl get --raw .../proxy/color` asks the API server to forward one request to a Service, with no port-forward needed. The active Service answers `"yellow"` and the preview answers `"green"`.

Promote. In the Argo CD UI, open the `web` Rollout's menu and choose the action **resume**, or from the CLI:

```bash
kubectl argo rollouts promote web -n rollouts-demo
sleep 10
kubectl argo rollouts get rollout web -n rollouts-demo | head -8
kubectl -n rollouts-demo get svc web -o jsonpath='{.spec.selector}{"\n"}'
kubectl get --raw /api/v1/namespaces/rollouts-demo/services/web:80/proxy/color; echo
```

The Rollout is `✔ Healthy` with `green (stable, active)`. The active Service's selector now has the green ReplicaSet's hash, and it answers `"green"`. Thirty seconds later the yellow pods scale down. The app in Argo CD is `Healthy`.

## 6. Release a bad version

The image tag `bad-red` is a red version built to answer most `/color` requests with HTTP `500`. Release it:

```bash
sed -i 's/rollouts-demo:green/rollouts-demo:bad-red/' apps/rollouts-demo/rollout.yaml
git commit -am "rollouts-demo: release bad-red"
git push
argocd app get rollouts-demo --refresh > /dev/null
sleep 75
kubectl argo rollouts get rollout web -n rollouts-demo
```

Five red pods start and pass their readiness probe, since `/` still works. Then the first analysis Job curls `/color`, gets a `500`, and fails. With `failureLimit: 0` that is enough:

- The AnalysisRun shows `✖ Failed` with one failed Job.
- The Rollout shows **Status** `✖ Degraded` and a message like `RolloutAborted: Rollout aborted update to revision ...: Blue/green pre-promotion analysis phase error/failed: Metric "http-check" assessed Failed due to failed (1) > failureLimit (0)`.
- The red ReplicaSet scales down, and `green (stable, active)` keeps serving.

Confirm that users never moved:

```bash
kubectl -n rollouts-demo get analysisrun
kubectl -n rollouts-demo get svc web -o jsonpath='{.spec.selector}{"\n"}'
kubectl get --raw /api/v1/namespaces/rollouts-demo/services/web:80/proxy/color; echo
argocd app get rollouts-demo | grep -E "Sync Status|Health Status"
```

Two AnalysisRuns are listed: the green one `Successful`, the red one `Failed`. The active selector has the same green hash as before, and the Service still answers `"green"`. Argo CD shows the app `Synced` and `Degraded`: Git asks for `bad-red`, and the Rollout refused it.

## 7. Put Git back in line

Revert the bad release:

```bash
git revert --no-edit HEAD
git push
argocd app get rollouts-demo --refresh > /dev/null
sleep 20
kubectl argo rollouts get rollout web -n rollouts-demo | head -8
argocd app get rollouts-demo | grep -E "Sync Status|Health Status"
```

Git now asks for green, which is already the stable version, so the Rollout returns to `✔ Healthy` without starting new pods, and the app is `Synced` and `Healthy`.

## Check your work

- `kubectl -n rollouts-demo get analysisrun` shows one `Successful` run (green) and one `Failed` run (bad-red).
- After the green promotion, the active Service `web` answered `"green"` and its selector had the green ReplicaSet's hash.
- The bad-red release was aborted by the analysis, and the active Service kept the green hash and kept answering `"green"`.
- After the revert, `rollouts-demo` is `Synced` and `Healthy`.

## Clean up

Leaving the analysis in the Rollout is fine, and so is removing it (delete the `prePromotionAnalysis` block and `analysis.yaml`, then commit); the next labs don't depend on it. Old AnalysisRuns are kept for reference and cleaned up by the Rollout over time. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
