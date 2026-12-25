# BuildKit and buildx: cache mounts, secret mounts, parallel stages and bake

You add one package to `requirements.txt` and the build downloads every package again, because the dependency layer changed and pip's cache was never kept. In CI it is worse: every run starts on a fresh machine with no layer cache at all. **BuildKit**, the engine behind `docker build`, has features that fix both, plus a way to build several images with one command.

## BuildKit and buildx

**BuildKit** is Docker's default builder. **docker buildx** is its command-line tool; `docker build` already uses it, and `docker buildx build` exposes every option.

A **builder** is a BuildKit instance with a **driver**:

```bash
docker buildx ls
```

```text
NAME/NODE     DRIVER/ENDPOINT   STATUS    BUILDKIT   PLATFORMS
default*      docker
 \_ default    \_ default       running   v0.35.2    linux/amd64 (+4)
```

- The **docker** driver is built into the Docker Engine and stores images directly in it. With Engine 29's default containerd image store it also supports external caches and multi-platform images.
- The **docker-container** driver runs BuildKit in its own container (`docker buildx create --driver docker-container --use`), with every BuildKit feature available.

## The syntax line and build checks

Start Dockerfiles with:

```dockerfile
# syntax=docker/dockerfile:1
```

It tells BuildKit to use the latest stable Dockerfile frontend from version 1, so new features such as mounts work regardless of the Docker version.

`docker build --check .` runs the **Dockerfile checks** without building and reports problems such as `JSONArgsRecommended` (a shell-form `CMD`) or `ConsistentInstructionCasing`, each with a link to the rule's documentation. Fix the warnings before they become surprises.

## Cache mounts: keep package caches out of layers

A **cache mount** gives a `RUN` instruction a folder that BuildKit keeps **between builds**, but never writes into the image:

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt
COPY app/ app/
```

When `requirements.txt` changes, the layer is rebuilt as before, but pip finds already-downloaded packages in its cache and only fetches what is new. The cache folder stays on the builder, so the image stays small, and you no longer need `--no-cache-dir`. The same works for `apt` (`/var/cache/apt`), npm (`/root/.npm`) and Go (`/root/.cache/go-build`).

Think of a pantry shelf the chef keeps between shifts: the ingredients stay, but they never go out on the plate.

| | Layer cache | Cache mount |
|---|---|---|
| What is reused | A whole instruction's result | Files inside one instruction's folder |
| When it helps | Inputs unchanged | Inputs changed, but most downloads are the same |
| In the image | Yes, it is the layer | Never |

The **secret mount** you may know, `RUN --mount=type=secret`, is the same mechanism: a file present during one instruction and absent from the image.

## Parallel and skipped stages

BuildKit reads the whole Dockerfile as a graph. Stages that don't depend on each other run **in parallel**: a stage that builds the front end and a stage that installs Python packages can run at the same time. Stages the final target doesn't need are **skipped** entirely.

## External cache for CI

A fresh CI runner has no local cache. Export the cache somewhere that survives the run, and import it next time:

```bash
docker buildx build \
  --cache-from type=registry,ref=ghcr.io/my-org/shop-api:buildcache \
  --cache-to type=registry,ref=ghcr.io/my-org/shop-api:buildcache,mode=max \
  -t ghcr.io/my-org/shop-api:1.4.2 --push .
```

- `type=registry` stores the cache as an image in your registry.
- `type=gha` stores it in the GitHub Actions cache, for workflows.
- `mode=max` caches the layers of every stage, not only the final one, so builder stages are reused too.

## buildx bake: several images, one command

When a project has several images, a **bake file** describes them all. `docker buildx bake` builds every target in one go, in parallel where it can:

```hcl
group "default" {
  targets = ["api", "web"]
}

target "api" {
  context = "./api"
  tags    = ["shop-api:dev"]
}

target "web" {
  context = "./web"
  tags    = ["shop-web:dev"]
}
```

```bash
docker buildx bake            # builds the default group: api and web
docker buildx bake api        # builds one target
docker buildx bake --print    # shows the resolved configuration
```

Save the file as `docker-bake.hcl`. Bake can also read targets from a Compose file.

## Try it

1. Add `# syntax=docker/dockerfile:1` and a pip cache mount to a Python Dockerfile.
2. Build it, add one package to `requirements.txt`, and build again: only the new package is downloaded.
3. Run `docker build --check .` and fix any warnings.
4. Write the bake file above for two folders with Dockerfiles and run `docker buildx bake`.
5. Clean up with `docker rmi` for the images you built, and `docker builder prune` to clear the build cache if you need the space.

## Common mistakes

- Combining a cache mount with `--no-cache-dir`, which tells pip not to use the cache you mounted.
- Expecting a cache mount to survive on a fresh CI runner; use an external cache for that.
- Forgetting `mode=max`, so builder stages are rebuilt on every CI run.
- Leaving out the syntax line and getting errors for `--mount` on older setups.
- Ignoring `docker build --check` warnings about shell-form `CMD`.

## Key terms

- **BuildKit**: Docker's default build engine.
- **docker buildx**: the CLI for BuildKit builders and advanced build options.
- **Driver**: how a builder runs, such as `docker` or `docker-container`.
- **Cache mount**: a folder kept between builds for one `RUN`, never stored in a layer.
- **External cache**: build cache exported to a registry or the GitHub Actions cache with `--cache-to` and `--cache-from`.
- **Bake**: `docker buildx bake`, building several targets from one file.
