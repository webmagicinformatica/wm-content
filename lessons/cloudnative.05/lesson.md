# Cloud native application delivery: CI/CD pipelines and container builds

A developer merges a one-line fix. Twenty minutes later it is running in production, and anyone can tell exactly which commit is live and how to undo it. That is what a good delivery pipeline gives you. Without one, someone builds an image on a laptop, pushes it as `latest`, and nobody is sure what is running.

## The path from commit to cluster

Most cloud native pipelines follow the same path:

1. A developer pushes a **commit** to Git.
2. **Continuous integration (CI)** builds the code and runs the tests.
3. The pipeline builds a **container image** and scans it for known vulnerabilities.
4. It pushes the image to a **registry** with a unique tag (such as the commit SHA) and records its digest.
5. The Kubernetes **manifests** are updated to point at the new image.
6. **Continuous delivery (CD)** deploys the change to the cluster.

Each step is automated, so every change takes the same tested route.

## CI, continuous delivery and continuous deployment

These three terms are easy to mix up:

| Term | What it means |
|---|---|
| Continuous integration | Every change is merged often, then built and tested automatically. |
| Continuous delivery | Every change that passes is ready to release; a person approves the release to production. |
| Continuous deployment | Every change that passes goes to production automatically, with no manual approval. |

The difference between the last two is one manual approval step.

## Building images in pipelines

- A **Dockerfile** describes the image. A **multi-stage build** compiles the app in one stage and copies only the result into a small runtime image, so the final image is smaller and has no compilers or build tools.
- **BuildKit** is the modern build engine behind `docker build`, with better caching and parallel steps.
- **Cloud Native Buildpacks** (a CNCF incubating project) build an image straight from source code with no Dockerfile, detecting the language and adding a suitable runtime.
- Pipelines that run inside Kubernetes often can't use a Docker daemon. Builders that don't need a Docker daemon, such as **Buildah** or **BuildKit**, run as an ordinary container and build images without one.

A multi-stage Dockerfile for a Go service:

```dockerfile
FROM golang:1.27 AS build
WORKDIR /src
COPY . .
RUN CGO_ENABLED=0 go build -o /app .

FROM gcr.io/distroless/static-debian13
COPY --from=build /app /app
ENTRYPOINT ["/app"]
```

## Tag images so every deploy is traceable

Never deploy `:latest`. The same tag can point at different images over time, so you can't tell what is running or roll back to a known version. Tag each image with the **commit SHA** or a **semantic version** such as `1.4.2`. For the strongest guarantee, deploy by **digest** (`@sha256:...`), which identifies exactly one image and can never change.

## Push-based and pull-based CD

| | Push-based CD | Pull-based CD (GitOps) |
|---|---|---|
| Who deploys | The pipeline runs `kubectl` or `helm` against the cluster | An agent inside the cluster pulls the desired state from Git |
| Credentials | The pipeline holds cluster credentials | The cluster only needs read access to Git |
| Drift | Not noticed until the next deploy | The agent detects and can correct it |

In GitOps, CI ends when it commits the new image tag to the manifests in Git; the agent deploys it.

## Pipeline tools

- **GitHub Actions**, **GitLab CI** and **Jenkins**: general-purpose pipeline tools.
- **Tekton**: Kubernetes-native pipelines, where Tasks and Pipelines are Kubernetes resources. It is a CD Foundation project.
- **Argo Workflows**: runs multi-step workflows as Pods in the cluster. It is part of the Argo project.

## Security gates before deploy

A pipeline is the right place to stop bad images:

- **Image scanning** for known vulnerabilities (CVEs) in the image's packages.
- An **SBOM** (software bill of materials): a list of everything inside the image.
- **Signing** with **Sigstore cosign**, so the cluster can verify, at admission, that an image came from your pipeline and wasn't changed.

## Worked example

The core of a pipeline's build job, written as shell commands:

```bash
TAG=$(git rev-parse --short HEAD)
IMAGE=registry.example.com/my-org/octo-app

docker build -t "$IMAGE:$TAG" .
docker push "$IMAGE:$TAG"

# Sign the exact image by digest
DIGEST=$(docker inspect --format='{{index .RepoDigests 0}}' "$IMAGE:$TAG")
cosign sign --yes "$DIGEST"

# Push-based deploy (a GitOps pipeline would commit the new tag to Git instead)
kubectl set image deployment/octo-app octo-app="$IMAGE:$TAG"
```

The tag ties the image to one commit, the signature proves where it came from, and the deploy step is the only part that differs between push and pull.

## Try it

You need Docker, kind and kubectl.

1. Create a cluster: `kind create cluster --name ci-demo`.
2. In an empty folder, create `index.html` with the text `v1` and a `Dockerfile` with two lines: `FROM nginx:1.29-alpine` and `COPY index.html /usr/share/nginx/html/`.
3. Build and load the image: `docker build -t octo-app:v1 .` then `kind load docker-image octo-app:v1 --name ci-demo`.
4. Deploy it: `kubectl create deployment octo-app --image=octo-app:v1`.
5. Change `index.html` to `v2`, build and load `octo-app:v2`, then run `kubectl set image deployment/octo-app octo-app=octo-app:v2`.
6. Run `kubectl rollout history deployment/octo-app` and `kubectl rollout undo deployment/octo-app`: the tag tells you exactly what you are going back to.
7. Clean up: `kind delete cluster --name ci-demo`.

## Exam tips

- Exam questions often test the difference between continuous delivery (a manual approval before production) and continuous deployment (fully automatic).
- Tag images by commit SHA or version, or deploy by digest, never `latest`: deploys must be traceable and reversible.
- Push-based CD needs cluster credentials in the pipeline; pull-based CD (GitOps) uses an agent inside the cluster.
- Tekton is a Kubernetes-native pipeline tool; Buildpacks build images without a Dockerfile.

## Key terms

- **CI**: building and testing every change automatically.
- **CD**: delivering or deploying tested changes automatically.
- **Registry**: a service that stores and serves container images.
- **Digest**: a content hash that identifies one exact image.
- **Multi-stage build**: a Dockerfile that builds in one stage and ships a smaller final stage.
- **SBOM**: a software bill of materials listing what an image contains.
