# Lab: Scan an image for vulnerabilities, generate an SBOM and check a manifest with Trivy

**Goal:** look at the software supply chain of the images you run: scan two nginx images for known vulnerabilities, produce a software bill of materials (SBOM) in CycloneDX format and scan it, and check a Kubernetes manifest for risky settings.

**Where and cost:** your Codespace (the cluster isn't needed for this lab, but keep it running). Trivy is a free, open source scanner. No cost beyond Codespace time. About 20 minutes.

## Before you start

Continue in the `kcna-lab` folder. Watch the lesson "Software supply chain: dependencies, SBOMs and signing" first.

## 1. Install Trivy

1. Install Trivy from Aqua Security's package repository, as the Trivy installation docs describe (trivy.dev). If the repository address has changed, follow the current docs:

   ```bash
   sudo apt-get update
   sudo apt-get install -y jq wget gnupg
   wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | gpg --dearmor | sudo tee /usr/share/keyrings/trivy.gpg > /dev/null
   echo "deb [signed-by=/usr/share/keyrings/trivy.gpg] https://aquasecurity.github.io/trivy-repo/deb generic main" | sudo tee /etc/apt/sources.list.d/trivy.list
   sudo apt-get update
   sudo apt-get install -y trivy
   trivy --version
   ```

   `trivy --version` prints `Version:` and a number. Installing from a signed package repository, rather than piping a script from the internet, is itself a supply-chain habit.

## 2. Scan two images

2. Scan the Debian-based nginx image for high and critical vulnerabilities. The first scan downloads the vulnerability database, which takes a minute:

   ```bash
   trivy image --scanners vuln --severity HIGH,CRITICAL nginx:1.27 2>/dev/null | grep -E '^Total|^nginx'
   ```

   You see a line such as `nginx:1.27 (debian 12.x)` and `Total: N (HIGH: x, CRITICAL: y)`. The number depends on the day: new CVEs are published all the time, and `nginx:1.27` is the older image your `web` Deployment runs.
3. Compare the smaller Alpine-based image of the newer release:

   ```bash
   trivy image --scanners vuln --severity HIGH,CRITICAL nginx:1.28-alpine 2>/dev/null | grep -E '^Total|^nginx'
   ```

   The total is usually much lower. Fewer packages in an image means fewer things that can have a vulnerability. Scanning in CI, before an image reaches a registry, and again on a schedule (because new CVEs appear for old images) is the usual practice.

## 3. An SBOM

4. Generate an SBOM for the Alpine image and look at it:

   ```bash
   trivy image --format cyclonedx --output nginx-sbom.cdx.json nginx:1.28-alpine
   jq -r '.bomFormat, .specVersion, (.components | length)' nginx-sbom.cdx.json
   jq -r '.components[] | select(.type=="library") | "\(.name) \(.version)"' nginx-sbom.cdx.json | head -10
   ```

   The first command prints `CycloneDX`, a spec version and the number of components. The second lists packages and versions, such as `alpine-baselayout`, `apk-tools` and `busybox`. An SBOM is the ingredient list of an image; SPDX is the other common format.
5. Scan the SBOM instead of the image:

   ```bash
   trivy sbom --severity HIGH,CRITICAL nginx-sbom.cdx.json 2>/dev/null | grep -E '^Total' || echo "No HIGH or CRITICAL findings"
   ```

   The result matches step 3. Because the SBOM records every component, you can check it again next month for new CVEs without pulling the image. Signing tools such as Sigstore cosign attach SBOMs and signatures to images in the registry so clusters can verify them before running them.

## 4. Check a manifest

6. Scan a Pod manifest with risky settings:

   ```bash
   mkdir -p manifests
   cat > manifests/risky-pod.yaml <<'YAML'
   apiVersion: v1
   kind: Pod
   metadata:
     name: risky
   spec:
     containers:
       - name: app
         image: nginx:latest
         securityContext:
           privileged: true
   YAML
   trivy config --severity HIGH,CRITICAL manifests 2>/dev/null | grep -E 'Failures|^(HIGH|CRITICAL)|privileged' | head -10
   ```

   Trivy reports failures such as a privileged container, along with their IDs (`KSV-...`). In the security lab you saw Pod Security Admission reject a privileged Pod in a restricted namespace; this check catches the same problem earlier, in the repository.

## Check your work

- You have a total of HIGH and CRITICAL findings for both images, and the Alpine one is lower.
- `nginx-sbom.cdx.json` exists and `jq` reports `CycloneDX`.
- `trivy config` flagged the privileged container.

## Clean up

```bash
rm -rf manifests nginx-sbom.cdx.json
```

Keep Trivy installed. Nothing was created in the cluster. Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **`grep` prints nothing in step 2 or 3.** Run the `trivy image` command without `2>/dev/null` and without the `grep`. If it shows `Total: 0`, there are no findings at those severities today, which is a fine result.
- **`FATAL ... failed to download vulnerability DB`.** A temporary network or rate-limit error. Wait a minute and run the command again.
- **`trivy config` shows no failures.** Check the file is in the `manifests` folder and its name ends in `.yaml`.
