# Multi-stage builds: build tools out, app in

You check the size of your new API image and it is well over a gigabyte. The app itself is a few hundred kilobytes of code. The rest is a full operating system, compilers, package caches and build tools that the app needed once, while it was being built, and never again. Every one of those extra files is pulled on every deploy and scanned on every check, and each one could carry a vulnerability. A **multi-stage build** lets you build with everything and ship only what runs.

## The problem: build tools in the runtime image

A single-stage Dockerfile carries everything from its build into the final image:

- compilers and headers (`gcc`, `build-essential`, `*-dev` packages) needed to compile some dependencies;
- package manager caches, such as pip's download cache;
- source files, test tools and other leftovers.

Bigger images are slower to push and pull, cost more storage, and widen the **attack surface**: every extra program is something an attacker could use, and something a scanner will flag.

## How a multi-stage build works

A Dockerfile can have several `FROM` lines. Each one starts a new **stage**, and you can name it with `AS`:

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.13-slim AS builder
RUN python -m venv /venv
COPY requirements.txt .
RUN /venv/bin/pip install -r requirements.txt

FROM python:3.13-slim
WORKDIR /app
COPY --from=builder /venv /venv
COPY app/ app/
ENV PATH="/venv/bin:$PATH"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Only the **last stage** becomes the image (unless you choose another with `--target`). `COPY --from=builder` copies files out of an earlier stage, so the runtime image gets the finished **virtual environment**, a self-contained folder of installed Python packages, and nothing else from the builder: no pip cache, no compilers, no build leftovers.

Think of it as cooking in the kitchen and serving only the plate, not the pots.

## A Python pattern

For Python, two patterns are common:

- **Virtual environment**: create `/venv` in the builder, install into it, copy `/venv` into a slim runtime and put `/venv/bin` first on `PATH`, as above.
- **Wheels**: run `pip wheel` in the builder to produce `.whl` files, copy them over and install them in the runtime without network access.

The builder can use a bigger image with compilers (`python:3.13`) when a dependency must be compiled, while the runtime stays slim. Use the same Python version in both stages, because a virtual environment is tied to the interpreter that made it.

## Static binaries: scratch and distroless

Languages that compile to one static binary, such as Go and Rust, shrink furthest:

```dockerfile
# syntax=docker/dockerfile:1
FROM golang:1 AS build
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 go build -o /hello .

FROM scratch
COPY --from=build /hello /hello
ENTRYPOINT ["/hello"]
```

`scratch` is an empty image: the final image is the binary and nothing else, a few megabytes. When the program needs CA certificates, time zone data or a non-root user, a **distroless** base image provides just those, still with no shell or package manager.

## Building one stage with --target

`--target` stops the build at a named stage:

```bash
docker build --target builder -t shop-api:build .
```

That is useful for a `test` stage that adds test tools and runs the tests, or a `dev` stage with extra debugging tools, all in the same Dockerfile. BuildKit, the default builder, also **skips stages the target doesn't need**, so a test stage costs nothing in a normal production build.

## Measuring before and after

Measure every change instead of guessing:

```bash
docker images shop-api
docker history shop-api:multi
```

With Docker Engine 29's default containerd image store, `docker images` shows two sizes: **DISK USAGE**, the space the image takes on this machine including its unpacked layers, and **CONTENT SIZE**, the compressed size that is pushed and pulled. Compare like with like. `docker history` lists each layer with its size, which tells you which instruction added the weight.

How much a multi-stage build saves depends on what the build needed. If every dependency installs from a prebuilt wheel, the gain over a careful single-stage slim image is small, and the base image matters more. When a build needs compilers, headers or a full SDK, the savings are large.

## Try it

1. Save the Python Dockerfile above next to a small app with a `requirements.txt`.
2. Build it with `docker build -t shop-api:multi .` and note the sizes in `docker images shop-api`.
3. Build only the first stage with `docker build --target builder -t shop-api:build .` and compare.
4. Run `docker history shop-api:multi` and find the layer that holds `/venv`.
5. Clean up: `docker rmi shop-api:multi shop-api:build`.

## Common mistakes

- Copying the whole builder filesystem (`COPY --from=builder / /`) instead of only the results.
- Using different Python versions in the builder and runtime stages.
- Forgetting to put the copied virtual environment on `PATH`.
- Leaving test tools in the final stage instead of a separate `test` target.
- Comparing DISK USAGE of one image with CONTENT SIZE of another.

## Key terms

- **Stage**: a part of a Dockerfile that starts with `FROM`; can be named with `AS`.
- **COPY --from**: copies files from an earlier stage (or another image) into the current one.
- **--target**: builds the Dockerfile only up to the named stage.
- **Attack surface**: everything in an image that an attacker could use or that could contain a vulnerability.
- **scratch**: an empty base image, for static binaries.
- **Distroless**: minimal images with a runtime but no shell or package manager.
