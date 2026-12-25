# Docker in CI with GitHub Actions: Build, Test, Scan, Push to GHCR + Caching

A teammate merges a pull request on Friday evening. On Monday the production image has a missing dependency, nobody knows which commit built it, and the image on the server was built on someone's laptop. Continuous integration (CI) fixes this: every image is built by the same workflow, tested and scanned before anyone can use it, and pushed with tags that point back to the commit.

This page builds that workflow with GitHub Actions and GitHub Container Registry (GHCR, `ghcr.io`).

## The shape of the pipeline

Different events need different work:

| Event | What the workflow does |
|---|---|
| Pull request | Build the image, run the tests inside it, scan it. Push nothing. |
| Push to `main` | Build, test, scan, then push with the commit SHA tag (and `latest` if you use it). |
| Version tag such as `v1.4.2` | Build, test, scan, then push `1.4.2` and the other release tags. |

A pull request from a fork can't read secrets or write packages, so building without pushing is also the safe default.

## The official Docker actions

Four actions from Docker do the heavy lifting:

- **`docker/setup-buildx-action`** creates a BuildKit builder, which gives you caching, attestations and multi-platform builds.
- **`docker/login-action`** signs in to a registry.
- **`docker/metadata-action`** turns the Git event into image tags (`sha-1a2b3c4`, `1.4.2`, `pr-17`) and OCI labels.
- **`docker/build-push-action`** builds the image and, when asked, loads it into the runner or pushes it.

In December 2026 the current major versions are `setup-buildx-action@v4`, `login-action@v4`, `metadata-action@v6` and `build-push-action@v7`.

## Logging in with GITHUB_TOKEN

Never put a personal access token in a workflow. Every run gets a short-lived `GITHUB_TOKEN`. Give it permission to write packages, and nothing more:

```yaml
permissions:
  contents: read
  packages: write
```

Then log in with `username: ${{ github.actor }}` and `password: ${{ secrets.GITHUB_TOKEN }}`. The token expires when the job ends.

## Caching layers between runs

A GitHub-hosted runner starts empty, so without a cache every build reinstalls every dependency. BuildKit can export its cache and import it on the next run:

- `cache-to: type=gha,mode=max` saves the cache in the GitHub Actions cache service. `mode=max` also keeps the layers of intermediate stages in a multi-stage build.
- `cache-from: type=gha` reads it back.

A registry cache (`type=registry,ref=ghcr.io/my-org/app:buildcache`) works the same way and is shared across repositories and machines. With either one, a change to your source code rebuilds only the layers after the `COPY` of that code.

## Test before you push

An image that fails its tests should never reach a registry. Two common patterns:

1. Build with `load: true` and a local tag such as `app:test`, then run the tests inside it with `docker run --rm app:test python -m pytest -q`.
2. Put the tests in a `test` stage of a multi-stage Dockerfile and build it with `target: test`. If a test fails, the build fails.

## Scan with a gate

Run a vulnerability scanner on the image you just built and let it fail the job. Trivy runs as a container, so no extra action is needed:

```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
  ghcr.io/aquasecurity/trivy:0.77.0 image \
  --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 app:test
```

`--exit-code 1` makes any HIGH or CRITICAL finding with a fix available fail the step.

When the image is pushed, `sbom: true` adds a software bill of materials (SBOM) and `provenance: mode=max` adds a provenance attestation (how and where it was built). Both are stored next to the image in the registry.

## The whole workflow

```yaml
name: image
on:
  pull_request:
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
          images: ghcr.io/${{ github.repository }}
          tags: |
            type=ref,event=pr
            type=sha
            type=semver,pattern={{version}}
      - name: Build for testing
        uses: docker/build-push-action@v7
        with:
          load: true
          tags: app:test
          cache-from: type=gha
          cache-to: type=gha,mode=max
      - name: Test inside the image
        run: docker run --rm app:test python -m pytest -q
      - name: Scan
        run: >
          docker run --rm -v /var/run/docker.sock:/var/run/docker.sock
          ghcr.io/aquasecurity/trivy:0.77.0 image
          --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 app:test
      - name: Push
        if: github.event_name != 'pull_request'
        uses: docker/build-push-action@v7
        with:
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          sbom: true
          provenance: mode=max
```

The push step reuses the cache, so it doesn't rebuild what the test step already built. If your repository name has capital letters, write the image name in lowercase: registries only accept lowercase names.

## Pin the actions you depend on

A tag such as `@v4` can be moved by whoever controls that repository. For third-party actions, pin a full commit SHA with the version as a comment (`uses: owner/action@<40-character SHA> # v1.2.3`), and let Dependabot (`package-ecosystem: github-actions`) open pull requests when new versions appear. Many teams pin every action, including the official ones.

## Try it

1. In a repository with a Dockerfile and a test command, add the workflow above as `.github/workflows/image.yml` and change the test command to yours.
2. Open a pull request: the run builds, tests and scans, and pushes nothing.
3. Merge it: the run pushes `ghcr.io/<owner>/<repo>:sha-<short sha>`. Open **Packages** on your profile to see it.
4. Push an empty commit and compare the build time: the layers come from the cache.
5. Clean up: delete the package under **Package settings** if you don't need it.

## Common mistakes

- Using a personal access token instead of `GITHUB_TOKEN`, or forgetting `packages: write`.
- Pushing before testing and scanning, so a broken image reaches the registry.
- No cache, so every run reinstalls every dependency.
- Tagging only `latest`, so nobody can tell which commit is running.
- Uppercase letters in the image name.

## Key terms

- **Buildx / BuildKit:** Docker's build engine and its command-line client.
- **GHCR:** GitHub Container Registry, `ghcr.io`.
- **GITHUB_TOKEN:** the short-lived token each workflow run receives.
- **`type=gha` cache:** BuildKit's cache stored in the GitHub Actions cache service.
- **SBOM / provenance:** attestations that list what is in an image and how it was built.
