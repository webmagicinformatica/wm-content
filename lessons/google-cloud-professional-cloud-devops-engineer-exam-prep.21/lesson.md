# Artifact Analysis, vulnerability scanning and Binary Authorization

On a Friday afternoon, a developer deploys an image straight from a laptop to production "to test one thing". It was never scanned, never tested and never reviewed. Nothing in the platform stopped it. Two Google Cloud services close that gap: **Artifact Analysis** finds known vulnerabilities in your images, and **Binary Authorization** lets only images your pipeline has vouched for reach your runtime.

## Artifact Analysis: finding vulnerabilities

Artifact Analysis stores metadata about artifacts, including vulnerability findings. It scans container images in three ways:

- **Automatic scanning on push.** Turn on the Container Scanning API (`containerscanning.googleapis.com`) and every image pushed to Artifact Registry is scanned for known vulnerabilities in operating system packages and in supported language packages.
- **Continuous analysis.** After the first scan, findings are updated as new vulnerability data is published, so an image that was clean last month can show a new finding today. This applies to images pushed or pulled recently (30 days at the time of writing; check the current documentation).
- **On-demand scanning.** The On-Demand Scanning API scans an image when you ask, including an image built locally in a pipeline step before it is pushed. You pay per scan; check the current pricing page.

Each finding has a CVE identifier, the affected package, a fixed version if one exists, and a **severity**: critical, high, medium, low or minimal. You see findings in the console on the image's **Vulnerabilities** tab, or with:

```bash
gcloud artifacts docker images describe \
  us-central1-docker.pkg.dev/$PROJECT_ID/my-repo/my-app:v1 \
  --show-package-vulnerability
```

## Acting on the results

A scan report nobody reads changes nothing. Two habits make it useful:

1. **Fail the build on critical findings.** Scan in the pipeline, before the image is pushed or deployed, and stop when the result is above your threshold.
2. **Update base images.** Most findings come from the operating system packages in the base image, not your own code. Rebuilding on a newer, smaller base image (a `slim` or distroless image) often removes many findings at once. Rebuild regularly, not only when the application changes.

A pipeline step that fails on critical findings:

```bash
SCAN=$(gcloud artifacts docker images scan $IMAGE --remote \
  --format='value(response.scan)')

if gcloud artifacts docker images list-vulnerabilities $SCAN \
  --format='value(vulnerability.effectiveSeverity)' | grep -q CRITICAL; then
  echo "Critical vulnerability found"; exit 1
fi
```

## Binary Authorization: only trusted images deploy

Scanning tells you about a risk. **Binary Authorization** is a deploy-time gate that decides whether an image may run on GKE or Cloud Run.

- A **policy** has a default rule and, optionally, specific rules (for example per GKE cluster). Each rule allows all images, denies all images, or **requires attestations**.
- An **attestor** is a named party that can vouch for images, such as "built-by-ci" or "security-reviewed". It holds the public keys used to check signatures.
- An **attestation** is a signed statement, created by the attestor's key, that names an exact **image digest**. It proves that whoever holds that key approved that exact image. It does not, by itself, prove that the image is free of vulnerabilities: the meaning comes from what your pipeline checked before it signed.

Because attestations name a digest, a tag that is moved to a different image doesn't carry the approval with it. Deploy by digest.

Turning it on:

- **Cloud Run**: deploy with `--binary-authorization=default` to use the project's policy. An organization policy can require it for every service.
- **GKE**: enable it per cluster, for example `gcloud container clusters update CLUSTER --location LOCATION --binauthz-evaluation-mode=PROJECT_SINGLETON_POLICY_ENFORCE`.

## Dry run, breakglass and continuous validation

| Feature | What it does |
|---|---|
| **Enforcement mode: enforced** | Blocks images that fail the rule and writes an audit log entry |
| **Enforcement mode: dry run** | Allows everything but logs what would have been blocked. Use it to roll out a new policy safely |
| **Breakglass** | Lets an emergency deploy bypass the policy (a Pod annotation on GKE, a `--breakglass` justification on Cloud Run). It is always logged, so alert on it |
| **Continuous validation** | For GKE, checks running Pods against the policy over time and logs violations, catching images that were deployed before a rule changed |

## Signing images from the pipeline with Cloud KMS

The attestor's private key lives in Cloud KMS as an asymmetric signing key, so no key file exists. After tests and the scan pass, the pipeline signs the digest:

```bash
gcloud beta container binauthz attestations sign-and-create \
  --artifact-url="$IMAGE@$DIGEST" \
  --attestor=projects/$PROJECT_ID/attestors/built-by-ci \
  --keyversion=projects/$PROJECT_ID/locations/global/keyRings/binauthz/cryptoKeys/ci-signer/cryptoKeyVersions/1
```

The build's service account needs permission to sign with that key (`roles/cloudkms.signerVerifier`) and to attach attestations to the attestor's note (`roles/containeranalysis.notes.attacher`). The command group is in beta at the time of writing; check the current documentation for the exact flags.

## Try it

1. In your lab project, confirm scanning is on: `gcloud services list --enabled --filter="name:containerscanning.googleapis.com"`.
2. Run the `describe ... --show-package-vulnerability` command above against an image you pushed to Artifact Registry.
3. In the console, open **Artifact Registry > Repositories**, then the image digest and its **Vulnerabilities** tab. Sort by severity and note whether fixes are available.
4. Open **Security > Binary Authorization** and read the default policy. Don't change it in a shared project.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Detect vulnerabilities in images as they are pushed" points to automatic scanning in Artifact Analysis; "scan before pushing, inside the pipeline" points to on-demand scanning.
- "Only images built and approved by our pipeline may run" points to Binary Authorization with attestations.
- An attestation proves a key holder approved one image digest; it is only as meaningful as the checks done before signing.
- Roll out a new policy in dry-run mode first; use breakglass only for emergencies and alert on it.
- Sign with an asymmetric key in Cloud KMS, never a key file in the repository.

## Key terms

- **Artifact Analysis**: the service that scans artifacts and stores their metadata.
- **Continuous analysis**: re-checking stored images as new vulnerability data appears.
- **Attestor**: a party whose keys can approve images for Binary Authorization.
- **Attestation**: a signed approval of one image digest.
- **Breakglass**: a logged emergency bypass of the policy.
