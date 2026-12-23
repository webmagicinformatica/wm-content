# Certified Kubernetes Application Developer (CKAD): exam guide

Source: the CNCF curriculum (github.com/cncf/curriculum, `CKAD_Curriculum.pdf` v1.37 and `ckad/README.md`, read 23 Dec
2026), the Linux Foundation CKAD certification page
(training.linuxfoundation.org/certification/certified-kubernetes-application-developer-ckad/) and the Linux Foundation
certification documentation (docs.linuxfoundation.org/tc-docs/certification: "Important Instructions: CKA and CKAD",
"Resources allowed"). Read on 23 Dec 2026. The domains and competencies below are the curriculum's, in its order. The
exam facts change, so lessons must tell learners to check them on the official pages and the candidate handbook.

**Exam facts (23 Dec 2026):** online, remotely proctored by PSI (PSI Secure Browser), performance-based: 15 to 20 tasks
solved on the Linux command line against live Kubernetes clusters. 2 hours. Passing score 66% (the Linux Foundation
FAQ; check the candidate handbook). The exam runs **Kubernetes v1.37** and is aligned with the newest minor release
about 4 to 8 weeks after each release. US$445 for the exam alone (bundles with a THRIVE-ONE subscription or the LFD259
course cost more), with a retake and two attempts at the Killer.sh simulator (36 hours of access each, graded). Twelve
months from purchase to take the exam. Valid for 2 years. No prerequisites. Results by email within 24 hours.

**The exam environment:** a remote Linux desktop with a terminal emulator and Firefox. The candidate starts on the
`base` host, runs `ssh <host>` named in each task's infobox, works there, and runs `exit` to return before the next
task (no nested ssh; never reboot `base`). `kubectl` with the `k` alias and Bash completion, `yq`, `curl`, `wget` and
`man` are installed on the task hosts; `sudo -i` gives root. Copy and paste in the terminal is Ctrl+Shift+C and
Ctrl+Shift+V. Editors are vi-style (vim, nano may be present). **Allowed resources:** kubernetes.io/docs,
kubernetes.io/blog and helm.sh/docs (and the documentation linked in a task's Quick Reference box), in one browser tab;
the docs' own search is allowed, external search results are not.

## Domains and weights

| Domain | Weight |
|---|---|
| D1 Application Design and Build | 20% |
| D2 Application Deployment | 20% |
| D3 Application Observability and Maintenance | 15% |
| D4 Application Environment, Configuration and Security | 25% |
| D5 Services and Networking | 20% |

## Competencies

### D1 Application Design and Build (20%)
- Define, build and modify container images
- Choose and use the right workload resource (Deployment, DaemonSet, CronJob, etc.)
- Understand multi-container Pod design patterns (e.g. sidecar, init and others)
- Utilize persistent and ephemeral volumes

### D2 Application Deployment (20%)
- Use Kubernetes primitives to implement common deployment strategies (e.g. blue/green or canary)
- Understand Deployments and how to perform rolling updates
- Use the Helm package manager to deploy existing packages
- Kustomize

### D3 Application Observability and Maintenance (15%)
- Understand API deprecations
- Implement probes and health checks
- Use built-in CLI tools to monitor Kubernetes applications
- Utilize container logs
- Debugging in Kubernetes

### D4 Application Environment, Configuration and Security (25%)
- Discover and use resources that extend Kubernetes (CRD, Operators)
- Understand authentication, authorization and admission control
- Understand requests, limits, quotas
- Define resource requirements
- Understand ConfigMaps
- Create & consume Secrets
- Understand ServiceAccounts
- Understand Application Security (SecurityContexts, Capabilities, etc.)

### D5 Services and Networking (20%)
- Demonstrate basic understanding of NetworkPolicies
- Provide and troubleshoot access to applications via services
- Use Ingress rules to expose applications

## Current state to teach (Dec 2026)

- Kubernetes v1.37 (26 Aug 2026) on the exam; v1.38 is the newest release. Native sidecar containers (an init
  container with `restartPolicy: Always`) are stable since v1.33; in-place Pod resize is stable since v1.35; the
  Endpoints API is deprecated in favour of EndpointSlices (v1.33); the Metrics API is stable (v1.37).
- **Helm 4** (Nov 2025) is current: the same install/upgrade/rollback/uninstall workflow, server-side apply by default
  for new releases, OCI registries first-class; Helm 3 gets security fixes only until Feb 2027.
- **Ingress NGINX** (the community controller) was retired in March 2026: no more releases or security fixes. The
  Ingress API itself stays (frozen); the exam still asks for Ingress rules. Gateway API (HTTPRoute) is the successor.
- Pod Security Admission (`pod-security.kubernetes.io/*` namespace labels) replaced PodSecurityPolicy (removed v1.25).
- ValidatingAdmissionPolicy is stable; `kubectl create token` issues short-lived ServiceAccount tokens and Secrets of
  type `kubernetes.io/service-account-token` are no longer created automatically.
- `kubectl convert` is a separate plugin; deprecated API versions are listed in the Deprecated API Migration Guide.
