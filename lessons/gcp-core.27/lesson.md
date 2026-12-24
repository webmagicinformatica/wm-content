# Building and storing images: Cloud Build and Artifact Registry

A developer builds a container image on their laptop and pushes it to a public registry so the team can deploy it. It works, until the laptop's Docker version differs from everyone else's, the image is public by mistake, and nobody knows which build is running in production. A better pattern is a factory and a warehouse: **Cloud Build** is the factory that builds and packs the image, and **Artifact Registry** is the warehouse that stores it, with access control, where Cloud Run and GKE can collect it.

## Artifact Registry: the warehouse

**Artifact Registry** stores **container images** and **language packages**: Maven, npm, Python, Go, apt and yum. It replaces Container Registry, which has been shut down, so all new work uses Artifact Registry.

- **Repositories** hold artifacts of one format, such as Docker. Each repository has a **location**: a region such as `us-central1`, or a multi-region such as `us`.
- **Standard repositories** store your own artifacts.
- **Remote repositories** act as a caching proxy for an upstream source such as Docker Hub or PyPI, so builds don't depend on the public source every time.
- **Virtual repositories** put several repositories behind one address.

### Image paths

A container image in Artifact Registry has this address:

```
REGION-docker.pkg.dev/PROJECT/REPO/IMAGE:TAG
us-central1-docker.pkg.dev/my-project/apps/hello:v1
```

To push or pull with the Docker client, first let Docker use your gcloud credentials for that host:

```bash
gcloud auth configure-docker us-central1-docker.pkg.dev
```

### Access with IAM

Repositories use IAM roles:

- **Artifact Registry Reader** for anything that only pulls: GKE nodes, Cloud Run service agents, developers who run images.
- **Artifact Registry Writer** for anything that pushes: your CI system, such as Cloud Build's service account.
- **Artifact Registry Administrator** for managing repositories.

Grant roles on the repository rather than the whole project where you can, so access stays narrow.

## Cloud Build: the factory

**Cloud Build** runs builds on Google's infrastructure. You send it your source code; it runs steps in containers and can push the result to Artifact Registry. There is nothing to install or maintain, and every build runs in a fresh, managed environment, so results don't depend on anyone's laptop.

Three common ways to build:

- **From a Dockerfile**: `gcloud builds submit --tag IMAGE_PATH` uploads the current directory, builds it with its Dockerfile and pushes the image.
- **With a `cloudbuild.yaml`**: a file listing **steps**, each running in a container image (a builder), for builds that need tests or several stages.
- **With buildpacks**: `gcloud builds submit --pack image=IMAGE_PATH` detects the language and builds an image **without a Dockerfile**.

```yaml
steps:
- name: gcr.io/cloud-builders/docker
  args: ['build', '-t', 'us-central1-docker.pkg.dev/$PROJECT_ID/apps/hello:v1', '.']
images:
- 'us-central1-docker.pkg.dev/$PROJECT_ID/apps/hello:v1'
```

**Triggers** start a build automatically when you push to a branch or open a pull request in GitHub and other connected repositories. The build runs as a service account, which needs the Writer role on the repository it pushes to.

## Keeping the warehouse clean and safe

- **Artifact Analysis** scans images for known vulnerabilities in OS packages and language libraries, and shows findings next to each image.
- **Cleanup policies** delete old images automatically, for example untagged images or versions older than a set age, while keeping the most recent ones. This controls storage cost.

## Worked example

A team stores images in a Docker repository called `apps` in `us-central1`. Developers push code to GitHub; a Cloud Build trigger builds each commit and pushes the image. Cloud Run and a GKE cluster in the same project pull it.

```bash
gcloud artifacts repositories create apps \
    --repository-format=docker --location=us-central1
gcloud builds submit --tag us-central1-docker.pkg.dev/my-project/apps/hello:v1
gcloud artifacts docker images list us-central1-docker.pkg.dev/my-project/apps
```

The first command creates the repository. The second uploads the current directory, builds it from its Dockerfile in Cloud Build and pushes `hello:v1`. The third lists the images in the repository, with their digests and creation times.

## Try it

1. In Cloud Shell, make a folder with a `Dockerfile` containing two lines: `FROM nginx:alpine` and `RUN echo hello > /usr/share/nginx/html/index.html`.
2. Enable the APIs: `gcloud services enable artifactregistry.googleapis.com cloudbuild.googleapis.com`.
3. Create a repository: `gcloud artifacts repositories create demo --repository-format=docker --location=us-central1`.
4. Build and push: `gcloud builds submit --tag us-central1-docker.pkg.dev/PROJECT_ID/demo/hello:v1` (replace `PROJECT_ID`).
5. Open **Artifact Registry** in the console, open the image, and look at its vulnerability findings.
6. Clean up: `gcloud artifacts repositories delete demo --location=us-central1`.

## Exam tips

- Container Registry is shut down: store images and packages in Artifact Registry.
- Image paths follow `REGION-docker.pkg.dev/PROJECT/REPO/IMAGE:TAG`.
- Pullers need Artifact Registry Reader; CI that pushes needs Writer.
- `gcloud builds submit --tag` builds from a Dockerfile; `cloudbuild.yaml` defines multi-step builds; triggers build on each push.

## Key terms

- **Repository**: a location-bound store for one artifact format.
- **Remote repository**: a caching proxy for an upstream registry.
- **Build step**: one container that runs part of a Cloud Build build.
- **Buildpacks**: build images from source without a Dockerfile.
- **Cleanup policy**: rules that delete old artifacts.
