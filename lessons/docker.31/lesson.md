# Multi-platform images: amd64 and arm64 with buildx

A teammate on an Apple silicon laptop pulls your image and it runs slowly under emulation, or refuses to start. Your company moves its servers to Arm instances to save money, and the deployment fails with `exec format error`. A container image contains compiled programs for one CPU architecture. To run everywhere, one tag has to offer more than one image.

## Why more than one architecture

- **Laptops**: Apple silicon Macs and a growing number of Windows laptops use Arm CPUs.
- **Servers**: AWS Graviton and other cloud Arm instances, often cheaper for the same work.
- **Edge devices**: Raspberry Pi and similar boards.

Most Linux servers and CI runners still use x86-64, called `amd64` in Docker. A modern image should usually ship `linux/amd64` and `linux/arm64`.

## How one tag holds several images

An **image index** (also called a **manifest list**) is a small document in the registry. It lists one image manifest per platform, each with its own digest. When you run `docker pull my-app:1.0`, the client reads the index and downloads only the image for its own platform. A multi-platform tag is a bilingual menu: one name, and each customer reads their own language.

Check what a tag offers with:

```bash
docker buildx imagetools inspect python:3.13-slim
```

The output lists `Platform: linux/amd64`, `Platform: linux/arm64/v8` and others, each with a digest. If a platform is missing and you run the image there anyway (with `--platform`, or on a host of that type), the kernel cannot run the binaries and the container fails with **`exec format error`**.

## Building for two platforms

```bash
docker buildx build --platform linux/amd64,linux/arm64 \
  -t registry.example.com/my-app:1.0 --push .
```

`--push` sends every platform's image and the index to the registry in one go. The builder must be able to store multi-platform results: Docker Engine's **containerd image store** (the default on new Engine 29 installs) can do it with the default builder, and a **docker-container** builder can do it everywhere:

```bash
docker buildx create --name multi --driver docker-container --use
```

## Emulation or cross-compilation

The builder still has to run each platform's `RUN` steps. There are two ways.

**QEMU emulation.** Register QEMU once, and the builder runs Arm instructions on an x86 machine:

```bash
docker run --privileged --rm tonistiigi/binfmt --install arm64
```

It needs no Dockerfile changes, but emulation is slow: a `pip install` or `npm ci` that compiles native code can take many times longer.

**Cross-compilation.** Run the build tools natively on the build machine's platform and ask them to produce code for the target. BuildKit gives every build these arguments:

| Argument | Meaning |
|---|---|
| `BUILDPLATFORM` | The platform of the machine doing the build |
| `TARGETPLATFORM` | The platform being built, for example `linux/arm64` |
| `TARGETOS`, `TARGETARCH` | Its parts, for example `linux` and `arm64` |

```dockerfile
FROM --platform=$BUILDPLATFORM golang:1.27 AS build
ARG TARGETOS TARGETARCH
WORKDIR /src
COPY . .
RUN CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -o /out/app .

FROM gcr.io/distroless/static-debian13
COPY --from=build /out/app /app
ENTRYPOINT ["/app"]
```

The build stage always runs natively and fast; only the tiny final stage is per platform, and it has no `RUN` steps to emulate. Go, Rust and .NET cross-compile well. For interpreted languages, the final stage usually only copies files, and wheels or packages are often available prebuilt for both platforms.

The third option is **native nodes**: a builder with an amd64 machine and an arm64 machine, each building its own platform at full speed.

## In CI

In GitHub Actions, `docker/setup-qemu-action` registers emulation and `docker/setup-buildx-action` creates a builder; then `docker/build-push-action` takes a `platforms: linux/amd64,linux/arm64` input. GitHub also offers Arm runners, which let each platform build natively, then a final step merges the two into one index.

## Try it

1. Inspect a multi-platform tag: `docker buildx imagetools inspect alpine:3.22`. Note the list of platforms.
2. Check your builder: `docker buildx ls`. The `PLATFORMS` column shows what it can build: its own platform, plus any that QEMU emulation adds.
3. If `linux/arm64` is not listed, try `docker run --rm --platform linux/arm64 alpine:3.22 uname -m`. Without emulation it fails with `exec format error`; with QEMU registered it prints `aarch64`.
4. Clean up: `docker image rm alpine:3.22` (only if step 3 pulled it).

## Common mistakes

- Building with `--platform` but without `--push` on a builder that cannot store multi-platform images locally.
- Emulating a whole slow build when the language could cross-compile.
- Using `FROM --platform=$BUILDPLATFORM` on the final stage, which produces an image for the wrong platform.
- Testing only on amd64 and learning about a missing arm64 image from a failed deployment.

## Key terms

- **Image index (manifest list)**: a registry object that points one tag to one image per platform.
- **`exec format error`**: the error you get when a binary was built for a different CPU architecture.
- **QEMU**: an emulator that lets one CPU architecture run another's programs, slowly.
- **Cross-compilation**: building on one platform for another, using `BUILDPLATFORM` and `TARGETARCH`.
- **docker-container builder**: a BuildKit builder in its own container, able to build and export multi-platform images.
