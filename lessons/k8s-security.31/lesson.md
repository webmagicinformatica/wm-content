# Scanning images for known vulnerabilities with Trivy

A task gives you a namespace with five deployments and says: "find the images with critical vulnerabilities and remove those deployments." You cannot tell from an image name whether it is safe. You need a scanner that looks inside each image and reports what is known to be vulnerable. Trivy is the one most people reach for.

## What Trivy does

**Trivy** is an open source scanner from Aqua Security. For an image, it:

1. Pulls the image (or reads it from a local runtime or file).
2. Lists the operating system packages and language libraries inside it.
3. Compares each package version with vulnerability databases, downloaded and cached on first use.
4. Reports every known vulnerability (a **CVE**, Common Vulnerabilities and Exposures entry) with its severity.

Trivy only finds **known** vulnerabilities in packages it can identify. A clean report means "nothing known", not "safe".

## Reading the table

```bash
trivy image nginx:1.27
```

Each finding is a row:

| Column | Meaning |
|---|---|
| Library | The package that is vulnerable |
| Vulnerability | The CVE identifier |
| Severity | `UNKNOWN`, `LOW`, `MEDIUM`, `HIGH` or `CRITICAL` |
| Status | For example `fixed` or `affected` (no fix yet) |
| Installed Version | What the image has |
| Fixed Version | The first version that fixes it, if any |

Above each table is a total line such as `Total: N (HIGH: x, CRITICAL: y)`.

## Filters and gates

- `--severity HIGH,CRITICAL` shows only those levels.
- `--ignore-unfixed` hides findings with no fixed version yet, so you see what you can act on.
- `--exit-code 1` makes Trivy exit with an error when it finds anything that passes the filters. In a pipeline, that fails the build: a **gate**.
- `-q` hides progress logs, which makes the output easier to read in loops.

```bash
trivy image -q --severity CRITICAL --ignore-unfixed --exit-code 1 registry.example.com/shop/api:1.4.2
```

## Finding the images a cluster runs

```bash
kubectl get pods -A -o jsonpath='{range .items[*]}{range .spec.containers[*]}{.image}{"\n"}{end}{end}' | sort -u
```

This prints every container image in every namespace, once. Add init containers with `.spec.initContainers[*]` if a task mentions them.

## A worked example: which image is clean?

```bash
for img in nginx:1.27 httpd:2.4 alpine:3.20; do
  echo "== $img"
  trivy image -q --severity CRITICAL "$img" | grep Total
done
```

The loop prints the total of CRITICAL findings for each image. The one with `Total: 0` is the image the task wants you to keep. Delete or scale down the deployments that use the others, as the task asks. The exact numbers change every day as new CVEs are published and images are rebuilt, so always run the scan rather than trusting an old result.

## Beyond single images

- `trivy k8s --report summary` scans the workloads and configuration of the cluster your kubeconfig points at, and summarises the findings per resource. Check the Trivy documentation for the current options.
- `trivy config ./manifests` checks YAML, Helm charts and Dockerfiles for risky settings, such as privileged containers.

## Fixing what you find

- Use a **newer tag** of the same base image: many findings disappear when the base is rebuilt.
- Use a **smaller base**, such as a distroless or minimal image, so there are fewer packages to be vulnerable.
- **Rebuild** your image regularly, even when your code has not changed, to pick up fixed packages.
- **Remove** packages the app does not need.

## Try it

1. Install Trivy on a test machine.
2. Scan `nginx:1.27` and read the table.
3. Run it again with `--severity HIGH,CRITICAL --ignore-unfixed` and compare the totals.
4. Run the loop above and find the image with the fewest CRITICAL findings.
5. Clean up: run `trivy clean --all` if you want to remove Trivy's cached database and images.

## Exam tips

- List the cluster's images with `kubectl get pods -o jsonpath` before scanning; do not guess from names.
- `--severity` takes a comma-separated list with no spaces: `HIGH,CRITICAL`.
- Use `-q` and `grep Total` to compare several images quickly.
- When the task says to remove vulnerable workloads, change the deployment, not just the pod, or it comes back.

## Key terms

- **CVE**: a public identifier for a known vulnerability.
- **Severity**: how serious a vulnerability is rated, from LOW to CRITICAL.
- **Fixed version**: the first package version without the vulnerability.
- **Gate**: a pipeline step that fails the build when a check fails.
