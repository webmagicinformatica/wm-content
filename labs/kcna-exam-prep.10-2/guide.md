# Lab: Build and push a container image with a GitHub Actions pipeline, then run it on the cluster

**Goal:** set up the continuous integration half of cloud native delivery: a GitHub Actions workflow that builds an image on every push and pushes it to GitHub Container Registry (GHCR), tagged with the commit, then run that image on your kind cluster.

**Where and cost:** your own free GitHub account (a new public repository, GitHub Actions and GHCR are free for public repositories), plus your Codespace and the `kcna` cluster. No cost. About 20 minutes.

## Before you start

- The `kcna` cluster is running in your Codespace, and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first.
- Watch the lesson "Cloud native application delivery: CI/CD pipelines and container builds" first.

## 1. A repository with an app

1. On github.com, select **+** at the top right, then **New repository**. Name it `kcna-app`, choose **Public**, tick **Add a README file**, and select **Create repository**.
2. Select **Add file > Create new file**. Name it `index.html`, with this content, and select **Commit changes...** and then **Commit changes**:

   ```html
   <h1>Built by GitHub Actions</h1>
   ```

3. Create a second file, `Dockerfile`, the same way:

   ```dockerfile
   FROM nginx:1.28-alpine
   COPY index.html /usr/share/nginx/html/index.html
   ```

## 2. The pipeline

4. Create the file `.github/workflows/image.yml` (typing the slashes in the name creates the folders) with this content and commit it:

   ```yaml
   name: image
   on:
     push:
       branches: [main]
     workflow_dispatch:
   permissions:
     contents: read
     packages: write
   jobs:
     build:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v5
         - name: Image name in lower case
           run: echo "IMAGE=ghcr.io/${GITHUB_REPOSITORY,,}" >> "$GITHUB_ENV"
         - uses: docker/login-action@v3
           with:
             registry: ghcr.io
             username: ${{ github.actor }}
             password: ${{ secrets.GITHUB_TOKEN }}
         - name: Build and push
           uses: docker/build-push-action@v6
           with:
             context: .
             push: true
             tags: |
               ${{ env.IMAGE }}:${{ github.sha }}
               ${{ env.IMAGE }}:latest
   ```

   `permissions: packages: write` lets the workflow's short-lived `GITHUB_TOKEN` push to GHCR, so you store no password. Registry names must be lower case, so the second step lowers your user name. Every image gets the commit SHA as its tag, so you can always tell which code an image came from; `latest` is a convenience tag.
5. Committing the workflow pushes to `main`, which starts it. Open the **Actions** tab, select the **image** run and the **build** job. Within a couple of minutes every step shows a green tick, and the **Build and push** step's log ends with the image digest (`sha256:...`).

## 3. Make the package public and run it

6. GHCR packages start private. On your GitHub profile, open **Packages** and select **kcna-app**. Select **Package settings**, and under **Danger Zone** select **Change visibility**, choose **Public**, type the package name to confirm and select **I understand the consequences, change package visibility**. Now any cluster can pull it without credentials.
7. In your Codespace terminal, in the `kcna-lab` folder, run the image on the cluster. Replace `your-user` with your GitHub user name in lower case:

   ```bash
   GH_USER=your-user
   kubectl create deployment kcna-app --image=ghcr.io/$GH_USER/kcna-app:latest
   kubectl rollout status deployment/kcna-app
   kubectl port-forward deployment/kcna-app 8090:80 > /tmp/pf-app.log 2>&1 &
   sleep 3
   curl -s localhost:8090
   ```

   You see `<h1>Built by GitHub Actions</h1>`.
8. Change the app and watch the pipeline deliver it. In the repository, edit `index.html` to say `<h1>Built by GitHub Actions, version 2</h1>` and commit. When the new run is green, copy the full commit SHA from the run's page (or the repository's commit list) and deploy that exact tag:

   ```bash
   SHA=paste-the-full-commit-sha
   kubectl set image deployment/kcna-app kcna-app=ghcr.io/$GH_USER/kcna-app:$SHA
   kubectl rollout status deployment/kcna-app
   kill %1; kubectl port-forward deployment/kcna-app 8090:80 > /tmp/pf-app.log 2>&1 &
   sleep 3
   curl -s localhost:8090
   ```

   You see `version 2`. The pipeline built and published; you deployed by hand by changing the image. In a GitOps setup, which you try in the next lab, the deploy step becomes a commit to a configuration repository that a controller applies for you.

## Check your work

- The **image** workflow has two green runs.
- The `kcna-app` package on your profile is public and has a tag for each commit and `latest`.
- `curl localhost:8090` showed `version 2` from the image tagged with the second commit's SHA.

## Clean up

```bash
kill %1 2>/dev/null
kubectl delete deployment kcna-app
```

The repository and package cost nothing; keep them or delete them (package: **Package settings > Delete this package**; repository: **Settings > Delete this repository**). Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **The push step fails with `denied: installation not allowed to Write organization package` or `permission_denied`.** Check the `permissions` block is at the top level of the workflow, and under **Settings > Actions > General > Workflow permissions** the repository isn't restricted in a way that blocks packages.
- **`repository name must be lowercase`.** The `Image name in lower case` step is missing or misspelled; `${GITHUB_REPOSITORY,,}` lowers the name in bash.
- **The Pod shows `ImagePullBackOff`.** The package is still private, or the user name in `GH_USER` has capital letters. Run `kubectl describe pod -l app=kcna-app | tail -5` to read the error.
- **`kubectl set image` says `unable to find container named "kcna-app"`.** `kubectl create deployment` names the container after the last part of the image name. Run `kubectl get deploy kcna-app -o jsonpath='{.spec.template.spec.containers[0].name}'` and use the name it prints.
