# Lab: A GitHub Actions pipeline that builds, tests, scans and pushes to GHCR

**Goal:** add a GitHub Actions workflow to your `docker-lab` repository that builds the product API with Buildx, runs its tests inside the image, scans it with Trivy, and pushes it to GitHub Container Registry (GHCR) with the GitHub Actions cache; then see the cache work on a second run and turn a version tag into image tags.

**Where and cost:** your `docker-lab` Codespace to write the files, and the GitHub website to watch the runs and the package. About 40 minutes. In a private repository, Actions minutes and package storage count against your account's free monthly allowance; this lab uses a few minutes and well under 1 GB. Check the current GitHub billing pages if you are close to your limits.

## Before you start

- Start your `docker-lab` Codespace and open a terminal.
- You will need the repository page open in a second browser tab: `https://github.com/<your-user>/docker-lab`.
- The workflow authenticates with the automatic `GITHUB_TOKEN`. You do not create any personal token or secret.

## 1. Add the app, its tests and a multi-stage Dockerfile

1. Create the folder and the app:

   ```bash
   mkdir -p /workspaces/docker-lab/12-ci/app /workspaces/docker-lab/12-ci/tests && cd /workspaces/docker-lab/12-ci
   touch app/__init__.py
   cat > app/main.py <<'EOF'
   import os

   from fastapi import FastAPI

   app = FastAPI(title="Product API")

   PRODUCTS = [
       {"id": 1, "name": "Coffee mug", "price": 249},
       {"id": 2, "name": "Notebook", "price": 99},
       {"id": 3, "name": "Desk lamp", "price": 1299},
   ]


   @app.get("/health")
   def health():
       return {"status": "ok"}


   @app.get("/products")
   def products():
       return PRODUCTS


   @app.get("/version")
   def version():
       return {"version": os.getenv("APP_VERSION", "dev")}
   EOF
   ```

2. Add the tests and the dependency files:

   ```bash
   cat > tests/test_api.py <<'EOF'
   from fastapi.testclient import TestClient

   from app.main import app

   client = TestClient(app)


   def test_health():
       response = client.get("/health")
       assert response.status_code == 200
       assert response.json() == {"status": "ok"}


   def test_products_have_names_and_prices():
       products = client.get("/products").json()
       assert len(products) >= 3
       assert all(p["name"] and p["price"] > 0 for p in products)
   EOF
   printf 'fastapi==0.168.4\nuvicorn==0.58.0\n' > requirements.txt
   printf 'pytest==9.2.0\nhttpx2==2.18.2\n' > requirements-dev.txt
   printf '__pycache__/\n*.pyc\n.pytest_cache/\n' > .dockerignore
   ```

3. Create the `Dockerfile` with three stages. `base` installs the app, `test` adds the test tools and tests, and `runtime` is the image you ship: no test tools, no pip, a non-root user, and the version baked in from a build argument.

   ```bash
   cat > Dockerfile <<'EOF'
   FROM python:3.13-slim AS base
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY app ./app

   FROM base AS test
   COPY requirements-dev.txt .
   RUN pip install --no-cache-dir -r requirements-dev.txt
   COPY tests ./tests
   CMD ["python", "-m", "pytest", "-q"]

   FROM base AS runtime
   ARG APP_VERSION=dev
   ENV APP_VERSION=$APP_VERSION
   RUN pip uninstall -y pip \
       && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
   USER app
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   ```

4. Run the same steps locally that the pipeline will run, so you know they pass:

   ```bash
   docker build --target test -t app:test .
   docker run --rm app:test python -m pytest -q
   docker build --target runtime --build-arg APP_VERSION=local -t app:scan .
   docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
     ghcr.io/aquasecurity/trivy:0.77.0 image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 app:scan
   echo "scan exit code: $?"
   ```

   pytest prints `2 passed`. The scan ends with `scan exit code: 0`. (If a new HIGH or CRITICAL fix has just been published for the base image, the code is `1`; rebuild with `--pull` and scan again.)

## 2. Add the workflow

5. Create the workflow file. Workflows must live in `.github/workflows/` at the root of the repository:

   ```bash
   mkdir -p /workspaces/docker-lab/.github/workflows
   cat > /workspaces/docker-lab/.github/workflows/shop-api.yml <<'EOF'
   name: shop-api image

   on:
     pull_request:
       paths: ["12-ci/**", ".github/workflows/shop-api.yml"]
     push:
       branches: [main]
       tags: ["v*"]

   permissions:
     contents: read
     packages: write

   jobs:
     image:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v7

         - name: Image name in lowercase
           run: echo "IMAGE=ghcr.io/${GITHUB_REPOSITORY_OWNER,,}/shop-api" >> "$GITHUB_ENV"

         - uses: docker/setup-buildx-action@v4

         - uses: docker/login-action@v4
           if: github.event_name != 'pull_request'
           with:
             registry: ghcr.io
             username: ${{ github.actor }}
             password: ${{ secrets.GITHUB_TOKEN }}

         - id: meta
           uses: docker/metadata-action@v6
           with:
             images: ${{ env.IMAGE }}
             flavor: latest=false
             tags: |
               type=ref,event=pr
               type=ref,event=branch
               type=sha
               type=semver,pattern={{version}}
               type=semver,pattern={{major}}.{{minor}}

         - name: Build the test stage
           uses: docker/build-push-action@v7
           with:
             context: 12-ci
             target: test
             load: true
             tags: app:test
             cache-from: type=gha
             cache-to: type=gha,mode=max

         - name: Test inside the image
           run: docker run --rm app:test python -m pytest -q

         - name: Build the runtime image for scanning
           uses: docker/build-push-action@v7
           with:
             context: 12-ci
             target: runtime
             load: true
             tags: app:scan
             build-args: APP_VERSION=${{ steps.meta.outputs.version }}
             cache-from: type=gha

         - name: Scan
           run: >
             docker run --rm -v /var/run/docker.sock:/var/run/docker.sock
             ghcr.io/aquasecurity/trivy:0.77.0 image
             --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 app:scan

         - name: Push
           if: github.event_name != 'pull_request'
           uses: docker/build-push-action@v7
           with:
             context: 12-ci
             target: runtime
             push: true
             tags: ${{ steps.meta.outputs.tags }}
             labels: ${{ steps.meta.outputs.labels }}
             build-args: APP_VERSION=${{ steps.meta.outputs.version }}
             cache-from: type=gha
             sbom: true
             provenance: mode=max
   EOF
   ```

   How it fits together:

   - `permissions` gives the automatic `GITHUB_TOKEN` only what the job needs: read the code and write packages. No personal token is stored anywhere.
   - The lowercase step matters because registry names must be lowercase, and your user name may have capitals. `${VAR,,}` is bash for "in lowercase".
   - `metadata-action` turns the event into tags: `main` and `sha-<commit>` for a push to `main`, `pr-<number>` for a pull request, and `1.0.0` plus `1.0` for a tag `v1.0.0`. `flavor: latest=false` means no `latest` tag is ever produced.
   - The test stage is built with `cache-to: type=gha,mode=max`, so every stage's layers go into the GitHub Actions cache. The later builds read the same cache, so they don't rebuild shared layers.
   - Pull requests build, test and scan, but never log in or push.
   - The push adds an SBOM and a provenance attestation to the image in GHCR.

6. Commit and push both the app and the workflow:

   ```bash
   cd /workspaces/docker-lab
   git add 12-ci .github/workflows/shop-api.yml
   git commit -m "Lab 12: CI pipeline for the shop API"
   git push
   ```

## 3. Watch the first run

7. In the browser tab with your repository, select the **Actions** tab. Under **All workflows**, select **shop-api image**. A run named after your commit message is in progress (a yellow circle).
8. Select the run, then the **image** job. Expand the steps as they finish:
   - **Build the test stage**: BuildKit steps such as `RUN pip install --no-cache-dir -r requirements.txt`, each with a duration. This first run has no cache yet.
   - **Test inside the image**: `2 passed`.
   - **Scan**: Trivy's summary, and the step stays green because nothing HIGH or CRITICAL with a fix was found.
   - **Push**: `pushing manifest for ghcr.io/<your-user>/shop-api:main`.

   Note the total duration shown at the top of the run summary. When the run shows a green check, continue.

9. Find the package: on the repository page, the right sidebar now has a **Packages** section listing **shop-api** (if it doesn't, open your profile, select the **Packages** tab, then **shop-api**). The package page lists the tags `main` and `sha-<7 characters>`.

## 4. Second run: cache hits

10. Trigger the workflow again without changing the app:

    ```bash
    git commit --allow-empty -m "Second run to test the cache"
    git push
    ```

11. Open the new run in the **Actions** tab, expand **Build the test stage**, and look for lines that end in `CACHED`, such as `#9 [base 4/5] RUN pip install --no-cache-dir -r requirements.txt` followed by `#9 CACHED`. The step takes seconds instead of the first run's build time. You can also see the stored cache entries under **Actions > Caches** in the left sidebar (under **Management**).

## 5. Release a version

12. Tag the current commit as version 1.0.0 and push the tag:

    ```bash
    git tag v1.0.0
    git push origin v1.0.0
    ```

13. A new run starts for the tag. When it is green, open the **shop-api** package page again. Two new tags have appeared, `1.0.0` and `1.0`, pointing at the same image digest as that commit's `sha-...` tag. There is no `latest`.

14. Check the release image from the Codespace. Because the package is private, log in first, or make the package public (next step). To make it public, which the deployment lab relies on: on the package page select **Package settings**, scroll to **Danger Zone**, select **Change visibility**, choose **Public**, type the package name `shop-api` to confirm, and select **I understand the consequences, change package visibility**. The image contains no secrets, so this is safe. Then:

    ```bash
    OWNER=$(git -C /workspaces/docker-lab remote get-url origin | sed -E 's#.*github.com[:/]([^/]+)/.*#\1#' | tr 'A-Z' 'a-z')
    docker run -d --name released -p 8000:8000 ghcr.io/$OWNER/shop-api:1.0.0
    sleep 3 && curl -s localhost:8000/version; echo
    docker rm -f released
    ```

    curl prints `{"version":"1.0.0"}`: the version from the tag, baked into the image by the pipeline.

    If you prefer to keep the package private, create a classic personal access token with only the `read:packages` scope (**Settings > Developer settings > Personal access tokens > Tokens (classic) > Generate new token**), then run `docker login ghcr.io -u <your-user>` and paste the token as the password. Never commit that token.

## Check your work

- The run for your push to `main` shows green steps for build, test, scan and push, and the package has a `main` tag.
- The second run's **Build the test stage** log shows `CACHED` layers and finishes much faster.
- After pushing `v1.0.0`, the package page lists `1.0.0` and `1.0`, and the image answers `{"version":"1.0.0"}`.

## Clean up

- Keep the `shop-api` package and its `1.0.0` tag: the deployment lab pulls it. When you no longer need it, open the package page, select **Package settings**, and under **Danger Zone** select **Delete this package**.
- Old workflow runs can be deleted from the **Actions** tab: open a run, select the **...** menu at the top right and **Delete workflow run**.
- In the Codespace, remove the local test images: `docker image rm app:test app:scan`.

Stop the Codespace when you take a break; it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces and Actions allowances.
