# Shared Kubernetes lessons (wave 7: CB31 Zero to Pro, CB32 KCNA, CB33 CKA, CB34 CKAD, CB35 CKS)

Wave 7 (23 Dec 2026) builds five Kubernetes courses at the same time. They share one set of lessons instead of five
copies (one lesson, one video, many courses: README "One lesson, many courses"). This file registers the shared keys
so no two sessions write the same lesson under different keys.

**Rule:** before writing a new Kubernetes lesson, look here and in `lessons/` on `main`. If a key fits, list it in your
course (with your own `exam` tags) instead of writing a new one. If you need a shared lesson that isn't here, take the
next free number in your own family, add a row here in the same pull request, and merge it to `main` early. Shared
lessons are written course-neutral: no course name, no "in this course", no exam domain names in the script; exam
traps go in the reading text's "Exam tips".

**Families and owners:**

| Family | Owner (writes it) | Scope |
|---|---|---|
| `k8s-core.*` | CB31 Kubernetes: Zero to Pro | pods, deployments, services, config, storage, scheduling, basic networking |
| `k8s-admin.*` | CB33 CKA | kubeadm install and upgrade, etcd backup, cluster troubleshooting, CNI, Gateway API |
| `k8s-dev.*` | CB34 CKAD | app design, probes, Helm, Kustomize, jobs, deployment strategies |
| `k8s-security.*` | CB35 CKS | cluster setup and hardening, system hardening, workload, supply chain and runtime security |
| `cloudnative.*` | CB32 KCNA | cloud native architecture, observability, delivery, CNCF landscape |

The security family is `k8s-security.*` (not `k8s-sec.*`): `k8s-security.01`-`.04` already exist from DevSecOps:
Secure the Pipeline, and the CKS lessons continue that module.

Already written before wave 7 (reuse as written): `k8s-security.01`-`.04`, `core-containers.03`, `core-containers.06`,
`core-exam.01`-`.08`, `core-security.*`, `core-obs.*`.

## Planned by CB35 (CKS), written by the CB35 session

| Key | Title | Minutes |
|---|---|---|
| `k8s-security.05` | The 4Cs of cloud native security and the Kubernetes attack surface | 6 |
| `k8s-security.06` | NetworkPolicy fundamentals: default deny, selectors and how policies add up | 7 |
| `k8s-security.07` | Egress NetworkPolicies: DNS, CIDR blocks and blocking the metadata endpoint | 6 |
| `k8s-security.08` | Cilium network policies: L7 HTTP rules and cluster-wide policies | 6 |
| `k8s-security.09` | The CIS Kubernetes Benchmark with kube-bench: read a finding, fix the setting | 7 |
| `k8s-security.10` | Hardening the API server, kubelet and etcd: the flags that matter | 7 |
| `k8s-security.11` | Ingress with TLS: certificates, Secrets and HTTPS redirects | 6 |
| `k8s-security.12` | Protecting node metadata and endpoints: cloud metadata, kubelet and component ports | 6 |
| `k8s-security.13` | Verifying Kubernetes binaries before you deploy: checksums and signatures | 5 |
| `k8s-security.14` | RBAC in practice: Roles, ClusterRoles, bindings and kubectl auth can-i | 7 |
| `k8s-security.15` | Service accounts with care: default accounts, token automount and bound tokens | 6 |
| `k8s-security.16` | Restricting access to the Kubernetes API: authentication, anonymous access and admission | 7 |
| `k8s-security.17` | Giving a user access with a CertificateSigningRequest and a kubeconfig | 6 |
| `k8s-security.18` | Upgrading a kubeadm cluster to stay ahead of vulnerabilities | 7 |
| `k8s-security.19` | Minimizing the host OS footprint: packages, services, ports and users | 6 |
| `k8s-security.20` | AppArmor profiles for pods: load, apply and verify | 7 |
| `k8s-security.21` | seccomp for pods: RuntimeDefault, Localhost profiles and blocked syscalls | 7 |
| `k8s-security.22` | Least privilege on the node and less network exposure: users, sudo, ufw and cloud firewalls | 6 |
| `k8s-security.23` | securityContext in depth: non-root, capabilities, read-only root filesystem and privilege escalation | 7 |
| `k8s-security.24` | ValidatingAdmissionPolicy: built-in admission rules with CEL | 7 |
| `k8s-security.25` | OPA Gatekeeper: constraint templates and constraints | 6 |
| `k8s-security.26` | Kubernetes Secrets: where they live, who can read them, and what base64 is not | 6 |
| `k8s-security.27` | Encrypting Secrets at rest in etcd: EncryptionConfiguration and KMS v2 | 7 |
| `k8s-security.28` | Isolation and multi-tenancy: namespaces, node isolation and sandboxed runtimes with RuntimeClass | 7 |
| `k8s-security.29` | Pod-to-pod encryption: Cilium transparent encryption and Istio mutual TLS | 7 |
| `k8s-security.30` | SBOMs for images and clusters: bom, Syft and Trivy | 6 |
| `k8s-security.31` | Scanning images for known vulnerabilities with Trivy | 6 |
| `k8s-security.32` | Static analysis of Kubernetes manifests: kubesec and KubeLinter | 6 |
| `k8s-security.33` | Allowing only trusted registries and pinned images | 6 |
| `k8s-security.34` | The ImagePolicyWebhook admission controller: configure it and fail closed | 6 |
| `k8s-security.35` | Kubernetes audit logging: policy levels, stages and API server flags | 7 |
| `k8s-security.36` | Investigating with audit logs: who did what, and when | 6 |
| `k8s-security.37` | Writing and tuning Falco rules: conditions, macros, lists and outputs | 7 |
| `k8s-security.38` | Behavioural detection and the phases of an attack: MITRE ATT&CK for containers | 6 |
| `k8s-security.39` | Immutable containers at runtime: read-only filesystems, no shells and drift detection | 6 |
| `k8s-security.40` | Investigating a suspicious pod: crictl, /proc, processes and connections | 7 |

## `k8s-dev.*`: planned by CB34 (CKAD), written by the CB34 session

Application-developer depth: how to build, configure, ship, observe and expose an app on Kubernetes from the command
line, with the flags and gotchas a developer meets. Current as of Kubernetes v1.37 (Dec 2026), 5-8 minutes,
course-neutral. They build on `k8s-core.*` (pods, Deployments, Services, ConfigMaps, Secrets, volumes) and reuse
CB35's `k8s-security.06`/`.07` (NetworkPolicy), `.14` (RBAC), `.15` (service accounts), `.16` (API access and
admission) and `.23` (securityContext) instead of writing developer copies. Zero to Pro, CKA and KCNA can list any
of them where a hands-on app lesson fits.

| Key | Title | Minutes |
|---|---|---|
| `k8s-dev.01` | kubectl at speed: imperative commands, dry-run YAML, kubectl explain and aliases | 7 |
| `k8s-dev.02` | Container images for Kubernetes: Dockerfiles, multi-stage builds and non-root images | 7 |
| `k8s-dev.03` | Building, tagging, saving and loading images with Docker and Podman | 6 |
| `k8s-dev.04` | Choosing the right workload: Deployment, StatefulSet, DaemonSet, Job or CronJob | 6 |
| `k8s-dev.05` | Jobs in depth: completions, parallelism, backoff limits, deadlines and clean-up | 7 |
| `k8s-dev.06` | CronJobs: schedules, time zones, concurrency policy and history limits | 6 |
| `k8s-dev.07` | Init containers: preparing a pod before the app starts | 6 |
| `k8s-dev.08` | Native sidecar containers: restartPolicy Always and the pod lifecycle | 6 |
| `k8s-dev.09` | Ambassador and adapter patterns: sharing the network and volumes inside a pod | 6 |
| `k8s-dev.10` | Ephemeral volumes: emptyDir, projected, ConfigMap and Secret volumes, and generic ephemeral volumes | 7 |
| `k8s-dev.11` | Rolling updates in depth: maxSurge, maxUnavailable, rollout history, pause and undo | 7 |
| `k8s-dev.12` | Blue/green deployments with two Deployments and a Service selector switch | 6 |
| `k8s-dev.13` | Canary releases with labels, replica ratios and a shared Service | 6 |
| `k8s-dev.14` | Helm for application developers: charts, repositories, releases and Helm 4 | 6 |
| `k8s-dev.15` | Deploying existing charts with Helm: install, values, upgrade, rollback and uninstall | 7 |
| `k8s-dev.16` | Kustomize basics: kustomization.yaml, resources and kubectl apply -k | 6 |
| `k8s-dev.17` | Kustomize overlays: bases, patches, image overrides, name prefixes and generators | 7 |
| `k8s-dev.18` | Probes: startup, liveness and readiness, and how to tune them | 7 |
| `k8s-dev.19` | Container logs with kubectl: containers, previous instances, selectors and follow | 5 |
| `k8s-dev.20` | Monitoring applications with kubectl: describe, events, top and the Metrics API | 6 |
| `k8s-dev.21` | Debugging pods: Pending, ImagePullBackOff, CrashLoopBackOff, OOMKilled and kubectl debug | 8 |
| `k8s-dev.22` | API deprecations: the deprecation policy, api-resources, explain and kubectl convert | 6 |
| `k8s-dev.23` | Using ConfigMaps and Secrets in pods: env, envFrom, volumes, updates and immutable | 7 |
| `k8s-dev.24` | Requests, limits and QoS classes for applications, and resizing pods in place | 7 |
| `k8s-dev.25` | ResourceQuota and LimitRange: namespace budgets and defaults | 6 |
| `k8s-dev.26` | Custom resources: discovering and using CustomResourceDefinitions | 6 |
| `k8s-dev.27` | Operators: the controller pattern, installing an operator and using its custom resources | 6 |
| `k8s-dev.28` | Troubleshooting access to an app: Service selectors, ports, EndpointSlices, DNS and port-forward | 7 |
| `k8s-dev.29` | Ingress rules: hosts, paths, pathType, ingressClassName and default backends | 7 |
