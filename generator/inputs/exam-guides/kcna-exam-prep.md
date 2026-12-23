# Kubernetes and Cloud Native Associate (KCNA): exam guide

Source: CNCF, "Kubernetes and Cloud Native Associate (KCNA) Exam Curriculum" (github.com/cncf/curriculum,
KCNA_Curriculum.pdf), the certification page training.linuxfoundation.org/certification/kubernetes-cloud-native-associate,
the Linux Foundation page "Kubernetes and Cloud Native Associate (KCNA) Upcoming Program Changes"
(training.linuxfoundation.org/kcna-program-changes) and cncf.io/training/certification/kcna. Read on 23 Dec 2026. The
domain names, weights and competencies below are transcribed from the curriculum. The exam facts change, so lessons
must tell learners to check them on the official pages.

**What changed recently:** the curriculum was updated for exams taken on or after 24 November 2025 (the sitting date
decides which version a candidate gets). There are now four domains instead of five: the separate observability
domain was folded into Cloud Native Architecture, Kubernetes Fundamentals went from 46% to 44%, Container
Orchestration from 22% to 28%, and Cloud Native Architecture now holds observability (12% in all). Older study
material that lists five domains (46/22/16/8/8) is out of date.

**Exam facts (23 Dec 2026):** beginner (associate) level, no prerequisites. Online, proctored (PSI secure browser),
multiple-choice exam, 90 minutes. The certification page doesn't print the question count or pass mark; the
Linux Foundation's multiple-choice exam documentation and long-standing candidate reports give 60 questions and a
pass mark of 75%, so lessons say "about 60 questions, 75% to pass, check the official page". US$250 for the exam,
which includes one retake (two attempts); bundles with the LFS250 course or a THRIVE-ONE subscription exist.
12 months to schedule and take the exam after purchase. The certification is valid for 2 years. KCNA is one of the
five certifications needed for the Kubestronaut title (with KCSA, CKA, CKAD and CKS). The curriculum names no
Kubernetes version; v1.38 is current in December 2026 (the CKA, CKAD and CKS curricula are at v1.37), so lessons
teach current Kubernetes and point out recent changes (Ingress NGINX retired, Gateway API, native sidecars,
in-place Pod resize).

**Who it is for:** anyone starting with Kubernetes and cloud native: developers, administrators, architects,
students and managers who want to show they understand the Kubernetes basics and the wider cloud native ecosystem,
as a first step toward the CKA, CKAD and CKS.

## Domain 1: Kubernetes Fundamentals (44%)
- Kubernetes Core Concepts
- Administration
- Scheduling
- Containerization

## Domain 2: Container Orchestration (28%)
- Networking
- Security
- Troubleshooting
- Storage

## Domain 3: Cloud Native Application Delivery (16%)
- Application Delivery
- Debugging

## Domain 4: Cloud Native Architecture (12%)
- Observability
- Cloud Native Ecosystem and Principles
- Cloud Native Community and Collaboration

## What each competency covers (from the curriculum's scope and the Kubernetes and CNCF documentation)

- **Core concepts:** Kubernetes architecture (control plane: kube-apiserver, etcd, kube-scheduler,
  kube-controller-manager, cloud-controller-manager; nodes: kubelet, kube-proxy, container runtime), the API and
  objects, desired state and reconciliation, namespaces, labels and selectors, Pods, Deployments, ReplicaSets,
  DaemonSets, StatefulSets, Jobs and CronJobs, Services, ConfigMaps and Secrets, extending the API with CRDs and
  operators.
- **Administration:** kubectl, kubeconfig and contexts, where clusters run (managed services, kubeadm, kind and
  minikube), versions, upgrades and API deprecations.
- **Scheduling:** the scheduler, requests and limits, nodeSelector and affinity, taints and tolerations, priority,
  autoscaling (HPA, VPA, node autoscaling).
- **Containerization:** containers vs virtual machines, images and registries, namespaces and cgroups, OCI, the
  Container Runtime Interface (containerd, CRI-O), sandboxed runtimes.
- **Networking:** the Kubernetes network model and CNI, Services and kube-proxy, DNS, Ingress and the Gateway API,
  NetworkPolicies, service mesh.
- **Security:** the 4Cs, authentication, authorization (RBAC) and admission, service accounts, Pod Security
  Standards, Secrets, supply chain basics.
- **Troubleshooting and debugging:** Pod states and events, logs, describe, exec, kubectl debug, Services without
  endpoints, DNS problems.
- **Storage:** volumes, PersistentVolumes and PersistentVolumeClaims, StorageClasses and dynamic provisioning, CSI.
- **Application delivery:** CI/CD, GitOps (Argo CD, Flux), Helm and Kustomize, rollout strategies.
- **Observability:** metrics, logs and traces, Prometheus and Grafana, OpenTelemetry, SLIs and SLOs, cost.
- **Ecosystem and principles:** what cloud native means, microservices, serverless (Knative), autoscaling, open
  standards (OCI, CRI, CNI, CSI), the CNCF landscape.
- **Community and collaboration:** CNCF governance (Governing Board, TOC, project maturity levels), Kubernetes SIGs,
  KEPs and the release cycle, roles and personas (DevOps, SRE, platform engineering), open source contribution.
