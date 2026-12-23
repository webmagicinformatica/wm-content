# Certified Kubernetes Administrator (CKA): exam guide

Source: the CNCF exam curriculum (github.com/cncf/curriculum, `CKA_Curriculum.pdf` and `cka/README.md`, curriculum
v1.37, last changed 11 Dec 2026), the Linux Foundation CKA certification page
(training.linuxfoundation.org/certification/certified-kubernetes-administrator-cka/) and the Linux Foundation
certification documentation (docs.linuxfoundation.org/tc-docs/certification: "Important Instructions: CKA and CKAD",
"Resources allowed", the Candidate Handbook). Read on 23 Dec 2026. The domains and competencies below are the
curriculum's, in its order. Exam facts change, so lessons must tell learners to check the official page and the
candidate handbook.

**Exam facts (23 Dec 2026):** online, remotely proctored by PSI, performance-based: 15 to 20 tasks solved from a
command line on real Kubernetes clusters. 2 hours. Pass mark: 66%. Based on **Kubernetes v1.37** (the environment
follows the newest minor release within about 4 to 8 weeks of it). US$445 for the exam alone (bundles with THRIVE-ONE
or the LFS258 course cost more), which includes one retake and two attempts at the exam simulator (36 hours of access
each). Twelve months from registration to take the exam. Valid for 2 years. No prerequisites.

**The exam environment:** a remote desktop with a terminal and a browser. Each task names a host; the candidate
connects with `ssh <host>` from the base system (hostname `base`), does the task there and runs `exit` to return to
`base` (nested ssh is not supported; never reboot `base`). The task hosts have `kubectl` with the `k` alias and Bash
completion, `yq`, `curl`, `wget` and `man`; `sudo -i` gives a root shell. Copy and paste in the terminal with
Ctrl+Shift+C and Ctrl+Shift+V; Ctrl+Alt+W instead of Ctrl+W; the Insert key is disabled (use `i` in vim).

**Resources allowed during the exam:** in the remote desktop's browser only: the Kubernetes documentation
(kubernetes.io/docs) and blog (kubernetes.io/blog), the Helm documentation (helm.sh/docs), the Gateway API
documentation (gateway-api.sigs.k8s.io, CKA only) and links in a task's Quick Reference box. Searching inside the docs
is allowed; opening external search results is not.

## Domain: Cluster Architecture, Installation and Configuration (25%)

- Manage role based access control (RBAC)
- Prepare underlying infrastructure for installing a Kubernetes cluster
- Create and manage Kubernetes clusters using kubeadm
- Manage the lifecycle of Kubernetes clusters
- Implement and configure a highly-available control plane
- Use Helm and Kustomize to install cluster components
- Understand extension interfaces (CNI, CSI, CRI, etc.)
- Understand CRDs, install and configure operators

## Domain: Workloads and Scheduling (15%)

- Understand application deployments and how to perform rolling update and rollbacks
- Use ConfigMaps and Secrets to configure applications
- Configure workload autoscaling
- Understand the primitives used to create robust, self-healing, application deployments
- Configure Pod admission and scheduling (limits, node affinity, etc.)

## Domain: Services and Networking (20%)

- Understand connectivity between Pods
- Define and enforce Network Policies
- Use ClusterIP, NodePort, LoadBalancer service types and endpoints
- Use the Gateway API to manage Ingress traffic
- Know how to use Ingress controllers and Ingress resources
- Understand and use CoreDNS

## Domain: Storage (10%)

- Implement storage classes and dynamic volume provisioning
- Configure volume types, access modes and reclaim policies
- Manage persistent volumes and persistent volume claims

## Domain: Troubleshooting (30%)

- Troubleshoot clusters and nodes
- Troubleshoot cluster components
- Monitor cluster and application resource usage
- Manage and evaluate container output streams
- Troubleshoot services and networking

## Current state to teach (Kubernetes v1.37, Dec 2026)

- Ingress NGINX (the community controller) was retired in March 2026: no more releases or security fixes. The
  Ingress API stays; the project recommends the Gateway API (GatewayClass, Gateway, HTTPRoute) for new work.
- kube-proxy `ipvs` mode has been deprecated since v1.35 (KEP-5495; removal planned); iptables and nftables modes remain. kube-dns is
  deprecated; CoreDNS has been the default since v1.13.
- cgroup v2: since v1.35 the kubelet's `failCgroupV1` defaults to true, so nodes need cgroup v2. Swap is supported on
  cgroup v2 nodes (`NodeSwap`), but kubeadm still checks for swap unless configured.
- Static Pods can't reference Secrets or ConfigMaps (enforced in v1.37).
- `kubectl run --filename` is deprecated. `kubectl get -o kyaml` is stable.
- HPA: `autoscaling/v2`; configurable tolerance is stable in v1.37; scale to zero is beta and on by default for
  object and external metrics. `metrics.k8s.io` reached v1 (backs `kubectl top` and the HPA).
- In-place Pod resize is stable (since v1.35); sidecar containers (restartable init containers) are stable (v1.33).
- kubeadm packages come from the community repositories `pkgs.k8s.io` (one repository per minor version).
