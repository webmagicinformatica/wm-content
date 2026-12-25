# Connecting CI to GitOps: build, push and update the manifest

Your pipeline used to end with `kubectl apply`, using a kubeconfig stored as a CI secret. Moving to GitOps, you take that step out, and a developer asks the obvious question: "So how does my new image get to the cluster now?" The answer is a clean split. CI builds and publishes the image and records the new version in Git. Argo CD does the deploying.

## Who does what

| CI (for example GitHub Actions) | CD (Argo CD) |
|---|---|
| Runs tests and linters | Watches the config repository |
| Builds the image | Renders and compares manifests |
| Scans it and pushes it to a registry | Syncs the cluster to Git |
| Updates the image tag in Git | Reports sync and health |

The pipeline no longer needs any access to the cluster. That removes a powerful credential from every pipeline.

## Immutable tags

Tag each image with something that never changes meaning, usually the **commit SHA**:

```text
ghcr.io/my-org/web:4f2c9a1
```

- A tag like `latest` can point at different images over time. Argo CD sees no change in Git, and you can't tell what is running.
- A digest (`@sha256:...`) is even stricter: it identifies exactly one image.

## Updating the manifest

After the push, the pipeline changes the image reference in the config repository:

```bash
cd apps/web/overlays/dev
kustomize edit set image ghcr.io/my-org/web=ghcr.io/my-org/web:${GITHUB_SHA::7}
git commit -am "web: deploy ${GITHUB_SHA::7} to dev"
git push
```

With a Helm values file, `yq -i '.image.tag = "4f2c9a1"' values-dev.yaml` does the same. For dev the pipeline usually pushes the commit directly; for later environments it opens a pull request instead.

## Credentials

CI needs **write access to the config repository**, nothing more:

- In the **same repository**, GitHub Actions' built-in `GITHUB_TOKEN` with `contents: write` permission is enough.
- For a **separate** config repository, use a GitHub App or a fine-grained personal access token limited to that repository.
- Pushing the image to GitHub Container Registry uses `GITHUB_TOKEN` with `packages: write`.

No kubeconfig, no cluster token.

## Avoiding loops

If the pipeline that builds the image also runs on pushes to the folder it updates, its own commit starts it again. Prevent it with:

- **path filters**: build only when `src/**` changes, not `apps/**`,
- or a **separate** config repository,
- and note that commits pushed with `GITHUB_TOKEN` do not trigger new workflow runs on GitHub, which also helps.

## A GitHub Actions example

```yaml
name: build
on:
  push:
    branches: [main]
    paths: ["src/web/**"]
permissions:
  contents: write
  packages: write
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v7
        with:
          context: src/web
          push: true
          tags: ghcr.io/${{ github.repository_owner }}/web:${{ github.sha }}
      - name: Update the dev overlay
        run: |
          cd apps/web/overlays/dev
          kustomize edit set image web=ghcr.io/${{ github.repository_owner }}/web:${{ github.sha }}
          git config user.name "ci-bot"
          git config user.email "ci-bot@users.noreply.github.com"
          git commit -am "web: deploy ${{ github.sha }} to dev"
          git push
```

(Check the current major versions of each action on its marketplace page. GHCR needs lower-case names, so if your user or organisation name has capitals, lower-case it in a step first, as the lab does.)

## Telling Argo CD at once

Argo CD polls Git about every three minutes by default. A **webhook** from GitHub to Argo CD's `/api/webhook` endpoint makes it refresh as soon as the commit lands. Without a reachable Argo CD (as in a local lab), polling is fine.

## The alternative: Image Updater

Instead of CI committing the tag, **Argo CD Image Updater** can watch the registry and update the application when a new tag appears. CI then only builds and pushes. Both approaches are common; committing from CI keeps everything in one pipeline you already understand.

## Worked example

A developer changes `src/web/index.html` and merges. The build workflow runs: tests, image build, push to `ghcr.io/my-org/web:4f2c9a1…`, then a bot commit to `apps/web/overlays/dev`. Argo CD's `web-dev` app becomes OutOfSync, syncs automatically, and the new pods serve the changed page. No pipeline touched the cluster.

## Try it

1. In a repository with a Dockerfile, add a workflow that builds and pushes to GHCR with the commit SHA as the tag.
2. Add a step that runs `kustomize edit set image` in a dev overlay and pushes.
3. Push a change and check the registry tag and the bot commit.
4. Confirm the workflow did not run again for its own commit.
5. Clean up: delete the test package in GitHub's package settings if you don't need it.

## Common mistakes

- Keeping a kubeconfig in CI "just in case".
- Using `latest` or a branch name as the image tag.
- A pipeline that triggers itself with its own commit.
- Giving CI a broad token that can write to every repository.

## Key terms

- **Immutable tag:** a tag that always refers to the same image, such as the commit SHA.
- **Config repository:** where deployment configuration lives and Argo CD reads.
- **Path filter:** a workflow trigger that runs only when certain paths change.
- **Webhook:** an HTTP call from Git to Argo CD that triggers an immediate refresh.
