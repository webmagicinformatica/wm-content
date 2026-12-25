# Image scanning and the supply chain: CVEs, Trivy, Docker Scout, SBOMs and signing

Your image passed every test and went to production. A week later a security advisory names a library inside it. Is your image affected? Which images, on which servers? And how would anyone know that the image running in production is the one your pipeline built? Scanning, SBOMs and signatures answer those three questions.

## What a scanner finds

A **CVE** (Common Vulnerabilities and Exposures entry) is a public record of a known security flaw, with an ID such as `CVE-2026-12345` (illustrative). A scanner lists the packages in your image, compares their versions with vulnerability databases and reports matches with:

- a **severity**: LOW, MEDIUM, HIGH or CRITICAL;
- the **installed version** and, when one exists, the **fixed version**;
- where it came from: an **OS package** (from `apt` or `apk`) or a **language dependency** (from `pip`, `npm`, Go modules and so on).

Most findings usually come from the **base image**, not from your code. A full Debian-based image carries hundreds of packages you never use, and each one can have CVEs. That is why the base image choice and regular rebuilds matter more than anything else.

## Trivy

**Trivy** is an open source scanner from Aqua Security. It runs as a single binary or as a container image, so you don't have to install it:

```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
  ghcr.io/aquasecurity/trivy:0.77.0 image --severity HIGH,CRITICAL my-app:1.0
```

Mounting the socket lets Trivy read the local image; you can also scan an image straight from a registry. The flags that turn it into a gate:

| Flag | Effect |
|---|---|
| `--severity HIGH,CRITICAL` | Report only these levels |
| `--ignore-unfixed` | Skip findings with no fixed version yet; you can't act on them today |
| `--exit-code 1` | Exit with code 1 when anything is found, so a script or CI job fails |
| `--format table` / `json` / `sarif` | Output for people, tools or code-scanning dashboards |

`--ignore-unfixed` is a practical choice, not a way to hide risk: it keeps the gate about things you can fix now. Review the unfixed list separately.

## Docker Scout

**Docker Scout** ships with Docker Desktop as a `docker scout` command; on Docker Engine you add it as a CLI plugin. It needs a Docker account sign-in.

- `docker scout quickview my-app:1.0` prints a summary of findings by severity, and the same for the base image.
- `docker scout cves my-app:1.0` lists each CVE and the package it is in.
- `docker scout recommendations my-app:1.0` suggests a newer or smaller base image and shows how many findings the change would remove.

The recommendations are the useful part: they point at the change that removes the most findings for the least work.

## SBOMs and provenance

An **SBOM** (software bill of materials) is the ingredients label of an image: every package and version inside it, in a standard format such as **SPDX** or **CycloneDX**. With an SBOM stored next to the image, you can answer "are we affected?" for a new advisory without rebuilding anything.

BuildKit can create one during the build and attach it to the image as an **attestation**, together with a **provenance** attestation that records how the image was built: the source, the build arguments and the builder.

```bash
docker buildx build --sbom=true --provenance=mode=max -t registry.example.com/my-app:1.0 --push .
```

Attestations are stored in the registry with the image, so this needs a push (or a local OCI export). Trivy (`--format cyclonedx`) and Syft can also generate SBOMs from any image.

## Signing with cosign

A **signature** is the tamper-proof seal. **cosign**, from the Sigstore project, signs an image by its digest and stores the signature in the registry. In CI it can sign **keyless**: the workflow's OIDC identity (for example a GitHub Actions run) gets a short-lived certificate, so there is no private key to protect.

```bash
cosign sign registry.example.com/my-app@sha256:<digest>
cosign verify registry.example.com/my-app@sha256:<digest> \
  --certificate-identity-regexp 'https://github.com/my-org/octo-app/' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

Verify before you deploy: if the check fails, the image was not built by your pipeline, or it was changed.

## Fixing findings

1. Update the base image (a newer tag, a slim variant or a hardened image) and rebuild.
2. Update the language dependencies your scanner flagged.
3. Pin versions so the next build is the same, and rebuild regularly so fixes arrive.
4. Scan again and compare.

The same thinking applies to your pipeline: **pin third-party CI actions to a full commit SHA**, so a changed tag cannot slip new code into your build.

## Try it

1. Scan an old base image: `docker run --rm ghcr.io/aquasecurity/trivy:0.77.0 image --severity HIGH,CRITICAL python:3.9-slim`. Note the totals in the summary.
2. Scan a current one: the same command with `python:3.13-slim`. The total is much lower.
3. Add `--ignore-unfixed --exit-code 1` to the second command, run it, then `echo $?`. A `1` means the gate would fail the build; the table shows which packages still have fixes waiting.
4. Clean up: `docker image rm ghcr.io/aquasecurity/trivy:0.77.0`. Trivy read the Python images straight from the registry, so they were never added to your local image list.

## Common mistakes

- Scanning once and never again. New CVEs are published every day; scan on every build and on a schedule.
- Failing builds on every LOW finding. Teams then turn the gate off. Gate on HIGH and CRITICAL with fixes available.
- Fixing CVEs one package at a time instead of changing the base image that brought most of them.
- Signing an image by tag. Sign and verify by digest, because a tag can move.

## Key terms

- **CVE**: a public ID for a known vulnerability.
- **Trivy**: an open source scanner for images, files and configuration.
- **Docker Scout**: Docker's image analysis tool, with base image recommendations.
- **SBOM**: a list of every component in an image, in SPDX or CycloneDX format.
- **Provenance attestation**: a record of how and from what an image was built.
- **cosign**: Sigstore's tool to sign and verify images, keyless in CI.
