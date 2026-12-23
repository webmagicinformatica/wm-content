# Container images for Kubernetes: Dockerfiles, multi-stage builds and non-root images

Your Go service builds fine, but the image is 900 MB, it runs as root, and the cluster's security policy refuses to start it. None of that is Kubernetes' fault: it comes from the Dockerfile. A few habits in how you write the Dockerfile give you an image that is small, starts fast, and runs as a normal user, which is what a Kubernetes cluster expects.

## The instructions that matter

A Dockerfile is a list of instructions. Each one that changes files adds a **layer** to the image.

| Instruction | What it does |
|---|---|
| `FROM` | The base image to start from, for example `golang:1.25` or `python:3.13-slim` |
| `WORKDIR` | The working directory for the instructions after it and for the running container |
| `COPY` | Copies files from the build context (your folder) into the image |
| `RUN` | Runs a command at build time, for example installing packages |
| `ENV` | Sets an environment variable in the image |
| `EXPOSE` | Documents the port the app listens on; it opens nothing by itself |
| `USER` | The user the container runs as |
| `ENTRYPOINT` | The program that always runs |
| `CMD` | Default arguments for the entrypoint, or the default command when there is no entrypoint |

## ENTRYPOINT, CMD and Kubernetes

When both are set, the container runs `ENTRYPOINT` followed by `CMD` as its arguments. Kubernetes can override both from the Pod spec:

- `command` in the container spec **replaces** `ENTRYPOINT`.
- `args` **replaces** `CMD`.

So an image with `ENTRYPOINT ["/app"]` and `CMD ["--port=8080"]` can be started on another port with `args: ["--port=9090"]`, without rebuilding the image. Use the exec form (a JSON array) for both, so the program receives signals directly and shuts down cleanly when Kubernetes stops the Pod.

## Multi-stage builds

A build needs compilers, package managers and source code. The running app needs none of them. A **multi-stage build** uses one stage to build and a second, much smaller stage to run, and copies only the result across:

```dockerfile
FROM golang:1.25 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -o /out/app .

FROM gcr.io/distroless/static-debian12
COPY --from=build /out/app /app
USER 10001
EXPOSE 8080
ENTRYPOINT ["/app"]
```

The final image holds the binary and almost nothing else. It is smaller, faster to pull onto a node, and has far fewer packages that could have vulnerabilities. The same idea works for other languages: build a Python wheel or a Node.js bundle in one stage and copy it into a `-slim` image.

## Run as a non-root user

Containers run as root unless the image or the Pod says otherwise. Add a numeric `USER` (for example `USER 10001`) as late as possible in the Dockerfile. A numeric ID matters: a Pod with `securityContext.runAsNonRoot: true` can only verify that the user is not root when the image's user is a number. Clusters that enforce the **restricted** Pod Security Standard reject containers that may run as root, so a non-root image is ready for them. If the app must write files, give that user a writable directory, or mount a volume there.

## Make builds fast with layer caching

The builder reuses a cached layer when the instruction and its inputs haven't changed. Order the Dockerfile from what changes least to what changes most: copy the dependency files (`go.mod`, `requirements.txt`, `package.json`) and install dependencies **before** copying the source. Then a code change rebuilds only the last few layers. Add a `.dockerignore` file listing `.git`, build output and local secrets, so they never enter the build context or the image.

## Tags and digests

A tag such as `app:1.4.2` is a name that can be moved to a different image. `latest` is just a tag, and it moves all the time. A **digest** (`app@sha256:...`) identifies one exact image and never changes. For a Pod spec, use a specific version tag, or a digest when you need to be certain which image runs.

## Modifying an existing image

Two common tasks: change a Dockerfile you are given (for example add an `ENV`, change the base image tag or the `USER`), or build a new image `FROM` an existing one and add a file or a setting. In both cases, rebuild with a new tag, so you can tell the new image from the old.

## Try it

1. Write the two-stage Dockerfile above for a small Go program that listens on port 8080 (or adapt it to Python with `python:3.13-slim`).
2. Build it with `docker build -t app:1.0 .` and compare its size with the builder image in `docker images`.
3. Run `docker run --rm app:1.0 id -u` if your base image has `id`, or check `docker image inspect app:1.0 --format '{{.Config.User}}'`: it should print `10001`.
4. Add `ENV APP_COLOR=blue`, rebuild as `app:1.1`, and inspect the environment with `docker image inspect`.
5. Clean up: `docker rmi app:1.0 app:1.1`.

## Exam tips

- Know which Kubernetes field overrides which Dockerfile instruction: `command` replaces `ENTRYPOINT`, `args` replaces `CMD`.
- When a task asks you to change a Dockerfile, change only what it asks, then rebuild with the exact tag it names.
- A numeric `USER` makes `runAsNonRoot: true` work; a user name can't be checked by the kubelet.
- `EXPOSE` doesn't publish anything; the Service and the container's real listening port do.

## Key terms

- **Layer**: a set of file changes created by one Dockerfile instruction; layers are cached and shared.
- **Multi-stage build**: a Dockerfile with several `FROM` stages, where only the last stage becomes the image.
- **Distroless image**: a minimal base image with no shell or package manager.
- **Digest**: the content hash that identifies one exact image.
