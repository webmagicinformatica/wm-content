# Artifact repositories at scale: AWS CodeArtifact, Amazon S3 and Amazon ECR replication and pull through cache

Forty teams build software in twenty AWS accounts. Every build downloads packages straight from the public internet, one day a popular registry is slow and half the builds time out, and nobody can say which version of a library is running in production. Artifact repositories fix this: one controlled place for packages, build outputs and images, close to where they are used.

## Three kinds of artifact

| Artifact | Typical store | Examples |
|---|---|---|
| Language packages | **AWS CodeArtifact** | npm, PyPI, Maven, NuGet, Cargo and generic packages |
| Build outputs and bundles | **Amazon S3** | zip files, Lambda packages, CloudFormation templates, reports |
| Container images | **Amazon ECR** | Docker and OCI images, Helm charts |

## AWS CodeArtifact

- A **domain** groups repositories and stores each package asset once, even if many repositories contain it. Most organizations use one domain.
- **Repositories** hold packages for a team or purpose, and can have **upstream repositories**. When a package isn't in a repository, CodeArtifact asks its upstreams in order.
- One repository can have an **external connection** to a public registry such as `public:npmjs` or `public:pypi`. The first request fetches the package from the internet and keeps a copy, so later builds don't depend on the public registry. A common pattern is a `pypi-store` repository with the external connection, used as the upstream of every team repository.
- **Authentication**: `aws codeartifact login --tool pip` (or `npm`, `twine`, `dotnet`) configures the tool with an authorization token. The token lasts 12 hours by default.
- **Cross-account access**: a **domain policy** and **repository policies** let roles from other accounts read or publish.
- **Package origin controls** decide whether a package name can be published directly, fetched from upstream, or both. Blocking upstream for your internal package names stops **dependency substitution** (someone publishing a package with your internal name to a public registry).

## Amazon S3 as an artifact store

- Turn on **versioning**, and put an immutable build number or commit ID in each key (`builds/orders-api/1.8.0+a1b2c3d/app.zip`).
- Encrypt with AWS KMS, and use a bucket policy to give deploy roles read-only access.
- Use **lifecycle rules** to expire old builds or move them to cheaper storage classes after a few weeks.

## Amazon ECR at scale

- **Replication**: registry-level rules copy images to other Regions and other accounts automatically, filtered by repository name prefix, so each Region pulls locally.
- **Repository creation templates** set encryption, tag mutability, lifecycle and permissions for repositories created automatically by replication or pull through cache.
- **Pull through cache**: rules that let you pull images from upstream registries (such as Docker Hub, Quay, GitHub Container Registry or another ECR registry) through your private registry. ECR caches them and keeps them in sync, so builds and clusters avoid public rate limits. Upstreams that need sign-in use credentials stored in AWS Secrets Manager.
- **Immutable tags** stop a tag such as `1.8.0` from being overwritten. **Lifecycle policies** expire untagged images and old builds. **Repository policies** let other accounts pull.

## Lifecycle: build once, promote

The safest artifact flow builds once, stores the result with an immutable version, and promotes **the same artifact** through test and production. Rebuilding for production means production runs something that was never tested.

## Try it

1. In the CodeArtifact console, create a domain `lab-domain` and a repository `lab-python` with an upstream repository that has an external connection to PyPI.
2. In AWS CloudShell, run `aws codeartifact login --tool pip --domain lab-domain --repository lab-python` and install a small package.
3. Open the upstream repository and see the cached package.
4. Clean up: delete both repositories, then the domain.

## Exam tips

- "Builds must not depend on the public internet for packages" or "cache public packages centrally": **CodeArtifact** with an **external connection** in an upstream repository.
- "Prevent someone publishing a public package with our internal name": **package origin controls** blocking upstream.
- "Pull container images in every Region quickly": **ECR cross-Region replication**; "avoid Docker Hub rate limits": **ECR pull through cache**.
- "Stop tags being overwritten": **immutable tags**; "clean up old images": **lifecycle policies**.

## Key terms

- **Domain (CodeArtifact)**: a container for repositories that stores each asset once.
- **Upstream repository**: a repository CodeArtifact checks when a package is missing.
- **External connection**: a link from a repository to a public package registry.
- **Pull through cache**: an ECR rule that caches images from an upstream registry.
