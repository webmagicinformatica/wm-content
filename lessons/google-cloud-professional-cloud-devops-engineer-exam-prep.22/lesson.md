# SLSA, build provenance and IAM per environment

An image is running in production. It passed its scan and it carries a signature. But can you prove which source commit it was built from, on which build system, from which build configuration? If an attacker built a lookalike image on their own laptop, would anything notice? **Build provenance** answers those questions, and the **SLSA** framework tells you how much you can trust the answer.

## The SLSA framework

SLSA (Supply-chain Levels for Software Artifacts, said "salsa") is an open framework from the Open Source Security Foundation (OpenSSF). It describes increasing levels of protection against tampering. Version 1.0 defines a **build track** with these levels:

| Level | Requirement | What it protects against |
|---|---|---|
| Build L0 | Nothing | Nothing |
| Build L1 | Provenance exists, describing how the artifact was built | Mistakes; you can see how it was made |
| Build L2 | A hosted build platform generates and **signs** the provenance | Tampering after the build |
| Build L3 | A **hardened** build platform: builds are isolated from each other and build steps can't reach the signing keys | Tampering during the build, even by a build step |

Newer versions of the specification add further tracks, such as one for source code. Check the current specification for the details.

## What provenance records

Provenance is a signed document about one artifact. It records:

- the **subject**: the artifact's digest, such as `sha256:...`
- the **builder ID**: which build platform produced it
- the **build type** and **external parameters**: the source repository, the commit, the build configuration file
- the **resolved dependencies** and materials used, and a build or invocation ID
- start and finish **timestamps**

It proves where and how an artifact was built. It does not prove that the code is correct or free of vulnerabilities.

## Cloud Build provenance and security insights

Cloud Build generates signed provenance for the container images listed in a build's `images` field, and for some other artifact types (check the current documentation). Google describes container builds in Cloud Build as meeting SLSA Build Level 3. To make the build fail when provenance can't be produced, request verified builds:

```yaml
images:
  - us-central1-docker.pkg.dev/$PROJECT_ID/my-repo/my-app:$SHORT_SHA
options:
  requestedVerifyOption: VERIFIED
```

Read the provenance of an image:

```bash
gcloud artifacts docker images describe \
  us-central1-docker.pkg.dev/$PROJECT_ID/my-repo/my-app@sha256:DIGEST \
  --show-provenance --format=json
```

Look for the builder ID, the source (a Git commit for triggered builds, or a Cloud Storage archive for builds submitted from a laptop), and the build ID.

In the console, a build's page in Cloud Build has a **security insights** panel: the SLSA level, vulnerabilities in the image, its dependencies and its build details. Google has grouped these supply chain features under the name Software Delivery Shield; names and console labels change, so check the current documentation.

## Verifying provenance before deploy

Provenance only helps if something checks it. Before deploying, confirm that:

- the builder ID is the build platform you trust, not an unknown system
- the source repository is yours and the commit is on a protected branch
- the subject digest matches the image you are about to deploy

You can check provenance in a pipeline step, with an open-source verifier such as `slsa-verifier`, or with Binary Authorization policies that check how an image was built. Check the current documentation for which checks each platform supports.

## IAM policies based on environment

The same identity should not be able to change staging and production. A common layout:

| | Staging project | Production project |
|---|---|---|
| Deployer | `deploy-staging` service account | `deploy-prod` service account, used only by the pipeline |
| Promotion | Automatic after tests | Requires approval (`roles/clouddeploy.approver` for release managers) |
| People | Developers may deploy and debug | Viewer roles only; no human write access |
| Images | CI writes to Artifact Registry | Runtime only reads, by digest |
| Emergencies | Not needed | Time-limited elevated access, for example with Privileged Access Manager, logged and reviewed |

Separate **projects** per environment make this simple: IAM, quotas, budgets and audit logs are separate by default. In Cloud Deploy, each target can use its own execution service account.

## SBOMs and dependency insights

A **software bill of materials (SBOM)** lists every component and version inside an artifact. When a new vulnerability is announced, an SBOM tells you in minutes which images contain the affected package. Artifact Analysis can generate an SBOM for an image in Artifact Registry in the SPDX format:

```bash
gcloud artifacts sbom export \
  --uri=us-central1-docker.pkg.dev/$PROJECT_ID/my-repo/my-app:v1
```

The security insights panel also shows the dependencies found in a build.

## Try it

1. In a project where Cloud Build has pushed an image, run the `describe ... --show-provenance` command on it.
2. Find the builder ID, the source and the build ID in the output.
3. In the console, open **Cloud Build > History**, open the same build and find its **security insights**.
4. Write down whether the source is a Git commit or an uploaded archive, and what that means for trust.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Prove where and how an image was built" points to build provenance; "only deploy images built by our trusted pipeline" adds verification before deploy.
- SLSA Build L2 needs signed provenance from a hosted platform; L3 adds a hardened, isolated build platform.
- Provenance is not a vulnerability scan; you need both.
- Separate projects and separate deployer service accounts per environment, with approval for production and no human write access there.
- An SBOM answers "which of our images contain this vulnerable package?"

## Key terms

- **SLSA**: Supply-chain Levels for Software Artifacts, a framework of levels against tampering.
- **Build provenance**: a signed record of how, where and from what an artifact was built.
- **Builder ID**: the identity of the build platform in the provenance.
- **Security insights**: the console panel showing SLSA level, vulnerabilities and dependencies.
- **SBOM**: a software bill of materials, listing an artifact's components.
