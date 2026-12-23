# Lab: Scan images and manifests, generate an SBOM and fix the findings

## Goal

Use Trivy to scan three container images and pick the one with no CRITICAL vulnerabilities, generate an SBOM for an image and look up a library's version in it, run kubesec and KubeLinter on an insecure deployment manifest, fix every serious finding, and deploy the fixed manifest with the clean image.

## Where and cost

- **Where**: your two-node practice cluster. Run every command on cp1 (`multipass shell cp1`).
- **Time**: about 40 minutes. The first Trivy scan downloads its vulnerability database, which takes a minute or two.
- **Cost**: free; all three tools are open source.

## Before you start

- Both nodes are Ready and cp1 has internet access.
- Vulnerability results change every day as new issues are published and images are rebuilt. Your exact counts will differ from anyone else's; what matters is how you read and compare them.

## Install the tools

1. Install `jq` and Trivy from Aqua Security's package repository, as the Trivy installation docs describe (trivy.dev). If the repository address has changed, follow the current docs.

   ```bash
   sudo apt-get update
   sudo apt-get install -y jq wget gnupg
   wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | gpg --dearmor | sudo tee /usr/share/keyrings/trivy.gpg > /dev/null
   echo "deb [signed-by=/usr/share/keyrings/trivy.gpg] https://aquasecurity.github.io/trivy-repo/deb generic main" | sudo tee /etc/apt/sources.list.d/trivy.list
   sudo apt-get update
   sudo apt-get install -y trivy
   trivy --version
   ```

2. Install kubesec and KubeLinter from their GitHub release pages. These commands are for an `amd64` VM; on Apple silicon your VMs are `arm64`, so pick the Linux arm64 files from each project's releases page instead.

   ```bash
   curl -fsSLO https://github.com/controlplaneio/kubesec/releases/latest/download/kubesec_linux_amd64.tar.gz
   tar xzf kubesec_linux_amd64.tar.gz kubesec
   sudo install kubesec /usr/local/bin/
   curl -fsSLO https://github.com/stackrox/kube-linter/releases/latest/download/kube-linter-linux.tar.gz
   tar xzf kube-linter-linux.tar.gz kube-linter
   sudo install kube-linter /usr/local/bin/
   rm -f kubesec kube-linter kubesec_linux_amd64.tar.gz kube-linter-linux.tar.gz
   kubesec version
   kube-linter version
   ```

   Both print a version.

## Scan three images

3. Count CRITICAL vulnerabilities in three images: an old nginx, an old Apache httpd and a minimal nginx image built by Chainguard:

   ```bash
   for IMG in nginx:1.14.2 httpd:2.4.49 cgr.dev/chainguard/nginx:latest; do
     N=$(trivy image --quiet --severity CRITICAL --format json "$IMG" | jq '[.Results[]?.Vulnerabilities // [] | length] | add // 0')
     echo "$IMG: $N CRITICAL"
   done
   ```

   The two old images report many CRITICAL findings; the Chainguard image reports 0 or very few. If yours doesn't show 0, compare with `trivy image --severity CRITICAL cgr.dev/chainguard/nginx:latest` and pick the image with no CRITICAL findings for your deployment.

4. Look at the details for one of the old images:

   ```bash
   trivy image --severity CRITICAL nginx:1.14.2 | head -40
   ```

   Each row shows the library, the vulnerability ID, the installed version and the fixed version. A fixed version means rebuilding on a newer base would remove the finding.

## Generate an SBOM

5. Generate a CycloneDX SBOM (software bill of materials) for the old nginx image, then find which OpenSSL library and version it contains:

   ```bash
   trivy image --quiet --format cyclonedx --output nginx-sbom.cdx.json nginx:1.14.2
   jq -r '.components[] | select(.name | test("openssl|libssl")) | "\(.name) \(.version)"' nginx-sbom.cdx.json
   ```

   It prints one or more `libssl` or `openssl` packages with their versions. An SBOM lets you answer "do we ship this library?" without rescanning. You can also scan an SBOM later with `trivy sbom nginx-sbom.cdx.json`. The Kubernetes `bom` tool makes SPDX SBOMs the same way (`bom generate --image nginx:1.14.2 --output nginx.spdx`); see its CLI reference if you want to try it.

## Analyse and fix the manifest

6. Create the namespace and save the insecure manifest as `web.yaml`:

   ```bash
   kubectl create namespace supply
   ```

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
     namespace: supply
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: web
     template:
       metadata:
         labels:
           app: web
       spec:
         containers:
         - name: web
           image: nginx:1.14.2
           securityContext:
             privileged: true
             allowPrivilegeEscalation: true
   ```

7. Score it with kubesec and lint it with KubeLinter:

   ```bash
   kubesec scan web.yaml | jq '.[0] | {score, message, critical: [.scoring.critical[]?.selector]}'
   kube-linter lint web.yaml
   ```

   kubesec gives a negative score and lists `containers[] .securityContext .privileged == true` as critical. KubeLinter lists several problems (privileged container, privilege escalation, not running as non-root, writable root filesystem, no CPU and memory requests or limits) and ends with `Error: found` and the number of lint errors.

8. Pin the clean image by digest, so the deployment runs exactly the image you scanned:

   ```bash
   IMG=$(trivy image --quiet --format json cgr.dev/chainguard/nginx:latest | jq -r '.Metadata.RepoDigests[0]')
   echo $IMG
   ```

   It prints `cgr.dev/chainguard/nginx@sha256:` followed by the digest.

9. Save this as `web-fixed.yaml`. The Chainguard nginx image runs as a non-root user and listens on 8080. `IMAGE_REF` is a placeholder you fill in next.

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
     namespace: supply
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: web
     template:
       metadata:
         labels:
           app: web
       spec:
         securityContext:
           runAsNonRoot: true
           runAsUser: 65532
           runAsGroup: 65532
           seccompProfile:
             type: RuntimeDefault
         containers:
         - name: web
           image: IMAGE_REF
           ports:
           - containerPort: 8080
           resources:
             requests:
               cpu: 50m
               memory: 64Mi
             limits:
               cpu: 250m
               memory: 128Mi
           securityContext:
             allowPrivilegeEscalation: false
             readOnlyRootFilesystem: true
             capabilities:
               drop: ["ALL"]
           volumeMounts:
           - name: tmp
             mountPath: /tmp
           - name: run
             mountPath: /var/run
           - name: nginx-tmp
             mountPath: /var/lib/nginx/tmp
         volumes:
         - name: tmp
           emptyDir: {}
         - name: run
           emptyDir: {}
         - name: nginx-tmp
           emptyDir: {}
   ```

   ```bash
   sed -i "s#IMAGE_REF#$IMG#" web-fixed.yaml
   grep image: web-fixed.yaml
   ```

10. Check it again:

    ```bash
    kubesec scan web-fixed.yaml | jq '.[0] | {score, message}'
    kube-linter lint web-fixed.yaml
    ```

    kubesec now reports a positive score and no critical items. KubeLinter prints `No lint errors found`. If it still lists a check, its message names the field to set; fix it and lint again.

## Deploy the fixed manifest

11. Apply it and check the pod:

    ```bash
    kubectl apply -f web-fixed.yaml
    kubectl -n supply rollout status deployment/web
    kubectl -n supply get pods -o jsonpath='{.items[0].spec.containers[0].image}'; echo
    ```

    The rollout finishes and the image is the Chainguard digest. If the pod crashes, `kubectl -n supply logs deploy/web` names any path nginx couldn't write; add an `emptyDir` for it.

## Check your work

- The deployment in `supply` runs the image that Trivy reported with no CRITICAL findings, pinned by digest.
- `kubesec scan web-fixed.yaml` gives a score above zero.
- `kube-linter lint web-fixed.yaml` reports no lint errors.

## Clean up

Delete the namespace and your local files. Keep the tools installed; you can use them again.

```bash
kubectl delete namespace supply
rm -f web.yaml web-fixed.yaml nginx-sbom.cdx.json
```
