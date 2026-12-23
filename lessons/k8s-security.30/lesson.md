# SBOMs for images and clusters: bom, Syft and Trivy

A security advisory lands on a Friday afternoon: one version of a compression library has a serious flaw. Your team runs forty images. Which of them contain that version? Without a list of what is inside each image, you would have to pull and inspect every one. With a **software bill of materials (SBOM)** for each, the answer is a search.

## What an SBOM is

An SBOM is a machine-readable list of the components in a piece of software. For a container image it lists:

- **Packages**: operating system packages and language libraries.
- **Versions** of each.
- **Licences**, where known.
- **Where each came from**: the package manager, a supplier, or a package URL (purl).

An SBOM does not say whether anything is vulnerable. It is an inventory. A scanner compares that inventory with vulnerability databases, today or months later, without needing the image again.

## Why it matters

Images are built from layers you did not write: a base image, operating system packages and many libraries pulled in by your dependencies. Most of the code in a typical image came from someone else. An SBOM makes that visible, so you can:

- Answer "are we affected?" in minutes when a new vulnerability is announced.
- Check licences before you ship.
- Share what is inside your software with customers or auditors who ask for it.
- Compare two builds and see exactly which packages changed.

The best time to create an SBOM is when the image is built, in the pipeline, so it describes exactly what was shipped. Store it next to the image in the registry or with the release.

## Two formats

| Format | Backed by | Typical file |
|---|---|---|
| **SPDX** | The Linux Foundation; an ISO standard | `sbom.spdx` (tag-value) or `sbom.spdx.json` |
| **CycloneDX** | OWASP | `sbom.cdx.json` |

Both list packages and versions. Tools can usually write either, so use the format the task or your organisation asks for.

## Three tools

**bom** is the Kubernetes project's own SBOM tool, and its documentation is allowed in the CKS exam:

```bash
bom generate --image nginx:1.27 --output sbom.spdx           # SPDX tag-value
bom generate --image nginx:1.27 --format json --output sbom.json   # SPDX JSON
bom document outline sbom.spdx                               # a tree of what is inside
```

**Trivy** can write an SBOM instead of a vulnerability report:

```bash
trivy image --format cyclonedx --output sbom.cdx.json nginx:1.27
trivy image --format spdx-json --output sbom.spdx.json nginx:1.27
```

**Syft**, from Anchore, focuses on SBOMs:

```bash
syft nginx:1.27 -o spdx-json > sbom.spdx.json
```

Whichever tool you use, check the first lines of the output: SPDX files start with an `SPDXVersion` field (tag-value) or `spdxVersion` (JSON), and CycloneDX files contain `"bomFormat": "CycloneDX"`. That tells you which query to use.

For a whole cluster, Trivy can also describe the cluster's components and images as one bill of materials. Check the Trivy documentation for the current options.

## A worked example: is libssl in this image, and which version?

Generate an SPDX JSON SBOM, then search it:

```bash
syft nginx:1.27 -o spdx-json > sbom.spdx.json
jq -r '.packages[] | select(.name | test("ssl")) | "\(.name) \(.versionInfo)"' sbom.spdx.json
```

The output lists each matching package with its version, for example a `libssl` package and the version installed. For a CycloneDX file, the components are under `.components[]` with `.name` and `.version`:

```bash
jq -r '.components[] | select(.name | test("ssl")) | "\(.name) \(.version)"' sbom.cdx.json
```

A plain `grep -i ssl sbom.spdx` works on a tag-value file too, and is often the quickest way in an exam.

## Scanning an SBOM instead of the image

```bash
trivy sbom sbom.cdx.json
```

Trivy reads the package list from the file and reports known vulnerabilities, without pulling the image. Keep SBOMs next to your images, and you can re-check old releases whenever a new advisory appears.

## Try it

1. Install Trivy (and Syft or bom if you like) on a test machine.
2. Generate a CycloneDX SBOM for `nginx:1.27` with Trivy and an SPDX one with Syft or bom.
3. Find the version of one library, such as `zlib` or `libssl`, in each file with `jq` or `grep`.
4. Run `trivy sbom` on the CycloneDX file and compare with `trivy image nginx:1.27`.
5. Clean up: delete the SBOM files.

## Exam tips

- Read which format the task asks for: SPDX (tag-value or JSON) or CycloneDX. Use the matching flag.
- `bom generate --image <image> --output <file>` writes SPDX; its docs are allowed during the exam.
- To answer "which image contains version X", generate an SBOM for each image and `grep` for the package.
- `trivy sbom <file>` scans an SBOM you already have.

## Key terms

- **SBOM**: a software bill of materials, the list of components inside software.
- **SPDX**: an SBOM format from the Linux Foundation.
- **CycloneDX**: an SBOM format from OWASP.
- **purl**: a package URL that identifies a package and where it comes from.
