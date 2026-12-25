# Lab: CI to GitOps: GitHub Actions builds an image and updates the dev overlay

**Goal.** Connect CI to GitOps. A GitHub Actions workflow builds a small web app's container image, pushes it to GitHub Container Registry (GHCR) tagged with the commit SHA, and then commits the new tag into the dev overlay. Argo CD sees that commit and deploys it. CI never touches the cluster; it only writes to Git.

**Where and cost.** Your `gitops-lab` Codespace, kind cluster and Argo CD, plus GitHub Actions and GHCR on your public repository. Actions minutes and GHCR storage are free for public repositories. No cloud cost. Time: about 35 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app list
```

`podinfo-dev`, `podinfo-staging` and `podinfo-prod` should be listed. Make sure the `protect-main` ruleset from the previous lab is **Disabled** (**Settings > Rules > Rulesets**), because the workflow pushes to `main`. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. The flow

1. You change the web page under `src/web/` and push.
2. The workflow builds `ghcr.io/<you>/gitops-lab-web:<commit SHA>` and pushes it.
3. The workflow runs `kustomize edit set image` in `apps/web/overlays/dev` and pushes that change as a bot commit.
4. Argo CD's `web-dev` application sees the new commit and rolls out the new image.

Tagging with the commit SHA means every image points back to exactly one commit, and no tag is ever overwritten.

## 2. Add the web app

A static page served by nginx:

```bash
mkdir -p src/web

cat > src/web/index.html <<'EOF'
<!doctype html>
<html lang="en">
  <head><meta charset="utf-8"><title>gitops-lab web</title></head>
  <body style="font-family: sans-serif; text-align: center; margin-top: 4rem;">
    <h1>gitops-lab web</h1>
    <p>Version 1: built by GitHub Actions, deployed by Argo CD.</p>
  </body>
</html>
EOF

cat > src/web/Dockerfile <<'EOF'
FROM nginx:1.30-alpine
COPY index.html /usr/share/nginx/html/index.html
EOF
```

## 3. Describe it for Kubernetes

A base with a placeholder image name, `web`, and a dev overlay. The overlay has no image yet; CI fills it in.

```bash
mkdir -p apps/web/base apps/web/overlays/dev

cat > apps/web/base/kustomization.yaml <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - deployment.yaml
  - service.yaml
EOF

cat > apps/web/base/deployment.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  labels:
    app: web
spec:
  replicas: 1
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
          image: web
          ports:
            - name: http
              containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: 80
          resources:
            requests:
              cpu: 10m
              memory: 16Mi
            limits:
              memory: 64Mi
EOF

cat > apps/web/base/service.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata:
  name: web
  labels:
    app: web
spec:
  selector:
    app: web
  ports:
    - name: http
      port: 80
      targetPort: 80
EOF

cat > apps/web/overlays/dev/kustomization.yaml <<'EOF'
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base
labels:
  - pairs:
      env: dev
EOF
```

## 4. Write the workflow

```bash
mkdir -p .github/workflows
cat > .github/workflows/build.yml <<'EOF'
name: build-web

on:
  push:
    branches: [main]
    paths: ["src/web/**"]
  workflow_dispatch:

permissions:
  contents: write   # push the overlay change
  packages: write   # push the image to GHCR

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6

      - name: Set the image name (GHCR needs lower case)
        run: echo "IMAGE=ghcr.io/${GITHUB_REPOSITORY_OWNER,,}/gitops-lab-web" >> "$GITHUB_ENV"

      - name: Log in to GitHub Container Registry
        run: echo "${{ secrets.GITHUB_TOKEN }}" | docker login ghcr.io -u "${{ github.actor }}" --password-stdin

      - name: Build and push the image
        run: |
          docker build \
            --label "org.opencontainers.image.source=https://github.com/${GITHUB_REPOSITORY}" \
            -t "$IMAGE:${GITHUB_SHA}" src/web
          docker push "$IMAGE:${GITHUB_SHA}"

      - name: Point the dev overlay at the new image
        run: |
          cd apps/web/overlays/dev
          kustomize edit set image "web=$IMAGE:${GITHUB_SHA}"
          cd "$GITHUB_WORKSPACE"
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add apps/web/overlays/dev/kustomization.yaml
          git commit -m "web: deploy ${GITHUB_SHA::7} to dev"
          git pull --rebase
          git push
EOF
```

What each part does:

- **`paths: ["src/web/**"]`** runs the workflow only when the app's source changes. The bot's own commit only touches `apps/web/overlays/dev`, so it can't trigger the workflow again. (Pushes made with `GITHUB_TOKEN` don't start new workflow runs anyway; the path filter makes the intent explicit and also skips runs when you edit other files.)
- **`permissions`** gives the job's `GITHUB_TOKEN` just what it needs: write access to the repository contents and to packages.
- The login uses that short-lived token: there's no password or personal token to store.
- The `org.opencontainers.image.source` label links the image to your repository on GitHub.
- **`kustomize edit set image`** (Kustomize is preinstalled on GitHub's Ubuntu runners) writes an `images` entry that replaces the placeholder `web` with the full name and the SHA tag.
- `git pull --rebase` before the push avoids a failure if someone pushed in the meantime.

Commit and push everything:

```bash
git add src .github apps/web
git commit -m "Add the web app, its manifests and the build workflow"
git push
```

## 5. Watch the first run

1. On GitHub, open your repository's **Actions** tab. A run of **build-web** has started from your commit.
2. Click it, then the **build** job, and watch the steps go green. The whole run takes about a minute.
3. The last step's log ends with a push to `main`.

Pull the bot's commit into the Codespace:

```bash
git pull
git log --oneline -3
cat apps/web/overlays/dev/kustomization.yaml
```

The newest commit is `web: deploy <short SHA> to dev` by `github-actions[bot]`, and the overlay now has:

```yaml
images:
- name: web
  newName: ghcr.io/<you>/gitops-lab-web
  newTag: <full commit SHA>
```

## 6. Make the image public

A new GHCR package starts private, and your kind cluster has no credentials to pull it. The web page holds nothing secret, so make it public:

1. On GitHub, click your profile picture, then **Your profile > Packages**, and open **gitops-lab-web**. (It's also linked from your repository's home page, under **Packages**.)
2. Click **Package settings**.
3. Under **Danger Zone**, click **Change visibility**, choose **Public**, type the package name to confirm, and click **I understand the consequences, change package visibility**.

If it's already public, there's nothing to do. For a private image, you'd instead give the cluster an image pull secret.

## 7. Add the web-dev application

```bash
cat > argocd/web-dev.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: web-dev
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/${GITHUB_USER}/gitops-lab.git
    targetRevision: main
    path: apps/web/overlays/dev
  destination:
    server: https://kubernetes.default.svc
    namespace: web-dev
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
EOF
git add argocd/web-dev.yaml
git commit -m "Add the web-dev application"
git push
kubectl apply -f argocd/web-dev.yaml
sleep 30
argocd app get web-dev | grep -E "Sync Status|Health Status"
```

Pushing `argocd/web-dev.yaml` doesn't start the workflow, thanks to the path filter. The app is `Synced` and `Healthy`. Look at the page:

```bash
kubectl -n web-dev port-forward svc/web 9898:80 > /tmp/web-pf.log 2>&1 &
sleep 2
curl -s localhost:9898 | grep "<p>"
```

It prints `Version 1: built by GitHub Actions, deployed by Argo CD.` Leave the port-forward running.

## 8. Change the page and push

```bash
sed -i 's/Version 1: built/Version 2: built/' src/web/index.html
git commit -am "web: version 2"
git push
```

Now watch the whole chain:

1. In the **Actions** tab, a new **build-web** run starts. Wait for it to finish.
2. Back in the Codespace, ask Argo CD to look at Git now instead of waiting for its next poll:

```bash
git pull
argocd app get web-dev --refresh > /dev/null
sleep 20
kubectl -n web-dev get deployment web -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
git log -2 --format='%H %s'
```

The image tag equals the full SHA on the `web: version 2` line; the line above it is the bot's commit. Check the page; the old port-forward ended when its pod was replaced, so start a new one:

```bash
pkill -f 'port-forward svc/web'
kubectl -n web-dev port-forward svc/web 9898:80 > /tmp/web-pf.log 2>&1 &
sleep 2
curl -s localhost:9898 | grep "<p>"
pkill -f 'port-forward svc/web'
```

It says `Version 2`. In the Argo CD UI, **web-dev**'s history shows a new sync whose revision is the bot's commit.

On GitHub, open **Packages > gitops-lab-web**: it lists two versions, each tagged with a full commit SHA.

## Check your work

- The **build-web** workflow runs succeeded.
- GHCR shows `gitops-lab-web` with versions tagged with commit SHAs.
- `apps/web/overlays/dev/kustomization.yaml` holds the latest tag, changed by a `github-actions[bot]` commit.
- `web-dev` is `Synced` and `Healthy`, its pods run that tag, and the page says `Version 2`.

## Clean up

Keep `web-dev`, the workflow and the package for the Image Updater lab. Keep the kind cluster and Argo CD. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
