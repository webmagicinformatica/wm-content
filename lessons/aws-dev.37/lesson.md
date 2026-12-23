# AWS CodeBuild and AWS CodeArtifact: buildspec, phases, artifacts, caching and packages

Builds take 12 minutes, and 8 of them are spent downloading the same packages from the internet. Sometimes the public registry is slow and the build fails. **AWS CodeBuild** runs your builds in managed containers, and **AWS CodeArtifact** gives them a private, cached package repository, so builds get faster and more reliable.

## The buildspec

CodeBuild follows a `buildspec.yml` file in the root of your source:

```yaml
version: 0.2
env:
  variables:
    STAGE: test
  parameter-store:
    API_URL: /myapp/test/api-url
  secrets-manager:
    NPM_TOKEN: prod/npm:token
phases:
  install:
    runtime-versions: { nodejs: 22 }
    commands: [npm ci]
  pre_build:
    commands: [npm run lint]
  build:
    commands: [npm test, npm run build]
  post_build:
    commands: [echo "Build finished"]
reports:
  unit-tests:
    files: [junit.xml]
    file-format: JUNITXML
artifacts:
  files: ['**/*']
  base-directory: dist
cache:
  paths: ['/root/.npm/**/*']
```

- **Phases** run in order: `install`, `pre_build`, `build`, `post_build`. If a command fails, the phase fails; `post_build` still runs after a failed `build`, so check `CODEBUILD_BUILD_SUCCEEDING` there before doing anything that assumes success.
- **env** sets plain variables, and pulls values from **Parameter Store** and **Secrets Manager** at build time, so secrets never sit in the buildspec.
- **artifacts** names the files to upload, usually to Amazon S3 or as the output of a pipeline stage.
- **reports** publish test and code coverage reports in the console.

## Build environments

- **Managed images** for Amazon Linux and Ubuntu with common runtimes, or your own image from Amazon ECR.
- **Compute types** from small to large, on x86 or arm64, plus **Lambda compute** for fast small builds that don't need Docker.
- **Privileged mode** is required to run Docker commands, for example to build container images.
- A build can run inside your **VPC** to reach private resources, such as a test database.

## The service role

The CodeBuild **service role** is what the build can do. Typical needs: write CloudWatch Logs, read the source and write artifacts in S3, read parameters and secrets (and decrypt with their KMS keys), and push to ECR if it builds images. Most "AccessDenied" build errors are missing permissions here.

## Caching

- **Local cache** keeps Docker layers, source or custom paths on the build host; fast, but only when the next build lands on the same host.
- **Amazon S3 cache** stores the cache paths in a bucket and restores them on any build.

## AWS CodeArtifact

CodeArtifact is a managed repository for npm, PyPI, Maven, NuGet and other package formats.

- A **domain** groups repositories and owns the storage and encryption.
- A **repository** can have **upstream repositories**, including an **external connection** to public npm or PyPI. A package fetched once is cached, so later builds read it from CodeArtifact.
- `aws codeartifact login --tool npm --domain my-domain --repository my-repo` configures npm or pip with an **authorisation token**, valid for 12 hours by default.
- Publish your own internal packages to the same repository.

## Troubleshooting a build

The build log in CloudWatch Logs shows each phase, its status and the failing command's **exit code**. Common causes: a missing permission on the service role, a wrong runtime version, Docker without privileged mode, or a timeout.

## Worked example

The 12-minute build moves its npm installs to CodeArtifact with an external connection to public npm and adds an S3 cache for `/root/.npm`. Installs drop to 90 seconds, and a public registry outage no longer breaks builds, because cached packages are still there.

## Try it

1. In CodeArtifact, create domain `dva-domain` and repository `dva-repo` with an external connection to public npm.
2. In CloudShell, run `aws codeartifact login --tool npm --domain dva-domain --repository dva-repo`, then `npm install lodash` in an empty folder, and see the package appear in the repository.
3. Clean up: delete the repository and the domain, and run `npm config delete registry`.

## Exam tips

- Order of phases: **install, pre_build, build, post_build**.
- Secrets in builds: `env` **parameter-store** or **secrets-manager**, never plain variables.
- Docker in CodeBuild: **privileged mode**.
- Private packages and a cache of public ones: **CodeArtifact** with an **upstream / external connection**.

## Key terms

- **buildspec**: the YAML file that defines a build.
- **Artifact**: the output files a build uploads.
- **Upstream repository**: where CodeArtifact looks for packages it doesn't have.
- **Privileged mode**: a setting that allows Docker inside a build.
