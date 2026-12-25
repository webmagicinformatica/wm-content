# Choosing a base image: full, slim, Alpine, distroless, scratch and hardened images

Two teams containerize the same Python API. One image is over a gigabyte and a scan lists hundreds of known vulnerabilities. The other is a fraction of the size, with very few findings. The code is the same; the difference is the first line of the Dockerfile. The base image decides most of your image's size, most of its vulnerabilities and how easy it is to debug.

## The size ladder

Here are the Python 3.13 variants, as `docker images` showed them on one machine in December 2026 with Docker Engine 29 (DISK USAGE includes unpacked layers; CONTENT SIZE is the compressed download). Your numbers will differ a little as images are updated.

| Base image | DISK USAGE | CONTENT SIZE | What's inside |
|---|---|---|---|
| `python:3.13` | 1.63 GB | 433 MB | Full Debian with compilers, headers and many tools |
| `python:3.13-slim` | 179 MB | 45 MB | Minimal Debian, glibc, Python, no compilers |
| `python:3.13-alpine` | 71 MB | 18 MB | Alpine Linux with musl libc, Python |

Think of base images as moving boxes: a wardrobe box fits everything, and a small box forces you to pack only what you need.

## Full and slim

The **full** image is convenient for building: compilers and development headers are already there, so any package can be compiled. That makes it a good **builder stage** and a poor runtime image.

**Slim** keeps the same Debian base and the same **glibc** C library, so almost every prebuilt Python wheel works, but drops the compilers and extras. For most Python and Node.js apps, slim is the safe default for the runtime.

## Alpine: smallest, with trade-offs

**Alpine** is tiny because it uses **musl libc** and BusyBox instead of glibc and the GNU tools. That has consequences:

- Python packages need **musllinux** wheels. Popular packages publish them, but when one doesn't, pip compiles from source, which needs compilers and makes builds slow.
- Some software behaves differently under musl, for example in DNS resolution details, locale handling and performance.
- Package names and tools differ (`apk` instead of `apt`).

Alpine is excellent when everything you need supports it. Test your app on it rather than assuming.

## Distroless: no shell

**Distroless** images contain only your language runtime and its essentials: no shell, no package manager, no `ls` or `curl`. That gives a small **attack surface**: an attacker who gets in finds almost no tools. The cost is debugging: `docker exec ... sh` fails because there is no `sh`.

## scratch: empty

`scratch` is an empty image. It suits a **static binary**, such as a Go or Rust program built with no external libraries, copied in from a build stage. Nothing else is there, not even CA certificates, unless you copy them in.

## Docker Hardened Images

**Docker Hardened Images (DHI)** are minimal, regularly patched images built to have as close to zero known vulnerabilities (CVEs) as possible, with SBOMs and signatures. Since December 2025 they are free under the Apache 2.0 licence as **DHI Community**. You pull them from `dhi.io` after a free sign-in with your Docker account. Like distroless, the runtime variants are minimal, so check the image's documentation for how to debug and which variant includes a shell.

## Pin it, and keep it fresh

A tag like `python:3.13-slim` moves as new patches are published. For repeatable builds, **pin the version and the digest**. The digest below is only an example: it was current in December 2026 and changes with every update of the tag.

```dockerfile
FROM python:3.13-slim@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f
```

The digest guarantees the exact same base on every build. But a pin also freezes the vulnerabilities in it, so **rebuild regularly** and move the pin forward, ideally with a tool such as Dependabot or Renovate opening the update for you. Find the current digest with `docker images --digests` or `docker buildx imagetools inspect python:3.13-slim`.

## Debugging an image with no shell

- **docker debug** (Docker Desktop) attaches a toolbox shell to any container or image, even distroless ones.
- On any Docker host, run a **sidecar** that shares the container's namespaces and brings its own tools:

```bash
docker run --rm -it --network container:api --pid container:api nicolaka/netshoot
```

The sidecar sees the same network and processes as `api`, with tools such as `curl`, `dig` and `ss`.

## Choosing

| Situation | Good choice |
|---|---|
| Builder stage that compiles dependencies | Full image |
| Python or Node.js runtime, safest default | Slim |
| Smallest image, all dependencies support musl | Alpine |
| Fewest tools for an attacker | Distroless or a hardened image |
| Static Go or Rust binary | scratch or distroless |

## Try it

1. Pull `python:3.13`, `python:3.13-slim` and `python:3.13-alpine`.
2. Compare them with `docker images python`.
3. Run `docker run --rm python:3.13-slim python -c "import platform; print(platform.libc_ver())"` and see `glibc`.
4. Run the same with `python:3.13-alpine` and see an empty result, because Alpine uses musl instead.
5. Clean up: `docker rmi python:3.13 python:3.13-slim python:3.13-alpine`.

## Common mistakes

- Shipping the full image as the runtime because it "just works".
- Switching to Alpine and hitting slow source builds or subtle musl differences in production.
- Pinning a digest and never updating it.
- Choosing distroless without a plan for debugging.
- Forgetting CA certificates in `scratch`, so HTTPS calls fail.

## Key terms

- **Base image**: the image named in `FROM`; everything else is built on it.
- **Slim**: a reduced Debian-based variant without compilers.
- **musl libc**: the small C library Alpine uses instead of glibc.
- **Distroless**: a runtime-only image with no shell or package manager.
- **Docker Hardened Images (DHI)**: minimal, near-zero-CVE images; free as DHI Community from `dhi.io`.
- **Digest pin**: `image@sha256:...`, which always means the same image content.
