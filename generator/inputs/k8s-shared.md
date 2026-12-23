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

## Planned by CB31 (Kubernetes: Zero to Pro), written by the CB31 session

The foundations every Kubernetes course needs, at the depth a practitioner uses daily (checked against Kubernetes
v1.38, Dec 2026). Deeper exam-specific material belongs in the owning family: Helm and Kustomize *in depth* and
deployment strategies in `k8s-dev.*`, Gateway API *in depth* and CNI internals in `k8s-admin.*`. `k8s-core.29`/`.30`
and `.21` are the introductions those can build on. CB31 also writes two library lessons planned in `library.json`:
`core-containers.01` (Why containers: 'works on my machine', containers vs VMs) and `core-containers.02` (How
containers work inside: images, namespaces and cgroups). CB31 reuses from CB35: `k8s-security.06` (NetworkPolicy)
and `k8s-security.23` (securityContext), and does not write its own.

| Key | Title | Minutes |
|---|---|---|
| `k8s-core.01` | Kubernetes architecture: the control plane, nodes and the reconcile loop | 7 |
| `k8s-core.02` | Kubernetes versions and where clusters run: kind, minikube and managed services | 6 |
| `k8s-core.03` | kubectl essentials: contexts, get, describe, explain and logs | 7 |
| `k8s-core.04` | Kubernetes objects and manifests: apiVersion, kind, metadata, spec and status | 6 |
| `k8s-core.05` | Imperative vs declarative: kubectl create, apply, diff and server-side apply | 6 |
| `k8s-core.06` | Namespaces, labels, selectors and annotations | 6 |
| `k8s-core.07` | Pods: the smallest unit you deploy | 6 |
| `k8s-core.08` | Multi-container Pods: init containers and sidecar containers | 6 |
| `k8s-core.09` | The Pod lifecycle: phases, container states and restart policies | 6 |
| `k8s-core.10` | Health checks: liveness, readiness and startup probes | 7 |
| `k8s-core.11` | Resource requests, limits and QoS classes | 7 |
| `k8s-core.12` | ReplicaSets and Deployments: keeping the right number of Pods running | 6 |
| `k8s-core.13` | Rolling updates and rollbacks with Deployments | 6 |
| `k8s-core.14` | DaemonSets: one Pod on every node | 5 |
| `k8s-core.15` | Jobs and CronJobs: run-to-completion and scheduled work | 6 |
| `k8s-core.16` | StatefulSets: stable names and storage for stateful apps | 7 |
| `k8s-core.17` | The Kubernetes network model: Pod IPs, CNI plugins and kube-proxy | 7 |
| `k8s-core.18` | Services: ClusterIP, NodePort, LoadBalancer and headless | 7 |
| `k8s-core.19` | DNS and service discovery with CoreDNS | 5 |
| `k8s-core.20` | Ingress and Ingress controllers, and the retirement of Ingress NGINX | 6 |
| `k8s-core.21` | Gateway API basics: GatewayClass, Gateway and HTTPRoute | 7 |
| `k8s-core.22` | ConfigMaps and Secrets: configuring applications | 7 |
| `k8s-core.23` | Volumes: emptyDir, hostPath, configMap, Secret and image volumes | 6 |
| `k8s-core.24` | PersistentVolumes, PersistentVolumeClaims and StorageClasses | 7 |
| `k8s-core.25` | How the scheduler places Pods: nodeSelector, node affinity and Pod affinity | 7 |
| `k8s-core.26` | Taints, tolerations, topology spread constraints and Pod priority | 7 |
| `k8s-core.27` | Autoscaling: the Metrics API, HorizontalPodAutoscaler, VerticalPodAutoscaler and node autoscaling | 7 |
| `k8s-core.28` | Disruptions and graceful shutdown: PodDisruptionBudgets, drains and termination | 6 |
| `k8s-core.29` | Helm basics: charts, values, releases and rollbacks | 7 |
| `k8s-core.30` | Kustomize basics: bases, overlays and patches | 6 |
| `k8s-core.31` | Observing workloads: events, logs, the Metrics API and Prometheus | 6 |
| `k8s-core.32` | Troubleshooting workloads: Pending, CrashLoopBackOff, ImagePullBackOff and Services with no endpoints | 8 |
| `k8s-core.33` | Extending Kubernetes: CustomResourceDefinitions and operators | 6 |
| `k8s-core.34` | Upgrades and deprecated APIs: living with the Kubernetes release cycle | 6 |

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

Application-developer depth beyond the `k8s-core.*` introductions: how to build, ship, configure, observe and expose an
app from the command line, with the flags and gotchas exam tasks use. Current as of Kubernetes v1.37 (Dec 2026),
5-7 minutes, course-neutral. CKAD reuses `k8s-core.*` for the introductions (pods, multi-container pods, probes,
requests and limits, Deployments and rolling updates, Jobs, volumes, ConfigMaps and Secrets, Helm and Kustomize basics,
observing and troubleshooting, CRDs and operators, deprecated APIs, Services, Ingress, Gateway API) and CB35's
`k8s-security.01`, `.06`, `.07`, `.14`, `.15`, `.16`, `.23` and `.26`, and writes only what follows. Zero to Pro, CKA
and KCNA can list any of them where a hands-on app lesson fits.

| Key | Title | Minutes |
|---|---|---|
| `k8s-dev.01` | kubectl at speed: imperative commands, dry-run YAML, kubectl explain and aliases | 7 |
| `k8s-dev.02` | Container images for Kubernetes: Dockerfiles, multi-stage builds and non-root images | 7 |
| `k8s-dev.03` | Building, tagging, saving and loading images with Docker and Podman | 6 |
| `k8s-dev.04` | Choosing the right workload: Deployment, StatefulSet, DaemonSet, Job or CronJob | 5 |
| `k8s-dev.05` | Jobs in depth: completions, parallelism, backoff limits, deadlines and clean-up | 7 |
| `k8s-dev.06` | CronJobs in depth: schedules, time zones, concurrency policy and history limits | 6 |
| `k8s-dev.07` | Multi-container patterns in practice: sidecar, ambassador and adapter | 7 |
| `k8s-dev.08` | Blue/green deployments with two Deployments and a Service selector switch | 6 |
| `k8s-dev.09` | Canary releases with labels, replica ratios and a shared Service | 6 |
| `k8s-dev.10` | Deploying existing charts with Helm: repositories, values, upgrade, rollback and template | 7 |
| `k8s-dev.11` | Kustomize in depth: overlays, patches, image overrides and generators | 7 |
| `k8s-dev.12` | Inspecting a running app: kubectl logs, events, top, exec and port-forward | 6 |
| `k8s-dev.13` | kubectl debug: ephemeral containers, debugging copies and node shells | 6 |
| `k8s-dev.14` | Fixing deprecated manifests: api-resources, explain and kubectl convert | 6 |
| `k8s-dev.15` | ConfigMaps and Secrets in depth: envFrom, keys as files, updates and immutable objects | 7 |
| `k8s-dev.16` | ResourceQuota and LimitRange: namespace budgets and defaults | 6 |
| `k8s-dev.17` | Troubleshooting access to an app: Service selectors, ports, EndpointSlices and DNS | 7 |
| `k8s-dev.18` | Ingress rules in depth: hosts, paths, pathType, ingressClassName and default backends | 7 |

## `cloudnative.*`: planned and written by CB32 (KCNA)

Overview depth (what it is, why it exists, the main options, the words that point to each answer), current names as
of Dec 2026, 5-6 minutes, course-neutral. KCNA reuses `k8s-core.*`, `k8s-dev.13` and `.17` (kubectl debug, troubleshooting access)
and `k8s-security.*` (4Cs, NetworkPolicy) for hands-on topics, so these cover only what those families don't.
CB32 also writes the library lesson `core-containers.07` (Beyond Docker: OCI, containerd, Podman and orchestration).

| Key | Title | Minutes |
|---|---|---|
| `cloudnative.01` | What cloud native means: the CNCF definition, microservices and the twelve factors | 6 |
| `cloudnative.02` | Container runtimes in Kubernetes: the CRI, containerd, CRI-O and sandboxed runtimes | 6 |
| `cloudnative.03` | Service mesh: what Istio and Linkerd add, sidecar and ambient modes | 6 |
| `cloudnative.04` | How an API request is checked: authentication, authorization and admission control | 6 |
| `cloudnative.05` | Cloud native application delivery: CI/CD pipelines and container builds | 5 |
| `cloudnative.06` | Progressive delivery: rolling, blue-green and canary with Argo Rollouts and Flagger | 5 |
| `cloudnative.07` | GitOps tools compared: Argo CD and Flux | 5 |
| `cloudnative.08` | Serverless on Kubernetes: Knative, functions and scale to zero | 5 |
| `cloudnative.09` | Open standards that make cloud native portable: OCI, CRI, CNI, CSI and OpenTelemetry | 5 |
| `cloudnative.10` | Telemetry on Kubernetes: Prometheus, OpenTelemetry, Fluent Bit and where signals go | 6 |
| `cloudnative.11` | Cost management for Kubernetes: rightsizing, autoscaling and OpenCost | 5 |
| `cloudnative.12` | The CNCF: governance, the TOC and project maturity (sandbox, incubating, graduated) | 5 |
| `cloudnative.13` | How Kubernetes is built: SIGs, KEPs, the release cycle and how to contribute | 6 |
| `cloudnative.14` | A map of the CNCF landscape: the key projects by category | 6 |
| `cloudnative.15` | Cloud native roles: DevOps, SRE, platform engineering and internal developer platforms | 5 |

## `k8s-admin.*`: planned by CB33 (CKA), written by the CB33 session

Administrator depth: build, run, upgrade, back up and fix a kubeadm cluster, at Kubernetes v1.37 (Dec 2026). 5-8
minutes, course-neutral. They build on `k8s-core.*` and don't repeat it: CKA reuses `k8s-core.*` for the
workload-level basics, `k8s-dev.01` (kubectl at speed), `.10`-`.13`, `.15`-`.18` and
`k8s-security.06`, `.14`, `.15` and `.17` (NetworkPolicy, RBAC, service accounts, CSR and kubeconfig) instead of
writing admin copies. Other courses can reuse any key below (e.g. CKS: `.08` kubeadm upgrade, `.09` etcd backup,
`.10` certificates, `.12` Pod Security Admission; CKAD and Zero to Pro: `.16`, `.17` and `.25` Gateway API).

| Key | Title | Minutes |
|---|---|---|
| `k8s-admin.01` | A practice cluster for administrators: kubeadm on three Multipass VMs | 6 |
| `k8s-admin.02` | Preparing nodes for kubeadm: containerd, cgroup v2, kernel modules, sysctls and swap | 7 |
| `k8s-admin.03` | Installing kubeadm, kubelet and kubectl from the pkgs.k8s.io repositories | 6 |
| `k8s-admin.04` | kubeadm init: the configuration file, control plane static Pods and the admin kubeconfig | 7 |
| `k8s-admin.05` | Installing a CNI plugin and joining worker nodes with kubeadm join | 6 |
| `k8s-admin.06` | Extension interfaces: the CRI, CNI and CSI and what plugs into each | 6 |
| `k8s-admin.07` | Static Pods and the kubelet: the manifests directory, kubelet configuration and mirror Pods | 6 |
| `k8s-admin.08` | Upgrading a kubeadm cluster: control plane first, then each node | 8 |
| `k8s-admin.09` | Backing up and restoring etcd: etcdctl snapshot save and etcdutl snapshot restore | 8 |
| `k8s-admin.10` | Cluster certificates: the kubeadm PKI, checking expiry and renewing | 6 |
| `k8s-admin.11` | A highly available control plane: stacked or external etcd, a load-balanced endpoint and joining control plane nodes | 7 |
| `k8s-admin.12` | Pod admission: admission controllers and Pod Security Admission | 6 |
| `k8s-admin.13` | The Pod network in depth: CNI plugins, routes, overlays and Pod-to-Pod traffic across nodes | 7 |
| `k8s-admin.14` | Services under the hood: EndpointSlices, kube-proxy modes and ExternalName Services | 7 |
| `k8s-admin.15` | CoreDNS in depth: DNS names, the Corefile, Pod DNS policies and fixing DNS | 6 |
| `k8s-admin.16` | The Gateway API in practice: installing an implementation, listeners, hostnames and attaching routes | 7 |
| `k8s-admin.17` | Gateway API traffic management: matching, traffic splitting, redirects, TLS and ReferenceGrants | 7 |
| `k8s-admin.18` | StorageClasses in depth: provisioners, the default class, volumeBindingMode and expansion | 6 |
| `k8s-admin.19` | Persistent volumes for administrators: access modes, reclaim policies, binding and static provisioning | 7 |
| `k8s-admin.20` | A method for troubleshooting Kubernetes: from symptom to cause | 6 |
| `k8s-admin.21` | Container output streams on the node: stdout and stderr, kubelet log files, crictl logs and rotation | 6 |
| `k8s-admin.22` | Troubleshooting nodes: NotReady, the kubelet, containerd, journalctl, crictl and kubectl debug node | 7 |
| `k8s-admin.23` | Troubleshooting the control plane: API server, scheduler, controller manager and etcd | 7 |
| `k8s-admin.24` | Troubleshooting cluster networking: kube-proxy, the CNI plugin, CoreDNS and NetworkPolicies | 7 |
| `k8s-admin.25` | Moving from Ingress to the Gateway API: ingress2gateway and running both side by side | 6 |
