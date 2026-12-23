# A GitHub Actions pipeline that tests, builds and publishes the image

You merge a change on Friday evening. Did the tests run? Which image is now in the registry, and which commit is inside it? If the answers depend on what you remember doing by hand, an interviewer will notice. A pipeline answers all three questions the same way every time, and its file is something you can walk through line by line.

## What the pipeline does

The workflow lives in `.github/workflows/ci.yml` in your `devops-portfolio-app` repository. It has two jobs:

- **test** runs on every pull request and every push: check out the code, set up Python, install the dependencies and run pytest.
- **build** runs only on pushes to `main` and on version tags, and only after **test** passes: log in to GitHub Container Registry (GHCR), work out the image tags, build the image and push it.

## The workflow file

```yaml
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
```

## How it works

**Triggers.** `on` lists the events. A `pull_request` runs the workflow against the proposed change. A `push` to `main` or a tag starting with `v` runs it again on the merged code. The `if: github.event_name == 'push'` line keeps the build job out of pull requests, so a proposed change is tested but never published.

**Jobs and steps.** Each job runs on a fresh GitHub-hosted runner, a virtual machine that starts clean. `needs: test` makes **build** wait for **test**, and skips it if the tests fail. `actions/setup-python` installs Python 3.12 and caches pip downloads between runs. pytest is installed only in the pipeline, not in the image, because the running app doesn't need it.

**Authentication without a personal token.** GitHub creates a `GITHUB_TOKEN` for every workflow run and revokes it when the run ends. The top-level `permissions: contents: read` gives every job the least access. The build job adds `packages: write`, which lets the token push to GHCR packages for this repository. You never create or store a password or a personal access token.

**Image tags.** `docker/metadata-action` turns events into tags and lowercases the image name, which matters because GHCR names must be lowercase and `github.repository` keeps the capitals in your username. `type=sha,prefix=,format=long` tags every image with the full commit SHA, the unique ID of the commit. That gives traceability: from a running image you can find the exact code inside it. `type=ref,event=tag` adds the Git tag, such as `v1.0.0`, when you push a release tag. Pushing to `main` produces a SHA tag only; pushing `v1.0.0` produces both.

## Fail fast and keep secrets out of logs

- Put the cheap, quick checks first. A failing test stops the run in under a minute, before any image is built.
- GitHub masks secret values in logs, but never `echo` a secret or print all environment variables in a step.
- Workflows triggered by pull requests from forks get a read-only token and no secrets, so a stranger's pull request can't publish an image.
- Keep `permissions` as small as each job needs.

## The interview angle

- **Why test before building?** Building and pushing an image takes time and storage. There is no point publishing code that fails its tests, and the registry should only hold images that passed.
- **How would you add a deployment?** Add a third job with `needs: build` that uses a GitHub environment with required reviewers, then deploys the SHA-tagged image to the target platform.
- **How would you roll back?** Redeploy the previous known-good tag. Because every image is tagged with its commit SHA or version, the old image is still in the registry; you don't rebuild anything.

## Try it

1. In your Codespace, create the folder: `mkdir -p .github/workflows`.
2. Save the workflow above as `.github/workflows/ci.yml`, commit it on a new branch and open a pull request.
3. On the pull request, open **Checks** and watch **test** pass while **build** is skipped.
4. Merge the pull request, then open the **Actions** tab and watch **build** push the image.
5. Clean up: delete the merged branch and stop the codespace. Keep the image; the release builds on it.

## Common mistakes

- **Forgetting `permissions: packages: write`**, so the push fails with a permission error.
- **Hard-coding an uppercase owner** in the image name; GHCR rejects it.
- **Publishing from pull requests**, which lets untested or untrusted code reach the registry.
- **Using only `latest`**, so you can't tell which commit an image came from or roll back to a known one.
- **Storing a personal access token** when `GITHUB_TOKEN` already does the job.

## Key terms

- **Workflow:** a YAML file in `.github/workflows` that GitHub Actions runs on events.
- **Job:** a group of steps that runs on one runner.
- **Runner:** the machine that runs a job.
- **`GITHUB_TOKEN`:** a short-lived token GitHub creates for each workflow run.
- **Commit SHA:** the unique ID of a Git commit.
- **Image tag:** a label on an image, such as a SHA or `v1.0.0`.
