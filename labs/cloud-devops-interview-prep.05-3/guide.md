# Lab: Publish the image to GitHub Container Registry and tag a release

**Goal:** Push a `v1.0.0` tag so the pipeline publishes a versioned image, create a GitHub release with a short note, add a status badge and release link to the README, and prove the published image runs.

**Where and cost:** Your `devops-portfolio-app` Codespace and the repository on github.com. Allow about 12 minutes. Public packages, Actions on public repositories and releases are free for personal accounts; Codespaces hours come from your free allowance.

## Before you start

Continue in your `devops-portfolio-app` Codespace from the previous lab. The **ci** workflow must be on `main` with a green run.

In the commands below, replace `<you>` with your GitHub username **in lowercase**. Registry names must be lowercase, so `Octo-Dev` becomes `octo-dev`. In the Codespace you can let the shell do it:

```bash
OWNER=$(echo "$GITHUB_USER" | tr '[:upper:]' '[:lower:]')
echo "$OWNER"
```

`GITHUB_USER` is set automatically in every codespace.

## Step 1: Push the `v1.0.0` tag

1. Make sure you are on an up-to-date `main`:

   ```bash
   git switch main && git pull
   ```

2. Create an annotated tag and push it:

   ```bash
   git tag -a v1.0.0 -m "First release"
   git push origin v1.0.0
   ```

3. Open the **Actions** tab. A new **ci** run appears for `v1.0.0`. The workflow runs on tags that match `v*`, so both **test** and **build** run.
4. When it is green, open the package page (repository main page, right sidebar, **Packages > devops-portfolio-app**). The latest version now has two tags: `v1.0.0` and the commit SHA. They point to the same image.

## Step 2: Make the package public

Pulling without logging in needs a public package. On the package page:

1. Click **Package settings** (right side).
2. Scroll to **Danger Zone**. If the package shows as private, click **Change visibility**, choose **Public**, type the package name to confirm and click **I understand the consequences, change package visibility**. If it is already public, skip this.

## Step 3: Create the GitHub release

1. On the repository main page, click **Releases** in the right sidebar (or **Create a new release** if there are none yet), then **Draft a new release**.
2. **Choose a tag:** select `v1.0.0`.
3. **Release title:** `v1.0.0`.
4. In the description, write a four-part note. Replace `<you>` with your lowercase username:

   ```markdown
   First complete version of devops-portfolio-app: a small Flask web service, packaged as a container and published by GitHub Actions.

   **Included:** `/` and `/healthz` endpoints, pytest tests, a Dockerfile (python:3.12-slim, non-root user, gunicorn) and a pipeline that tests pull requests and publishes images to GHCR.

   **Run it:**
   `docker run --rm -p 8000:8000 ghcr.io/<you>/devops-portfolio-app:v1.0.0`

   **Known limits:** no metrics or monitoring yet, and no deployment stage.
   ```

5. Leave **Set as the latest release** ticked and click **Publish release**.

## Step 4: Add the badge and release link to the README

1. Get the badge from GitHub: **Actions** tab, click the **ci** workflow in the left list, open the **...** menu at the top right and choose **Create status badge**. Choose **Branch:** `main` and click **Copy status badge Markdown**.
2. In the Codespace, open `README.md` and paste the badge on the line under the title. Add the release link below it. The top of the file should look like this, with your username:

   ```markdown
   # devops-portfolio-app

   [![ci](https://github.com/<you>/devops-portfolio-app/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/<you>/devops-portfolio-app/actions/workflows/ci.yml)

   Latest release: [v1.0.0](https://github.com/<you>/devops-portfolio-app/releases/tag/v1.0.0)
   ```

3. Under **How to run it**, replace "Coming soon" with the build and run commands and the release image:

   ````markdown
   ```bash
   docker build -t devops-portfolio-app .
   docker run --rm -p 8000:8000 devops-portfolio-app
   ```

   Or run the published release:

   ```bash
   docker run --rm -p 8000:8000 ghcr.io/<you>/devops-portfolio-app:v1.0.0
   ```
   ````

4. Commit and push:

   ```bash
   git commit -am "Add status badge and release link"
   git push
   ```

5. Open the repository on github.com. The badge shows **passing** in green once the new run on `main` finishes.

## Step 5: Pull and run the release image

1. In the Codespace terminal, pull and run the published image:

   ```bash
   docker pull ghcr.io/$OWNER/devops-portfolio-app:v1.0.0
   docker run --rm -d -p 8000:8000 --name release ghcr.io/$OWNER/devops-portfolio-app:v1.0.0
   curl http://localhost:8000/healthz
   ```

   `docker pull` downloads the layers and ends with `Status: Downloaded newer image`. `curl` prints `{"status":"ok"}`.

2. If the pull fails with `unauthorized` or `denied`, the package is still private. Repeat Step 2, or log in for this session with `echo "$GITHUB_TOKEN" | docker login ghcr.io -u "$GITHUB_USER" --password-stdin`. Note that the codespace token may not have package access; making the package public is the simpler fix.

## Check your work

- The repository's **Releases** page shows `v1.0.0` with your release note.
- The README shows a green **passing** badge and a link to the release.
- `ghcr.io/<you>/devops-portfolio-app:v1.0.0` ran in the Codespace and `/healthz` returned `{"status":"ok"}`.

## Clean up

- Stop the container: `docker stop release` (the `--rm` flag removes it).
- Stop the codespace: **Code > Codespaces**, **...** menu, **Stop codespace**.
- Keep the release, the tag and the package. Packages for public repositories are free to keep, and the observability labs build on this repository.
