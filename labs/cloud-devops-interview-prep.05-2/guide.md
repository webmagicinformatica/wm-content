# Lab: Add a pipeline that tests and builds the image

**Goal:** Add a GitHub Actions workflow to `devops-portfolio-app` that runs pytest on every pull request and, on pushes to `main`, builds the image and pushes it to GitHub Container Registry (GHCR) tagged with the commit SHA. Then break a test on purpose and watch the pipeline stop it.

**Where and cost:** Your `devops-portfolio-app` Codespace and the repository's **Pull requests**, **Actions** and **Packages** pages on github.com. Allow about 15 minutes. GitHub Actions minutes on public repositories and public packages are free for personal accounts; Codespaces hours come from your free allowance.

## Before you start

Continue in your `devops-portfolio-app` Codespace from the previous lab (**Code > Codespaces**, then click the codespace name to restart it). `app.py`, `test_app.py`, `requirements.txt` and the Dockerfile must be on `main`.

## Step 1: Add the workflow on a branch

1. In the Codespace terminal, start from an up-to-date `main` and create a branch:

   ```bash
   git switch main && git pull
   git switch -c add-ci
   mkdir -p .github/workflows
   ```

2. Create `.github/workflows/ci.yml`:

   ```bash
   cat > .github/workflows/ci.yml <<'YAML'
   name: ci

   on:
     pull_request:
     push:
       branches: [main]
       tags: ["v*"]

   permissions:
     contents: read

   jobs:
     test:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v7
         - uses: actions/setup-python@v7
           with:
             python-version: "3.12"
             cache: pip
         - name: Install dependencies
           run: pip install -r requirements.txt pytest==9.2.0
         - name: Run tests
           run: pytest -q

     build:
       needs: test
       if: github.event_name == 'push'
       runs-on: ubuntu-latest
       permissions:
         contents: read
         packages: write
       steps:
         - uses: actions/checkout@v7
         - name: Log in to GHCR
           uses: docker/login-action@v4
           with:
             registry: ghcr.io
             username: ${{ github.actor }}
             password: ${{ secrets.GITHUB_TOKEN }}
         - name: Image tags
           id: meta
           uses: docker/metadata-action@v6
           with:
             images: ghcr.io/${{ github.repository }}
             tags: |
               type=sha,prefix=,format=long
               type=ref,event=tag
         - name: Build and push
           uses: docker/build-push-action@v7
           with:
             context: .
             push: true
             tags: ${{ steps.meta.outputs.tags }}
             labels: ${{ steps.meta.outputs.labels }}
   YAML
   ```

   What it does: pull requests run only the **test** job. Pushes to `main` (and later `v*` tags) also run **build**, which logs in with the built-in `GITHUB_TOKEN`, so you store no password. `docker/metadata-action` lowercases the image name, so a username with capitals still gives a valid name such as `ghcr.io/octo-dev/devops-portfolio-app`. The tag is the full commit SHA.

3. As a small visible change for the pull request, open `README.md` and replace "Coming soon" under **How the pipeline works** with two lines: "Pull requests run pytest. Pushes to `main` and `v*` tags build the image and push it to GHCR, tagged with the commit SHA."

4. Commit and push the branch:

   ```bash
   git add .github/workflows/ci.yml README.md
   git commit -m "Add CI pipeline"
   git push -u origin add-ci
   ```

## Step 2: Open a pull request and watch the tests

1. On github.com, open the repository. A yellow banner says **add-ci had recent pushes**. Click **Compare & pull request**. (Or go to **Pull requests > New pull request**, set **base:** `main` and **compare:** `add-ci`.)
2. Title: `Add CI pipeline`. Click **Create pull request**.
3. At the bottom of the pull request, the checks box shows **ci / test (pull_request)** running. After a minute it turns green. The **build** job is skipped on pull requests, so it is not listed or shows as skipped.
4. Click **Details** next to the test check to see the log. Under **Run tests** you should see `2 passed`.

## Step 3: Merge and watch the image being published

1. Back on the pull request, click **Merge pull request**, then **Confirm merge**, then **Delete branch**.
2. Open the **Actions** tab. A new **ci** run for the push to `main` appears. Click it: the graph shows **test**, then **build**.
3. When both are green, click **build** and expand **Build and push**. Near the end you see the image being pushed to `ghcr.io/<your-username>/devops-portfolio-app` with a 40-character SHA tag.
4. Open the repository's main page. In the right sidebar, under **Packages**, click **devops-portfolio-app**. (You can also open your profile and the **Packages** tab.) The package page lists a tag that matches the commit SHA of the merge. Compare it with the SHA shown on the run page.

If the build fails with `denied` or `permission_denied`, check the job has `packages: write` under `permissions`. If a package with the same name already exists from another repository, open its **Package settings** and under **Manage Actions access** add this repository with the **Write** role.

## Step 4: Break the test on purpose, then fix it

1. In the Codespace:

   ```bash
   git switch main && git pull
   git switch -c break-test
   sed -i 's/{"status": "ok"}/{"status": "broken"}/' test_app.py
   pytest -q
   ```

   Locally you see `1 failed, 1 passed`. Push it anyway:

   ```bash
   git commit -am "Break the health test on purpose"
   git push -u origin break-test
   ```

2. Open a pull request for `break-test` as before. The **ci / test** check turns red and the pull request shows **Some checks were not successful**. Click **Details**: the log shows the assertion comparing `{'status': 'ok'}` with `{'status': 'broken'}`. Nothing was built or published.

3. Fix it and push again:

   ```bash
   sed -i 's/{"status": "broken"}/{"status": "ok"}/' test_app.py
   pytest -q
   git commit -am "Fix the health test"
   git push
   ```

   The pull request runs the checks again and they turn green.

## Check your work

- The **Actions** tab shows a passing **ci** run on `main` with both **test** and **build** green.
- The package page for `devops-portfolio-app` lists an image tagged with the merge commit's SHA.
- You saw a pull request fail on a broken test and pass after the fix.

## Clean up

- Close the practice pull request without merging (**Close pull request**), then click **Delete branch**. In the Codespace, run `git switch main && git branch -D break-test`.
- Stop the codespace: **Code > Codespaces**, **...** menu, **Stop codespace**.
- Keep the workflow, the package and the repository. The next lab tags a release with them.
