# Certified Kubernetes Security Specialist (CKS): exam guide

Source: the CNCF curriculum repository (github.com/cncf/curriculum, `cks/README.md` and `CKS_Curriculum.pdf`, last
changed 11 Dec 2026), the Linux Foundation CKS certification page
(training.linuxfoundation.org/certification/certified-kubernetes-security-specialist-cks/) and the Linux Foundation
certification documentation (docs.linuxfoundation.org/tc-docs/certification: "Important Instructions: CKS",
"Resources Allowed: All LF Certification Programs", the Candidate Handbook). Read on 23 Dec 2026. The domains and
competencies below are the curriculum's, in its order. Exam facts change, so lessons must tell learners to check them
on the official page and the candidate handbook.

**Exam facts (23 Dec 2026):** online, remotely proctored by PSI (PSI Secure Browser on the "Bridge" platform),
performance-based: 15 to 20 tasks solved on the Linux command line against real Kubernetes clusters. 2 hours.
Pass mark: 67% (the Linux Foundation's published CKS passing score). Prerequisite: candidates must have taken and
passed the Certified Kubernetes Administrator (CKA) exam before attempting CKS. US$445 for the exam alone (US$645 with
the LFS260 Kubernetes Security Essentials course), which includes two exam attempts and two exam-simulator sessions
(Killer.sh), and twelve months to schedule and take the exam. Results are emailed within 24 hours. Valid for 2 years.
The exam is based on **Kubernetes v1.37**; the environment follows the newest minor version within about 4 to 8 weeks
of each Kubernetes release. Content is also available in Japanese; proctors speak English.

**The exam environment:** a remote Linux desktop with a terminal and a browser. Each task names a `host`; the candidate
connects with `ssh <host>` from the base node (hostname `base`), does the task there, and returns to `base` before
the next task (nested ssh is not supported). Never reboot `base`. `sudo -i` gives root on any host. Every task host
has `kubectl` with the `k` alias and Bash completion, `yq`, `curl`, `wget` and man pages; `base` has none of them.
Copy and paste in the terminal with Ctrl+Shift+C and Ctrl+Shift+V; Ctrl+Alt+W instead of Ctrl+W; the Insert key is
disabled (use `i` in vim). Installing services may need changes to the system security policy.

**Resources allowed during the exam** (from the browser inside the exam VM only): Kubernetes documentation
(kubernetes.io/docs, its search but not external results) and the Kubernetes blog (kubernetes.io/blog); Falco docs
(falco.org/docs); bom docs (kubernetes-sigs.github.io/bom/cli-reference); etcd docs (etcd.io/docs); NGINX Ingress
Controller docs (kubernetes.github.io/ingress-nginx); Cilium docs (docs.cilium.io); Istio docs (istio.io/latest/docs);
task-specific links in each task's Quick Reference box; documents installed by the distribution (/usr/share) and the
distribution's packages.

## Domains and competencies

### Cluster Setup (15%)

- Use Network security policies to restrict cluster level access
- Use CIS benchmark to review the security configuration of Kubernetes components (etcd, kubelet, kubedns, kubeapi)
- Properly set up Ingress objects with TLS
- Protect node metadata and endpoints
- Verify platform binaries before deploying

### Cluster Hardening (15%)

- Use Role Based Access Controls to minimize exposure
- Exercise caution in using service accounts e.g. disable defaults, minimize permissions on newly created ones
- Restrict access to Kubernetes API
- Upgrade Kubernetes to avoid vulnerabilities

### System Hardening (10%)

- Minimize host OS footprint (reduce attack surface)
- Using least-privilege identity and access management
- Minimize external access to the network
- Appropriately use kernel hardening tools such as AppArmor, seccomp

### Minimize Microservice Vulnerabilities (20%)

- Use appropriate pod security standards
- Manage kubernetes secrets
- Understand and implement isolation techniques (multi-tenancy, sandboxed containers, etc.)
- Implement Pod-to-Pod encryption (Cilium, Istio)

### Supply Chain Security (20%)

- Minimize base image footprint
- Understand your supply chain (e.g. SBOM, CI/CD, artifact repositories)
- Secure your supply chain (permitted registries, sign and validate artifacts, etc.)
- Perform static analysis of user workloads and container images (e.g. Kubesec, KubeLinter)

### Monitoring, Logging and Runtime Security (20%)

- Perform behavioral analytics to detect malicious activities
- Detect threats within physical infrastructure, apps, networks, data, users and workloads
- Investigate and identify phases of attack and bad actors within the environment
- Ensure immutability of containers at runtime
- Use Kubernetes audit logs to monitor access

## Notes for writers

- Kubernetes v1.37 is current. PodSecurityPolicy is long removed (v1.25): use Pod Security Admission. AppArmor is
  set with `securityContext.appArmorProfile` (GA since v1.30), not the old annotation. Use `kubectl create token` for
  short-lived tokens; long-lived Secret-based service account tokens are no longer created automatically.
  ValidatingAdmissionPolicy is GA (v1.30). KMS v2 is the current KMS provider version; KMS v1 is deprecated.
- The Kubernetes ingress-nginx controller was retired by the Kubernetes project in March 2026 (no more releases or
  security fixes); the exam's allowed resources still list its docs. Teach the Ingress API (`spec.tls`) itself, which
  every controller honours, and mention Gateway API as the successor.
- kube-bench (Aqua) maps the CIS Kubernetes Benchmark; Trivy can also run `trivy k8s` compliance checks.
- Tools named in the curriculum or allowed docs: Cilium, Istio, Falco, bom, kubesec, KubeLinter, Trivy, AppArmor,
  seccomp, gVisor (runsc) and Kata Containers for sandboxing.
