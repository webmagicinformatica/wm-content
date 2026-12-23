# Container images for deployment: Dockerfiles, Amazon ECR, tags, scanning and lifecycle policies

Production is running `myapp:latest`. Which code is that? Nobody is sure, because `latest` was pushed three times today. A container image is only a good deployment artifact if it is small, safe, and named so you always know exactly what is running.

## A Dockerfile for deployment

Good deployable images share a few habits:

- start from a **small base image** (a slim or minimal distribution, or an AWS base image);
- use a **multi-stage build**: compile and test in one stage, copy only the result into a clean final stage;
- run as a **non-root user**;
- run **one process** per container, and keep secrets out of the image.

```dockerfile
FROM node:22 AS build
WORKDIR /src
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build && npm prune --omit=dev

FROM node:22-slim
WORKDIR /app
COPY --from=build /src/dist ./dist
COPY --from=build /src/node_modules ./node_modules
USER node
CMD ["node", "dist/server.js"]
```

## Pushing to Amazon ECR

**Amazon Elastic Container Registry (ECR)** stores private images per account and Region. Docker logs in with a short-lived token from the AWS CLI:

```bash
aws ecr get-login-password --region us-east-1 \
  | docker login --username AWS --password-stdin 111122223333.dkr.ecr.us-east-1.amazonaws.com
docker build -t myapp .
docker tag myapp:latest 111122223333.dkr.ecr.us-east-1.amazonaws.com/myapp:3f9c2ab
docker push 111122223333.dkr.ecr.us-east-1.amazonaws.com/myapp:3f9c2ab
```

The IAM identity needs `ecr:GetAuthorizationToken` plus push or pull actions on the repository. To let another account pull, add a **repository policy**.

## Tags and digests

- **Immutable tags** such as a commit SHA or a version (`3f9c2ab`, `1.4.2`) always mean the same image.
- **Mutable tags** like `latest` move, so two deployments of "the same tag" can run different code.
- Turn on **tag immutability** for a repository so a tag can't be overwritten.
- Every image also has a **digest** (`sha256:...`). Deploying by digest is the most exact reference.

## Image scanning

- **Basic scanning** checks the operating system packages for known vulnerabilities, on push or on demand.
- **Enhanced scanning** uses **Amazon Inspector** to scan continuously, including programming-language packages, and to re-check images when new vulnerabilities are published.

Findings appear in the console and as Amazon EventBridge events, so a pipeline can stop on critical findings.

## Lifecycle policies

Repositories grow with every build. A **lifecycle policy** expires images by rule, for example:

- expire **untagged** images older than 14 days;
- keep only the last 30 images tagged with a `release-` prefix.

Rules are evaluated by priority, and you can preview the result before applying.

## More ECR features

- **Pull-through cache** rules mirror images from public registries (such as Amazon ECR Public or Docker Hub) into your private registry, so builds don't depend on outside rate limits.
- **Amazon ECR Public** hosts public images.
- **Replication** copies images to other Regions or accounts.

## Building in a pipeline

AWS CodeBuild builds images when **privileged mode** is turned on in the project. For Graviton (arm64) targets, build on an arm64 build environment or build a **multi-architecture** image with a manifest list, so one tag serves both x86_64 and arm64.

## Worked example

A team switches from `latest` to commit-SHA tags with tag immutability on. Their pipeline builds in CodeBuild, pushes `myapp:<sha>`, waits for the enhanced scan, and fails on critical findings. A lifecycle policy expires untagged images after 14 days. When an incident happens, the running task definition shows the exact SHA, and rollback means deploying the previous tag.

## Try it

1. Create a private repository `dev-images` in us-east-1 with tag immutability turned on, and turn on scan on push in the private registry's scanning settings.
2. On a machine with Docker (or a CodeBuild project in privileged mode), build a small image, tag it with a short SHA and push it. Read the scan results.
3. Add a lifecycle rule that expires untagged images after 1 day, and preview it.
4. Clean up: delete the repository with `aws ecr delete-repository --repository-name dev-images --force`.

## Exam tips

- "Which version is running?": use **immutable tags** (commit SHA) and tag immutability, or deploy by **digest**.
- Repository filling up with old images: **lifecycle policy**.
- Continuous vulnerability scanning including language packages: **enhanced scanning with Amazon Inspector**.
- Docker in CodeBuild needs **privileged mode**; cross-account pulls need a **repository policy**.

## Key terms

- **Multi-stage build**: a Dockerfile with separate build and runtime stages.
- **Tag immutability**: a repository setting that stops tags being overwritten.
- **Digest**: the content hash that identifies an image exactly.
- **Lifecycle policy**: rules that expire images automatically.
