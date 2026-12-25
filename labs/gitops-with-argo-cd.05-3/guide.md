# Lab: Argo CD Image Updater: follow new tags automatically

**Goal.** Install Argo CD Image Updater and let it follow new versions of your web image: release `1.0.0`, `1.0.1` and `1.1.0` as image tags, tell Image Updater to take the newest `1.0` patch, and watch it update `web-dev` to `1.0.1` while ignoring `1.1.0`. Then compare its two write-back methods and see why committing to Git is the GitOps choice.

**Where and cost.** Your `gitops-lab` Codespace, kind cluster and Argo CD, with GitHub Actions and GHCR from the previous lab. No cloud cost. Time: about 30 minutes.

**Before you start.**

```bash
cd /workspaces/gitops-lab
git pull
argocd app get web-dev | grep -E "Sync Status|Health Status"
```

`web-dev` should be `Synced` and `Healthy`, and your `gitops-lab-web` package public on GHCR. If `argocd` can't connect, restart the port-forward: `kubectl -n argocd port-forward svc/argocd-server 8080:80 > /tmp/argocd-pf.log 2>&1 &`.

## 1. Install Image Updater

Image Updater is an Argo Labs project with its own releases. Install v1.5.1 into the `argocd` namespace from its pinned manifest:

```bash
kubectl apply -n argocd \
  -f https://raw.githubusercontent.com/argoproj-labs/argocd-image-updater/v1.5.1/config/install.yaml
kubectl -n argocd rollout status deployment argocd-image-updater-controller
```

The output includes `customresourcedefinition.apiextensions.k8s.io/imageupdaters.argocd-image-updater.argoproj.io created` and the controller's Deployment, and the rollout finishes with `successfully rolled out`. Since version 1.0, you configure it with `ImageUpdater` resources:

```bash
kubectl get crd imageupdaters.argocd-image-updater.argoproj.io
```

By default the controller checks the registries every two minutes.

## 2. Build version tags as well as SHA tags

Image Updater's `semver` strategy needs tags like `1.0.1`. Change the workflow so that pushing a Git tag such as `v1.0.1` builds an image tagged `1.0.1`. Builds from `main` keep using the commit SHA and keep updating the overlay; tag builds only push the image.

```bash
cat > .github/workflows/build.yml <<'EOF'
name: build-web

on:
  push:
    branches: [main]
    paths: ["src/web/**"]
    tags: ["v*"]
  workflow_dispatch:

permissions:
  contents: write   # push the overlay change
  packages: write   # push the image to GHCR

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6

      - name: Set the image name and tag
        run: |
          echo "IMAGE=ghcr.io/${GITHUB_REPOSITORY_OWNER,,}/gitops-lab-web" >> "$GITHUB_ENV"
          if [ "$GITHUB_REF_TYPE" = "tag" ]; then
            echo "TAG=${GITHUB_REF_NAME#v}" >> "$GITHUB_ENV"   # v1.0.1 -> 1.0.1
          else
            echo "TAG=${GITHUB_SHA}" >> "$GITHUB_ENV"
          fi

      - name: Log in to GitHub Container Registry
        run: echo "${{ secrets.GITHUB_TOKEN }}" | docker login ghcr.io -u "${{ github.actor }}" --password-stdin

      - name: Build and push the image
        run: |
          docker build \
            --label "org.opencontainers.image.source=https://github.com/${GITHUB_REPOSITORY}" \
            -t "$IMAGE:$TAG" src/web
          docker push "$IMAGE:$TAG"

      - name: Point the dev overlay at the new image
        if: github.ref_type == 'branch'
        run: |
          cd apps/web/overlays/dev
          kustomize edit set image "web=$IMAGE:$TAG"
          cd "$GITHUB_WORKSPACE"
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add apps/web/overlays/dev/kustomization.yaml
          git commit -m "web: deploy ${GITHUB_SHA::7} to dev"
          git pull --rebase
          git push
EOF
git commit -am "build-web: also build version tags"
git push
```

The `paths` filter only applies to branch pushes, so a tag push always runs the workflow. This push changes only the workflow file, so it doesn't start a run.

## 3. Release 1.0.0

```bash
sed -i 's/<p>.*<\/p>/<p>Release 1.0.0<\/p>/' src/web/index.html
git commit -am "web: release 1.0.0"
git push
git tag v1.0.0
git push origin v1.0.0
```

Two runs start in the **Actions** tab: one for the `main` push (SHA tag, overlay update) and one for the tag `v1.0.0` (image `1.0.0` only). When both are green, the package page on GitHub (**Packages > gitops-lab-web**) shows a version tagged `1.0.0`.

## 4. Tell Image Updater what to follow

Create an `ImageUpdater` resource. The image's tag part is the **constraint**: `~1.0` means "the newest 1.0.x".

```bash
mkdir -p platform/image-updater
cat > platform/image-updater/web-dev.yaml <<EOF
apiVersion: argocd-image-updater.argoproj.io/v1alpha1
kind: ImageUpdater
metadata:
  name: web-dev
  namespace: argocd
spec:
  writeBackConfig:
    method: argocd
  applicationRefs:
    - namePattern: "web-dev"
      images:
        - alias: web
          imageName: ghcr.io/${GITHUB_USER,,}/gitops-lab-web:~1.0
          commonUpdateSettings:
            updateStrategy: semver
            allowTags: "regexp:^[0-9]+\\\\.[0-9]+\\\\.[0-9]+\$"
          manifestTargets:
            kustomize:
              name: web
EOF
cat platform/image-updater/web-dev.yaml
```

Check the file: `imageName` shows your user name in lower case, and `allowTags` reads `"regexp:^[0-9]+\\.[0-9]+\\.[0-9]+$"`.

- `applicationRefs.namePattern` selects applications in the same namespace as the ImageUpdater (`argocd`). It can be a pattern such as `web-*`.
- `alias` is a short name for the image; `imageName` is what to look for in the registry.
- `manifestTargets.kustomize.name: web` says which entry of the overlay's `images` list to override. Your overlay calls the image `web` (with `newName` pointing at GHCR), so the override must use that name. Without it, Image Updater would write its override under the full GHCR name, which matches no entry, and the Deployment would stay on CI's SHA tag.
- `updateStrategy: semver` (the default) picks the highest version allowed by the constraint.
- `allowTags` only lets tags like `1.0.1` through, so the SHA tags are never candidates.
- `method: argocd` stores the change in the Application resource in the cluster, like `argocd app set --kustomize-image`. You'll come back to that choice in step 7.

Apply it and commit it. From now on, `git pull --rebase` comes before every push: each push that changes `src/web` makes CI commit the new SHA tag to `main`, so your copy falls behind and Git would otherwise reject the push.

```bash
kubectl apply -f platform/image-updater/web-dev.yaml
git add platform/image-updater
git commit -m "Image Updater: follow 1.0.x for web-dev"
git pull --rebase
git push
```

Within two minutes, Image Updater checks the registry. Look at its status:

```bash
sleep 120
kubectl -n argocd get imageupdater web-dev
kubectl -n argocd get application web-dev -o jsonpath='{.spec.source.kustomize.images}{"\n"}'
```

The ImageUpdater's **READY** column is `True`, and the Application now carries an image override like `web=ghcr.io/<you>/gitops-lab-web:1.0.0`: the newest tag that matches `~1.0`. Argo CD rolls `web-dev` out with it.

## 5. Release 1.0.1 and watch it arrive

```bash
sed -i 's/Release 1.0.0/Release 1.0.1/' src/web/index.html
git commit -am "web: release 1.0.1"
git pull --rebase
git push
git tag v1.0.1
git push origin v1.0.1
```

Wait for the tag's workflow run to go green, then for the next check (up to two minutes):

```bash
sleep 150
kubectl -n argocd get imageupdater web-dev -o jsonpath='{range .status.recentUpdates[*]}{.message}{"\n"}{end}'
kubectl -n web-dev get deployment web -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

The recent updates include `Updated from 1.0.0 to 1.0.1.`, and the Deployment runs `...gitops-lab-web:1.0.1`. Read the controller's own log too:

```bash
kubectl -n argocd logs deployment/argocd-image-updater-controller --tail=40 | grep -i "gitops-lab-web"
```

You'll see lines about checking your image and setting the new tag on `web-dev`. Nobody committed anything and nobody pressed **Sync**: Image Updater changed the Application, and Argo CD did the rest.

## 6. Release 1.1.0 and see it ignored

```bash
sed -i 's/Release 1.0.1/Release 1.1.0/' src/web/index.html
git commit -am "web: release 1.1.0"
git pull --rebase
git push
git tag v1.1.0
git push origin v1.1.0
```

After the tag's run and another two minutes:

```bash
sleep 150
kubectl -n web-dev get deployment web -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}'
```

Still `1.0.1`. `~1.0` only allows 1.0 patches; taking 1.1.0 would need a change to the constraint, which is a decision someone should review.

## 7. Why the git write-back is the GitOps choice

Look at where the current version is recorded:

```bash
kubectl -n argocd get application web-dev -o jsonpath='{.spec.source.kustomize.images}{"\n"}'
git grep -n "1.0.1" -- apps/web
```

The version lives only in the Application object in the cluster; `git grep` finds nothing in `apps/web`. Consequences:

- If the Application is recreated from Git (by `kubectl apply` of `argocd/web-dev.yaml`, a disaster recovery rebuild, or an app of apps in the next section), the override survives only if nothing removes it, and a fresh Application starts without it.
- Nobody can see in Git which version dev runs, or when it changed.

With `writeBackConfig.method: git`, Image Updater instead **commits** the change: by default to a `.argocd-source-web-dev.yaml` file next to the app's manifests, or into the Kustomize or Helm file you name in `gitConfig.writeBackTarget` (for example `kustomization` for the overlay's `kustomization.yaml`). It needs credentials that can push to the repository, kept in a Kubernetes Secret, never in Git, and it can open pull requests instead of pushing for protected branches. Then Git stays the single source of truth, and every update is a commit you can review and revert.

## Check your work

- `kubectl -n argocd get imageupdater web-dev` shows **READY** `True`, and its recent updates include `Updated from 1.0.0 to 1.0.1.`
- `web-dev` runs `gitops-lab-web:1.0.1`.
- After tag `v1.1.0` was built, `web-dev` stayed on 1.0.1 under the `~1.0` constraint.

## Clean up

Stop Image Updater from changing `web-dev`, and remove the override it left in the Application so `web-dev` goes back to the image in its overlay:

```bash
kubectl -n argocd delete imageupdater web-dev
kubectl -n argocd patch application web-dev --type json \
  -p '[{"op":"remove","path":"/spec/source/kustomize"}]'
git rm -r platform/image-updater
git commit -m "Remove the web-dev ImageUpdater"
git pull --rebase
git push
```

After a few seconds, `web-dev` runs the SHA tag from its overlay again. You can leave the Image Updater controller installed; without ImageUpdater resources it does nothing. Keep the kind cluster and Argo CD for the next lab. Stop the Codespace when you take a break (after a restart, run `./scripts/cluster-up.sh`; if it had to create the cluster again, follow "Rebuilding after a restart" in lab 2.1); delete it only after the last lab. Everything here fits in the free monthly Codespaces allowance.
