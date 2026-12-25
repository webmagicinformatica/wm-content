# Container registries: Docker Hub, GitHub Container Registry and the latest trap

On Monday your team deploys `my-org/web:latest`. On Thursday a server restarts, pulls `latest` again, and starts running code nobody on the team deployed. Nothing was hacked: someone pushed a new image with the same tag. To share images safely you need to know where they live, how they are named, and which tags you can trust.

## What a registry is

A **registry** is a server that stores images and hands them out. Inside it, images are grouped into **repositories**, one per application, and each repository holds many versions identified by **tags** and **digests**. `docker push` uploads an image; `docker pull` downloads it.

Modern registries speak the same protocol, the **OCI Distribution Specification** from the Open Container Initiative. That is why the same `docker` commands work with every registry below.

## The main registries

| Registry | Address | Notes |
|---|---|---|
| **Docker Hub** | `docker.io` | The default. Docker Official Images (such as `nginx`, `postgres`, `python`) and images from Verified Publishers carry badges |
| **GitHub Container Registry** | `ghcr.io` | Images live next to your code, with GitHub permissions; easy from GitHub Actions |
| **Amazon ECR**, **Azure Container Registry**, **Google Artifact Registry** | Per account or project | Private registries inside a cloud, with that cloud's identity and access control |
| **Harbor**, the `registry` image | Your own server | Self-hosted. `registry` is a minimal open source registry; Harbor adds a web UI, projects, scanning and replication |

A badge says who publishes an image, which helps you avoid look-alike images with similar names. It doesn't mean the image has no vulnerabilities.

## Full image names

```
registry / namespace / repository : tag
ghcr.io  / my-org    / web        : 1.4.2
```

- When the registry is missing, Docker uses **Docker Hub**.
- On Docker Hub, an image with no namespace is in **`library/`**, the official images: `nginx:1.30` is `docker.io/library/nginx:1.30`.
- When the tag is missing, Docker uses **`latest`**.

To push an image somewhere, its name must include that registry. `docker tag` adds a new name to an existing image without copying anything:

```bash
docker tag web:1.4.2 ghcr.io/my-org/web:1.4.2
docker push ghcr.io/my-org/web:1.4.2
```

`docker images` now lists both names with the same image ID.

## The latest trap

`latest` is **just a default tag name**. Docker doesn't check that it is the newest version. It is whatever image was last pushed with that tag, or never updated at all if a team stopped pushing it. It works like a sticky note saying "newest" that someone forgot to move, or moved without telling you.

The danger is in deployments. If servers run `web:latest`, two servers pulling at different times can run different code, a restart can quietly upgrade a service, and rolling back is hard because "the previous latest" has no name. Deployments become **unrepeatable**.

## Tagging strategies that work

- **Semantic versions**: push `1.4.2`, and also move `1.4` and `1` to it. Users who want patches follow `1.4`; deployments pin `1.4.2`.
- **The Git commit SHA**: tag every build with the commit it came from, for example `web:3f9c2ab`. You can always trace an image to its exact source.
- **Never reuse a version tag.** Once `1.4.2` is pushed, it means that image forever. A fix becomes `1.4.3`.
- Keep `latest` for humans trying an image, if at all, and never deploy it.

For the strongest guarantee, deploy by **digest**, the content hash of an image, which cannot move. Pinning by digest is covered with pushing and pulling safely.

## Docker Hub pull limits

Docker Hub limits how many images you can pull. In December 2026:

| Who | Limit |
|---|---|
| Not signed in | 100 pulls per 6 hours, per IPv4 address (or IPv6 /64 subnet) |
| Signed in with a Personal account | 200 pulls per 6 hours |

Paid plans have higher limits; check the current Docker pricing page. Limits hit hardest in CI, where many builds share one IP address. The fixes: **sign in** with `docker login` in your pipelines, use a **pull-through cache** or mirror, or copy the base images you depend on into your own registry.

## Worked example

```bash
docker pull nginx:1.30
docker tag nginx:1.30 ghcr.io/my-org/edge:1.30.0
docker tag nginx:1.30 ghcr.io/my-org/edge:3f9c2ab
docker images ghcr.io/my-org/edge
```

Both new tags point at the same image ID as `nginx:1.30`. Nothing was copied or uploaded yet; pushing them to `ghcr.io` needs a login first.

## Try it

1. Run `docker pull alpine` and read the output: Docker prints the full name `docker.io/library/alpine:latest`.
2. Tag it with a version of your own: `docker tag alpine:latest my-alpine:1.0.0`.
3. Run `docker images` and confirm both names share one image ID.
4. Run `docker image inspect --format '{{.RepoTags}}' alpine:latest` to see every name the image has.
5. Clean up: `docker rmi my-alpine:1.0.0` (this removes only the name).

## Common mistakes

- Deploying `latest` and losing track of which version is running.
- Pushing a fix under an existing version tag.
- Hitting pull limits in CI because pipelines pull anonymously.
- Pulling an image with a similar name from an unknown publisher instead of the official one.

## Key terms

- **Registry**: a server that stores and serves images.
- **Repository**: one image name in a registry, holding many tags.
- **Tag**: a movable, human-readable name for an image version.
- **Digest**: the content hash that identifies an image exactly.
- **Pull-through cache**: a registry that fetches images once and serves them locally.
