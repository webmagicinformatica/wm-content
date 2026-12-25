# Lab: A canary Rollout delivered by Argo CD

**Goal.** Install Argo Rollouts through Argo CD and release a small web app as a **canary**: a few pods get the new version first, the release pauses for you to check it, and only then does it continue. You resume the paused release from Argo CD's UI, then start another release, abort it, and fix the app the GitOps way, with a revert commit.

**Where and cost.** Your `gitops-lab` Codespace with the kind cluster and Argo CD. Argo Rollouts and the demo image are public; no cloud account and no cost. Time: about 35 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
```

All apps should be `Synced`. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. Install Argo Rollouts with an Argo CD Application

Argo Rollouts adds a **Rollout** resource, a drop-in replacement for a Deployment with release strategies (canary and blue-green), and a controller that carries them out. The project publishes one install manifest per release. Pin it in a small Kustomize folder, so the version is a line in Git:

```bash
mkdir -p platform/argo-rollouts
cat > platform/argo-rollouts/kustomization.yaml <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: argo-rollouts
resources:
  - https://github.com/argoproj/argo-rollouts/releases/download/v1.11.0/install.yaml
EOF

cat > clusters/gitops-lab/argo-rollouts.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: argo-rollouts
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: platform/argo-rollouts
  destination:
    server: https://kubernetes.default.svc
    namespace: argo-rollouts
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
      - ServerSideApply=true
EOF

kubectl kustomize platform/argo-rollouts | grep -c "^kind:"
```

The render fetches the v1.11.0 manifest and counts its objects: five CRDs (Rollout, AnalysisTemplate, ClusterAnalysisTemplate, AnalysisRun, Experiment), the controller's ServiceAccount, roles and bindings, a ConfigMap, a Secret, a Service and the Deployment. `ServerSideApply=true` is there because the Rollout CRD is too large for client-side apply.

```bash
git add platform/argo-rollouts clusters/gitops-lab/argo-rollouts.yaml
git commit -m "Install Argo Rollouts v1.11.0 with Argo CD"
git push
argocd app get root --refresh > /dev/null
sleep 60
argocd app get argo-rollouts | grep -E "Sync Status|Health Status"
kubectl -n argo-rollouts get pods
```

The app is `Synced` and `Healthy`, and one `argo-rollouts-...` pod is `Running`.

## 2. Install the kubectl argo rollouts plugin

The plugin shows a Rollout's steps, ReplicaSets and pods in one view and can promote or abort releases. Add it to the tool installer and run it:

```bash
cat >> scripts/install-tools.sh <<'EOF'
# Added in the Argo Rollouts lab
ROLLOUTS_VERSION=v1.11.0
cd /tmp
curl -fsSLo kubectl-argo-rollouts "https://github.com/argoproj/argo-rollouts/releases/download/${ROLLOUTS_VERSION}/kubectl-argo-rollouts-linux-amd64"
sudo install -m 0755 kubectl-argo-rollouts /usr/local/bin/kubectl-argo-rollouts
rm -f kubectl-argo-rollouts
EOF
bash scripts/install-tools.sh
kubectl argo rollouts version
```

The last command prints `kubectl-argo-rollouts: v1.11.0+...` and build details. kubectl finds the plugin because its file name starts with `kubectl-`.

## 3. Write the Rollout

The web app gets a Rollout version that you can watch change colour. The `argoproj/rollouts-demo` image serves a page that keeps asking the app for its colour; each image tag answers with one colour (`blue`, `yellow`, `green`, `orange` and others), so you can see which version answers.

```bash
mkdir -p apps/rollouts-demo
cat > apps/rollouts-demo/kustomization.yaml <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - rollout.yaml
  - service.yaml
EOF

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
EOF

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
          image: argoproj/rollouts-demo:blue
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
    canary:
      steps:
        - setWeight: 20
        - pause: {}
        - setWeight: 50
        - pause: {duration: 30s}
        - setWeight: 100
EOF
```

The `template` is exactly what a Deployment would have. The difference is `strategy.canary.steps`:

1. `setWeight: 20`: move 20% of the app to the new version. Without a service mesh or ingress controller, Argo Rollouts does this with pod counts: 1 new pod out of 5.
2. `pause: {}`: stop **indefinitely**, until someone resumes the Rollout.
3. `setWeight: 50`: half the pods run the new version.
4. `pause: {duration: 30s}`: wait 30 seconds, then continue by itself.
5. `setWeight: 100`: all pods run the new version, and it becomes the new stable version.

The first time a Rollout is created there is nothing to compare with, so it skips the steps and starts all pods directly.

Give it its own Application and namespace:

```bash
cat > clusters/gitops-lab/rollouts-demo.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: rollouts-demo
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/rollouts-demo
  destination:
    server: https://kubernetes.default.svc
    namespace: rollouts-demo
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
EOF

git add apps/rollouts-demo clusters/gitops-lab/rollouts-demo.yaml
git commit -m "Add the rollouts-demo app with a canary Rollout"
git push
argocd app get root --refresh > /dev/null
sleep 60
argocd app get rollouts-demo | grep -E "Sync Status|Health Status"
kubectl argo rollouts get rollout web -n rollouts-demo
```

The app is `Synced` and `Healthy`. The plugin shows **Status** `✔ Healthy`, **Strategy** `Canary`, **Step** `5/5`, the image `argoproj/rollouts-demo:blue (stable)` and five running pods under one ReplicaSet marked `stable`.

Open the demo page in a second terminal (**Terminal > New Terminal**):

```bash
kubectl -n rollouts-demo port-forward svc/web 8081:80
```

In the **Ports** tab, open port **8081** in the browser. The page shows a grid filling with blue squares: each square is one answer from the Service. Leave it open.

## 4. Release yellow and watch it pause

Change the image tag in Git:

```bash
sed -i 's/rollouts-demo:blue/rollouts-demo:yellow/' apps/rollouts-demo/rollout.yaml
git commit -am "rollouts-demo: release yellow"
git push
argocd app get rollouts-demo --refresh > /dev/null
kubectl argo rollouts get rollout web -n rollouts-demo --watch
```

Within a few seconds the view changes to **Status** `॥ Paused` with **Message** `CanaryPauseStep`, **Step** `1/5`, **SetWeight** `20`, and two images: `blue (stable)` and `yellow (canary)`. One new pod runs under a second ReplicaSet marked `canary`. On the demo page, about one square in five is now yellow. Press **Ctrl+C** to stop watching.

Now look at Argo CD:

```bash
argocd app get rollouts-demo | grep -E "Sync Status|Health Status"
```

The app is `Synced`, because the Rollout in the cluster matches Git, and its health is `Suspended`. Argo CD has a built-in health check for Rollouts: a Rollout waiting at a pause step is **Suspended**, neither healthy nor broken. In the UI, the **rollouts-demo** tile shows the Suspended status, and in its tree the `web` Rollout has two ReplicaSets.

## 5. Resume from the Argo CD UI

Argo CD knows a set of **resource actions** for Rollouts. List them:

```bash
argocd app actions list rollouts-demo --kind Rollout
```

The table lists `abort`, `pause`, `promote-full`, `restart`, `resume`, `retry` and `skip-current-step`, with **DISABLED** `true` for actions that make no sense right now (`retry`, for example, until a release has been aborted).

Run `resume` from the UI:

1. Open the **rollouts-demo** application.
2. In the resource tree, find the `web` Rollout box and click its menu (the three dots on the box).
3. Choose **resume** from the list of actions, and confirm.

If you can't find the menu, the CLI does the same thing: `argocd app actions run rollouts-demo resume --kind Rollout --resource-name web`.

Watch it continue:

```bash
kubectl argo rollouts get rollout web -n rollouts-demo --watch
```

The Rollout moves to **Step** `3/5`, **SetWeight** `50` and pauses for 30 seconds, then goes to `100`. About a minute after you resumed, it shows **Status** `✔ Healthy`, **Step** `5/5` and `argoproj/rollouts-demo:yellow (stable)`. The blue ReplicaSet is scaled down. Press **Ctrl+C**. The demo page is now all yellow, and the app in Argo CD is `Healthy`.

## 6. Start another release and abort it

Release orange:

```bash
sed -i 's/rollouts-demo:yellow/rollouts-demo:orange/' apps/rollouts-demo/rollout.yaml
git commit -am "rollouts-demo: release orange"
git push
argocd app get rollouts-demo --refresh > /dev/null
sleep 20
kubectl argo rollouts get rollout web -n rollouts-demo
```

It pauses at 20% again, now with `yellow (stable)` and `orange (canary)`. Suppose the orange squares look wrong. Abort, either from the UI (the same menu on the Rollout, action **abort**) or from the CLI:

```bash
argocd app actions run rollouts-demo abort --kind Rollout --resource-name web
sleep 15
kubectl argo rollouts get rollout web -n rollouts-demo
argocd app get rollouts-demo | grep -E "Sync Status|Health Status"
```

- The plugin shows **Status** `✖ Degraded` with **Message** `RolloutAborted: Rollout aborted update to revision ...`, **SetWeight** `0`, and only `yellow (stable)`. The orange ReplicaSet is `ScaledDown`; all five pods are yellow again.
- Argo CD shows the app `Synced` but `Degraded`. Users are back on the stable version, but Git still asks for orange, and the Rollout won't try it again by itself.

The demo page shows only yellow squares again.

## 7. Fix it in Git

The lasting fix is to make Git say what should run. Revert the orange commit:

```bash
git revert --no-edit HEAD
git push
grep "image:" apps/rollouts-demo/rollout.yaml
argocd app get rollouts-demo --refresh > /dev/null
sleep 20
kubectl argo rollouts get rollout web -n rollouts-demo
argocd app get rollouts-demo | grep -E "Sync Status|Health Status"
```

The file says `argoproj/rollouts-demo:yellow` again. Because the desired version is now the stable one, there is nothing to roll out: the Rollout returns to `✔ Healthy` with **Step** `5/5`, and the app is `Synced` and `Healthy`. Stop the port-forward in the second terminal with **Ctrl+C**.

## Check your work

- `kubectl argo rollouts get rollout web -n rollouts-demo` showed the yellow release `Paused` at 20%, Argo CD showed the app `Suspended`, and after you ran **resume** from Argo CD the release reached step `5/5` with `yellow (stable)`.
- The orange release was aborted: the Rollout showed `Degraded` and scaled back to yellow, and Argo CD showed the app `Degraded`.
- After the revert commit, `argocd app get rollouts-demo` shows `Synced` and `Healthy`.

## Clean up

Keep Argo Rollouts, the plugin and the `rollouts-demo` app: the next lab converts the same Rollout to blue-green. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
