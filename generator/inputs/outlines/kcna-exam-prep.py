"""The planned outline of KCNA: Kubernetes and Cloud Native Associate Exam Prep (wm-lms BLUEPRINT, CB32-03).

Planned in a Claude session from the official CNCF curriculum (generator/inputs/exam-guides/kcna-exam-prep.md, read
23 Dec 2026; four domains since the November 2025 update). Written in Claude sessions, not by the paid API (owner,
22 Dec). Wave 7 shares one Kubernetes library (generator/inputs/k8s-shared.md): this course writes `cloudnative.*`,
`core-containers.07` and four course-only lessons, and reuses `k8s-core.*` (CB31), `k8s-dev.*` (CB34) and
`k8s-security.*` (CB35). Run once to write courses/<slug>.yaml and the lesson and lab meta files (re-running keeps
keys by title; written work is never retitled):

    python3 generator/inputs/outlines/kcna-exam-prep.py

A shared lesson another session plans (`S(...)`) is listed only once its meta.json is on `main`, so this course never
writes a brief for someone else's lesson; until then the run prints which keys are still waiting.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "kcna-exam-prep"

WHERE = "a GitHub Codespace (free monthly hours) or your own computer with Docker, using a kind cluster and kubectl"

WAITING: list[str] = []


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": exam}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, *, analogy=""):
    """A new shared lesson (cloudnative, core-containers): written course-neutral for every course."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


def R(ref, title, exam=()):
    """A shared library lesson reused as written (or planned by its owner): its title, length and brief are the
    library's; only the exam tags are this course's. It keeps its one video (which must name no course: P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    return item


def S(ref, title, exam=()):
    """A shared lesson planned by another wave-7 session (k8s-core, k8s-dev, k8s-security): listed once its owner's
    meta.json is on main, skipped (and reported) until then."""
    if not (ROOT / "lessons" / ref / "meta.json").exists():
        WAITING.append(f"{ref} ({title})")
        return None
    return R(ref, title, exam)


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="10%", env="codespaces"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


def sec(title, lessons, quiz, labs=()):
    return {"title": title, "lessons": [x for x in lessons if x is not None], "labs": list(labs), "quiz": {"focus": quiz}}


S_ = []

# ------------------------------------------------------------------------------------------------ 1
S_.append(sec("Start here: the KCNA exam and how to study", [
    L("The KCNA exam: four domains, about 60 questions, 90 minutes", 5,
      "Explain how the Kubernetes and Cloud Native Associate exam is delivered, scored and weighted, what changed in the November 2025 update, and how this course maps to it.",
      ["who KCNA is for: anyone starting with Kubernetes and cloud native (developers, administrators, architects, students, managers); beginner level, no prerequisites",
       "format: an online, proctored multiple-choice exam (PSI secure browser), 90 minutes, about 60 questions and 75% to pass (the certification page doesn't print these: check the official Linux Foundation pages)",
       "the four domains and weights since the update for exams from 24 November 2025: Kubernetes Fundamentals 44%, Container Orchestration 28%, Cloud Native Application Delivery 16%, Cloud Native Architecture 12%; observability now sits inside Cloud Native Architecture, and older five-domain material (46/22/16/8/8) is out of date",
       "fee US$250 including one retake, 12 months to take it after purchase, valid for 2 years; one of the five certifications for the Kubestronaut title, with KCSA, CKA, CKAD and CKS",
       "the curriculum names no Kubernetes version: the course teaches current Kubernetes (v1.38 in December 2026) and flags recent changes",
       "how the sections, the free kind labs, the section quizzes and the two full practice exams map to the domains, and why Kubernetes Fundamentals gets the most sections"],
      "the four domains as a bar chart of weights, the old five-domain chart fading out beside it, then the course path with each section lighting up its domain.", []),
    R("core-exam.01", "How certification exams work: formats, scoring and booking"),
    R("core-exam.02", "Reading an exam guide: domains, weights and objectives"),
    R("core-exam.03", "A 30-day study plan that works"),
], [
    "The four KCNA domains and their weights",
    "Which domain carries the most weight",
    "Where observability sits after the November 2025 update",
    "The exam's duration and format",
    "The pass mark and approximate number of questions",
    "What the exam fee includes (one retake)",
    "How long the certification stays valid",
    "The certifications that make up Kubestronaut",
    "How to read an exam guide's domains and weights",
    "How to plan study time against domain weights",
]))

# ------------------------------------------------------------------------------------------------ 2
S_.append(sec("Cloud native and containers", [
    N("cloudnative.01", "What cloud native means: the CNCF definition, microservices and the twelve factors", 6,
      "Explain what cloud native means using the CNCF definition, and recognise the traits of a cloud native application.",
      ["the CNCF definition in plain words: scalable applications in modern, dynamic environments (public, private, hybrid clouds), using containers, service meshes, microservices, immutable infrastructure and declarative APIs; loosely coupled systems that are resilient, manageable and observable, with automation so engineers can make high-impact changes frequently and predictably",
       "monolith vs microservices: independent deploys, scaling and teams, at the price of network calls, distributed data and more moving parts",
       "immutable infrastructure: replace, don't patch; containers as the unit of delivery",
       "declarative APIs and desired state: you say what you want, controllers make it so",
       "the twelve-factor app in brief: config in the environment, stateless processes, disposability, dev/prod parity, logs as event streams, backing services as attached resources",
       "resilience and observability as design goals: design for failure, health checks, self-healing",
       "cloud native is not 'runs in the cloud': it is how the software is built and run, anywhere"],
      "a monolith box splitting into small service boxes in containers, then a checklist of cloud native traits ticking: containers, microservices, declarative APIs, immutable, observable, automated.", ["D4"],
      analogy="A monolith is one big shop where a broken till closes everything; microservices are a food court where one stall can close for repairs while the rest keep serving."),
    S("core-containers.01", "Why containers: 'works on my machine', containers vs VMs", ["D1"]),
    S("core-containers.02", "How containers work inside: images, namespaces and cgroups", ["D1"]),
    R("core-containers.03", "Images, layers, tags and digests", ["D1"]),
    N("core-containers.07", "Beyond Docker: OCI, containerd, Podman and orchestration", 6,
      "Explain how Docker, containerd, runc, Podman and the OCI specifications fit together, and why orchestration is the next step.",
      ["Docker is a toolset (CLI, daemon, build) built on lower-level parts; the same images run elsewhere",
       "the Open Container Initiative (OCI, under the Linux Foundation): the image spec, the runtime spec and the distribution spec, so any compliant tool can build, store and run any compliant image",
       "high-level vs low-level runtimes: containerd and CRI-O manage images and container lifecycles; runc (the OCI reference runtime) actually creates the container with namespaces and cgroups; crun as an alternative",
       "Podman: daemonless, rootless-friendly, Docker-compatible CLI; Buildah and BuildKit for building images",
       "image registries (Docker Hub, GitHub Container Registry, cloud registries, Harbor) all speak the OCI distribution spec",
       "why one host is not enough: scheduling across machines, restarts, scaling, networking and rollouts lead to an orchestrator; Kubernetes won, Docker Swarm and Nomad exist",
       "Kubernetes removed dockershim in v1.24: clusters run containerd or CRI-O, and Docker-built images still run unchanged"],
      "a layered stack: Docker CLI and Podman on top, containerd and CRI-O in the middle, runc at the bottom on the Linux kernel, with an OCI badge on the image, runtime and registry arrows; then many hosts joined under an orchestrator.", ["D1"]),
    N("cloudnative.02", "Container runtimes in Kubernetes: the CRI, containerd, CRI-O and sandboxed runtimes", 6,
      "Explain how the kubelet starts containers through the Container Runtime Interface and when a sandboxed runtime is used.",
      ["the Container Runtime Interface (CRI): a gRPC API between the kubelet and a container runtime, so Kubernetes isn't tied to one runtime",
       "CRI runtimes: containerd (with its CRI plugin) and CRI-O (built only for Kubernetes); both call an OCI runtime such as runc",
       "the path of a Pod start: API server → scheduler → kubelet → CRI → runtime pulls the image → OCI runtime creates the containers; the pause (sandbox) container holds the Pod's network namespace",
       "crictl: the CRI debugging CLI on a node (crictl ps, crictl images, crictl logs) as the node-level view below kubectl",
       "sandboxed runtimes for stronger isolation: gVisor (user-space kernel, runsc) and Kata Containers (lightweight VMs); chosen per Pod with a RuntimeClass (runtimeClassName)",
       "dockershim removal in v1.24 and what it meant (nothing for images, a runtime change for nodes)",
       "how to see a node's runtime: kubectl get nodes -o wide shows CONTAINER-RUNTIME"],
      "the kubelet talking over a CRI arrow to containerd or CRI-O, each calling runc; a second Pod with runtimeClassName gvisor going to runsc inside a shield.", ["D1"],
      analogy="The CRI is a universal power socket: the kubelet doesn't care which brand of runtime is plugged in, as long as the plug fits."),
], [
    "The CNCF definition of cloud native",
    "Microservices vs monoliths: benefits and costs",
    "Immutable infrastructure and declarative APIs",
    "Containers vs virtual machines",
    "Linux namespaces and cgroups and what each isolates or limits",
    "Image tags vs digests",
    "The three OCI specifications",
    "containerd, CRI-O and runc: who does what",
    "What the Container Runtime Interface is for",
    "When to use a RuntimeClass with gVisor or Kata Containers",
]))

# ------------------------------------------------------------------------------------------------ 3
S_.append(sec("Kubernetes architecture, the API and kubectl", [
    S("k8s-core.01", "Kubernetes architecture: the control plane, nodes and the reconcile loop", ["D1"]),
    S("k8s-core.02", "Kubernetes versions and where clusters run: kind, minikube and managed services", ["D1"]),
    S("k8s-core.03", "kubectl essentials: contexts, get, describe, explain and logs", ["D1"]),
    S("k8s-core.04", "Kubernetes objects and manifests: apiVersion, kind, metadata, spec and status", ["D1"]),
    S("k8s-core.05", "Imperative vs declarative: kubectl create, apply, diff and server-side apply", ["D1"]),
    S("k8s-core.06", "Namespaces, labels, selectors and annotations", ["D1"]),
    S("k8s-core.33", "Extending Kubernetes: CustomResourceDefinitions and operators", ["D1"]),
    S("k8s-core.34", "Upgrades and deprecated APIs: living with the Kubernetes release cycle", ["D1"]),
], [
    "The control plane components and what each does",
    "The node components: kubelet, kube-proxy and the container runtime",
    "What etcd stores and why it must be backed up",
    "Desired state, controllers and the reconcile loop",
    "The required fields of a manifest: apiVersion, kind, metadata, spec",
    "kubectl apply vs kubectl create",
    "Namespaces and which objects are cluster-scoped",
    "Labels and selectors vs annotations",
    "CustomResourceDefinitions and the operator pattern",
    "The Kubernetes release cadence and API deprecation",
]))

# ------------------------------------------------------------------------------------------------ 4
S_.append(sec("Workloads: Pods, Deployments and friends", [
    S("k8s-core.07", "Pods: the smallest unit you deploy", ["D1"]),
    S("k8s-core.08", "Multi-container Pods: init containers and sidecar containers", ["D1"]),
    S("k8s-core.09", "The Pod lifecycle: phases, container states and restart policies", ["D1"]),
    S("k8s-core.12", "ReplicaSets and Deployments: keeping the right number of Pods running", ["D1"]),
    S("k8s-core.13", "Rolling updates and rollbacks with Deployments", ["D1", "D3"]),
    S("k8s-core.14", "DaemonSets: one Pod on every node", ["D1"]),
    S("k8s-core.15", "Jobs and CronJobs: run-to-completion and scheduled work", ["D1"]),
    S("k8s-core.16", "StatefulSets: stable names and storage for stateful apps", ["D1"]),
], [
    "Why a Pod, not a container, is the smallest deployable unit",
    "Init containers vs sidecar containers",
    "Pod phases and restart policies",
    "How a Deployment uses ReplicaSets",
    "Rolling update and rollback commands",
    "When to use a DaemonSet",
    "Jobs vs CronJobs",
    "What a StatefulSet guarantees that a Deployment doesn't",
    "Choosing the right workload for a scenario",
    "Self-healing when a Pod or node fails",
]))

# ------------------------------------------------------------------------------------------------ 5
S_.append(sec("Configuration, resources and scheduling", [
    S("k8s-core.22", "ConfigMaps and Secrets: configuring applications", ["D1"]),
    S("k8s-core.11", "Resource requests, limits and QoS classes", ["D1"]),
    S("k8s-core.10", "Health checks: liveness, readiness and startup probes", ["D1"]),
    S("k8s-core.25", "How the scheduler places Pods: nodeSelector, node affinity and Pod affinity", ["D1"]),
    S("k8s-core.26", "Taints, tolerations, topology spread constraints and Pod priority", ["D1"]),
    S("k8s-core.27", "Autoscaling: the Metrics API, HorizontalPodAutoscaler, VerticalPodAutoscaler and node autoscaling", ["D1", "D4"]),
], [
    "ConfigMaps vs Secrets",
    "Requests vs limits and what the scheduler uses",
    "The three QoS classes",
    "Liveness vs readiness vs startup probes",
    "The two phases of scheduling: filtering and scoring",
    "nodeSelector vs node affinity",
    "Taints on nodes and tolerations on Pods",
    "What Pod priority and preemption do",
    "HPA vs VPA vs node autoscaling",
    "What the Metrics API (metrics-server) provides",
]))

# ------------------------------------------------------------------------------------------------ 6
S_.append(sec("Networking: Services, DNS, Ingress and the mesh", [
    S("k8s-core.17", "The Kubernetes network model: Pod IPs, CNI plugins and kube-proxy", ["D2"]),
    S("k8s-core.18", "Services: ClusterIP, NodePort, LoadBalancer and headless", ["D2"]),
    S("k8s-core.19", "DNS and service discovery with CoreDNS", ["D2"]),
    S("k8s-core.20", "Ingress and Ingress controllers, and the retirement of Ingress NGINX", ["D2"]),
    S("k8s-core.21", "Gateway API basics: GatewayClass, Gateway and HTTPRoute", ["D2"]),
    S("k8s-security.06", "NetworkPolicy fundamentals: default deny, selectors and how policies add up", ["D2"]),
    N("cloudnative.03", "Service mesh: what Istio and Linkerd add, sidecar and ambient modes", 6,
      "Explain what a service mesh adds on top of Kubernetes networking and recognise the main meshes and data-plane modes.",
      ["the problem: many services calling each other need encryption, retries, timeouts, traffic splitting and telemetry, and coding that into every service is repetitive",
       "a service mesh moves it into the platform: a data plane of proxies that carries the traffic and a control plane that configures them",
       "what it gives you: mutual TLS (mTLS) between services with workload identities, traffic management (retries, timeouts, canary splits, circuit breaking), and golden-signal metrics and traces for every call without code changes",
       "sidecar mode: a proxy container in every Pod (Envoy for Istio, linkerd2-proxy for Linkerd)",
       "Istio ambient mode: no sidecars; a per-node ztunnel for mTLS and layer-4, optional waypoint proxies for layer-7 policies; lower overhead",
       "the main meshes: Istio and Linkerd (both CNCF graduated), Cilium's service mesh (eBPF-based); the Gateway API is also used for mesh routing (the GAMMA initiative)",
       "the cost: more moving parts, latency and resources; adopt a mesh when you need its features, not by default"],
      "two services talking directly, then each Pod gaining a sidecar proxy with a padlock on the link between them and a control plane above; then the same picture in ambient mode with a ztunnel per node instead of sidecars.", ["D2", "D4"],
      analogy="A service mesh is a team of interpreters and couriers: the services just talk, and the couriers handle the locks, the retries and the record of every message."),
], [
    "The Kubernetes network model's rules (every Pod gets an IP, no NAT between Pods)",
    "What a CNI plugin does",
    "ClusterIP vs NodePort vs LoadBalancer vs headless Services",
    "How Pods find Services through CoreDNS names",
    "What kube-proxy does",
    "Ingress vs an Ingress controller",
    "Gateway API resources and roles",
    "Default-deny NetworkPolicies and the CNI requirement",
    "What a service mesh adds: mTLS, traffic management and telemetry",
    "Sidecar vs ambient mesh modes",
]))

# ------------------------------------------------------------------------------------------------ 7
S_.append(sec("Security: the 4Cs, access control and Pod security", [
    S("k8s-security.05", "The 4Cs of cloud native security and the Kubernetes attack surface", ["D2"]),
    N("cloudnative.04", "How an API request is checked: authentication, authorization and admission control", 6,
      "Follow a request to the Kubernetes API server through authentication, authorization and admission, and name the identity of people and workloads.",
      ["every action, from kubectl or a controller, is an HTTPS request to the kube-apiserver; the stages are authentication, then authorization, then admission control, then storage in etcd",
       "authentication: who are you? client certificates, bearer tokens, OpenID Connect (OIDC) from an identity provider; Kubernetes has no User objects, people come from outside; kubeconfig holds clusters, users and contexts",
       "service accounts: the identity of workloads, a namespaced object; Pods get short-lived, bound tokens projected into a volume (no long-lived Secret tokens by default since v1.24)",
       "authorization: are you allowed? RBAC is the standard (Roles, ClusterRoles, RoleBindings, ClusterRoleBindings); Node authorization for kubelets; kubectl auth can-i to check",
       "admission control: should this object be changed or allowed? mutating then validating admission; built-ins such as NamespaceLifecycle, LimitRanger, ResourceQuota and PodSecurity; ValidatingAdmissionPolicy (CEL) and webhooks (OPA Gatekeeper, Kyverno)",
       "least privilege throughout: no cluster-admin for daily work, one service account per app, automountServiceAccountToken: false when a Pod doesn't need the API",
       "audit logging records who did what at the API server"],
      "a request arrow from kubectl passing three gates labelled authentication, authorization and admission before reaching etcd, with a person icon (OIDC user) and a robot icon (service account) both taking the same path.", ["D2"],
      analogy="The API server is an office with three desks: reception checks your badge, security checks your access list, and a final clerk checks your form is filled in properly before it is filed."),
    R("k8s-security.03", "RBAC least privilege for people, pipelines and service accounts", ["D2"]),
    R("k8s-security.01", "Pod Security Standards and Pod Security Admission", ["D2"]),
    S("k8s-security.26", "Kubernetes Secrets: where they live, who can read them, and what base64 is not", ["D2"]),
    R("core-security.10", "Software supply chain: dependencies, SBOMs and signing", ["D2"]),
], [
    "The 4Cs of cloud native security",
    "The three stages a request passes at the API server",
    "Authentication methods and why Kubernetes has no User objects",
    "What a service account is and how Pods get its token",
    "Roles vs ClusterRoles and their bindings",
    "Checking permissions with kubectl auth can-i",
    "Mutating vs validating admission",
    "The three Pod Security Standards levels",
    "Why base64 in a Secret is not encryption",
    "SBOMs and image signing in the supply chain",
]))

# ------------------------------------------------------------------------------------------------ 8
S_.append(sec("Storage for stateful applications", [
    S("k8s-core.23", "Volumes: emptyDir, hostPath, configMap, Secret and image volumes", ["D2"]),
    S("k8s-core.24", "PersistentVolumes, PersistentVolumeClaims and StorageClasses", ["D2"]),
], [
    "Why container filesystems are ephemeral",
    "emptyDir vs hostPath",
    "PersistentVolume vs PersistentVolumeClaim",
    "Static vs dynamic provisioning",
    "What a StorageClass defines",
    "Access modes: ReadWriteOnce, ReadOnlyMany, ReadWriteMany, ReadWriteOncePod",
    "Reclaim policies: Retain and Delete",
    "What the Container Storage Interface (CSI) is for",
    "Storage for StatefulSets with volumeClaimTemplates",
    "Binding a claim to a volume",
]))

# ------------------------------------------------------------------------------------------------ 9
S_.append(sec("Troubleshooting and debugging", [
    S("k8s-core.32", "Troubleshooting workloads: Pending, CrashLoopBackOff, ImagePullBackOff and Services with no endpoints", ["D2", "D3"]),
    S("k8s-dev.13", "kubectl debug: ephemeral containers, debugging copies and node shells", ["D2", "D3"]),
    S("k8s-dev.17", "Troubleshooting access to an app: Service selectors, ports, EndpointSlices and DNS", ["D2", "D3"]),
], [
    "What a Pending Pod usually means",
    "Causes of ImagePullBackOff",
    "Reading CrashLoopBackOff and previous container logs",
    "OOMKilled and memory limits",
    "Events in kubectl describe",
    "kubectl debug and ephemeral containers",
    "A Service with no endpoints: selector and label mismatch",
    "Checking DNS from inside a Pod",
    "kubectl port-forward for testing",
    "A step-by-step troubleshooting order",
]))

# ------------------------------------------------------------------------------------------------ 10
S_.append(sec("Cloud native application delivery: CI/CD, GitOps, Helm and rollouts", [
    N("cloudnative.05", "Cloud native application delivery: CI/CD pipelines and container builds", 5,
      "Describe how code becomes a running workload on Kubernetes through continuous integration and continuous delivery.",
      ["the path: commit → CI builds and tests → container image built and scanned → pushed to a registry with an immutable tag or digest → manifests updated → CD deploys to the cluster",
       "continuous integration vs continuous delivery vs continuous deployment",
       "building images in pipelines: Dockerfiles, multi-stage builds, BuildKit, Buildpacks (CNCF), building without a Docker daemon (Buildah, Kaniko-style builders)",
       "push-based CD (the pipeline runs kubectl or helm against the cluster with credentials) vs pull-based CD (GitOps: an agent in the cluster pulls from Git)",
       "pipeline tools: GitHub Actions, GitLab CI, Jenkins, and Kubernetes-native Tekton (CD Foundation) and Argo Workflows",
       "never deploy :latest: tag by commit SHA or semantic version so every deploy is traceable and reversible",
       "security gates: image scanning, SBOMs and signing (Sigstore cosign) before deploy"],
      "a left-to-right pipeline: commit, build, test, image to a registry, then two paths into the cluster: a pipeline pushing with kubectl, and a GitOps agent pulling from a Git repo.", ["D3"]),
    R("gitops-argo.01", "GitOps principles: declarative, versioned, pulled and continuously reconciled", ["D3"]),
    N("cloudnative.07", "GitOps tools compared: Argo CD and Flux", 5,
      "Compare Argo CD and Flux and pick the right GitOps tool for a team.",
      ["both are CNCF graduated GitOps tools that run in the cluster, watch Git (or Helm and OCI repositories) and reconcile the cluster to it",
       "Argo CD: Application and ApplicationSet resources, AppProjects, a rich web UI showing sync and health status, the argocd CLI, SSO and RBAC for many teams",
       "Flux: a set of controllers (the GitOps Toolkit): source-controller, kustomize-controller, helm-controller, notification-controller and image automation; GitRepository, Kustomization and HelmRelease resources; CLI-first, no built-in UI",
       "shared ideas: drift detection and self-healing, sync from a specific path or branch, Helm and Kustomize support, multi-cluster",
       "how to choose: Argo CD when teams want a UI and application view; Flux when you want composable controllers and Git-driven image updates; both are fine",
       "secrets in GitOps: never plain Secrets in Git; Sealed Secrets, SOPS, or the External Secrets Operator"],
      "two columns, Argo CD and Flux, each showing a Git repo arrow into the cluster with their main resources listed underneath, and a shared middle row of what both do.", ["D3"]),
    S("k8s-core.29", "Helm basics: charts, values, releases and rollbacks", ["D3"]),
    S("k8s-core.30", "Kustomize basics: bases, overlays and patches", ["D3"]),
    N("cloudnative.06", "Progressive delivery: rolling, blue-green and canary with Argo Rollouts and Flagger", 5,
      "Choose a rollout strategy for a release and explain how progressive delivery tools automate it.",
      ["a Deployment's built-in strategies: RollingUpdate (default; maxSurge and maxUnavailable) and Recreate (stop all, then start)",
       "blue-green: run the new version beside the old and switch traffic all at once; instant rollback, double the resources",
       "canary: send a small share of traffic to the new version, watch metrics, then increase step by step",
       "A/B testing and feature flags (OpenFeature, a CNCF project) as release techniques separate from deploys",
       "progressive delivery: automating canary or blue-green steps with analysis against metrics (for example Prometheus error rates) and automatic rollback",
       "the tools: Argo Rollouts (a Rollout resource replacing a Deployment, with steps and analysis) and Flagger (Flux project; works with a service mesh or ingress to shift traffic)",
       "how traffic is split: replica ratios, Ingress or Gateway API weights, or a service mesh"],
      "three timelines side by side: rolling update replacing Pods one by one, blue-green switching a router from blue to green, and a canary dial moving 5%, 25%, 50%, 100% with a metrics check at each step.", ["D3"]),
], [
    "CI vs continuous delivery vs continuous deployment",
    "Why images are tagged by commit SHA or version, not latest",
    "Push-based vs pull-based deployment",
    "The four GitOps principles",
    "Argo CD vs Flux",
    "What a Helm chart, values file and release are",
    "Kustomize bases and overlays",
    "Rolling update vs recreate",
    "Blue-green vs canary",
    "What Argo Rollouts and Flagger automate",
]))

# ------------------------------------------------------------------------------------------------ 11
S_.append(sec("Cloud native architecture: serverless, standards, cost and roles", [
    N("cloudnative.08", "Serverless on Kubernetes: Knative, functions and scale to zero", 5,
      "Explain serverless and functions as a service, and how Knative brings scale-to-zero to Kubernetes.",
      ["serverless: you deploy code or a container and the platform handles servers, scaling and often billing per use; functions as a service (FaaS) runs small functions on events",
       "cloud examples (AWS Lambda, Azure Functions, Google Cloud Run) vs serverless on your own cluster",
       "Knative (CNCF graduated): Knative Serving runs stateless containers with request-driven autoscaling, including scale to zero and revisions with traffic splitting; Knative Eventing routes events (CloudEvents) from sources to services",
       "KEDA (CNCF graduated): event-driven autoscaling for any Deployment from queue length or other event sources, also to zero",
       "CloudEvents: the CNCF standard format for describing events",
       "trade-offs: cold starts when scaling from zero, limits on long-running work, less control; good for spiky, event-driven workloads"],
      "a request counter dropping to zero and the Pods disappearing, then one request arriving and a Pod starting (cold start); beside it events flowing from a queue into a KEDA scaler.", ["D4"]),
    N("cloudnative.09", "Open standards that make cloud native portable: OCI, CRI, CNI, CSI and OpenTelemetry", 5,
      "Name the open standards behind cloud native tools and say what each one makes interchangeable.",
      ["why standards matter: you can swap one implementation for another without rewriting everything, and avoid vendor lock-in",
       "OCI: image, runtime and distribution specs (any builder, any registry, any runtime)",
       "CRI: kubelet to container runtime (containerd, CRI-O)",
       "CNI: Container Network Interface, kubelet to network plugins (Calico, Cilium, Flannel)",
       "CSI: Container Storage Interface, Kubernetes to storage drivers (cloud disks, Ceph via Rook, and others)",
       "the Gateway API as a standard, portable routing API implemented by many controllers",
       "OpenTelemetry: one standard for telemetry (APIs, SDKs, the OTLP protocol, the Collector) across languages and backends; CloudEvents for events",
       "the archived Service Mesh Interface (SMI, archived 2023) as a reminder that the Gateway API's GAMMA work replaced it"],
      "Kubernetes in the centre with four plugs labelled CRI, CNI, CSI and OCI, each with several interchangeable products clicking in, and an OpenTelemetry pipe leading out to several backends.", ["D4"]),
    N("cloudnative.11", "Cost management for Kubernetes: rightsizing, autoscaling and OpenCost", 5,
      "Explain where Kubernetes costs come from and the main ways to see and reduce them.",
      ["costs come from nodes (and their size), storage, load balancers and data transfer; Pods use nodes through their requests",
       "over-requesting wastes money (requested but unused capacity); under-requesting risks throttling and OOM kills",
       "rightsizing requests from real usage (metrics, VPA recommendations)",
       "autoscaling to match demand: HPA for Pods, node autoscaling (Cluster Autoscaler, Karpenter) to add and remove nodes, scale to zero for idle workloads",
       "cheaper capacity: spot or preemptible nodes for interruptible work, right instance types, bin packing",
       "visibility: labels and namespaces per team, OpenCost (CNCF) for cost allocation by namespace, workload or label; FinOps as the practice of sharing cost ownership with engineering",
       "quotas and LimitRanges to stop one team using everything"],
      "a node drawn as a box with Pods sized by requests; empty requested space shaded as waste, then the Pods shrinking to real usage and a node being removed; a cost-by-namespace bar chart at the end.", ["D4"]),
    N("cloudnative.15", "Cloud native roles: DevOps, SRE, platform engineering and internal developer platforms", 5,
      "Describe the main cloud native roles and personas and what each one is responsible for.",
      ["DevOps: a culture and practice joining development and operations: automation, CI/CD, shared ownership, fast feedback",
       "Site Reliability Engineering (SRE): operations as a software problem; SLOs and error budgets, toil reduction, incident response and blameless postmortems",
       "platform engineering: a team that builds an internal developer platform (IDP) with golden paths so application teams self-serve infrastructure; Backstage (CNCF) as a developer portal",
       "other personas: cluster administrator, application developer, security engineer (DevSecOps), cloud architect, FinOps practitioner",
       "how they meet on Kubernetes: platform teams run clusters and policies, developers ship workloads through the platform, SREs own reliability targets",
       "the CNCF's role in careers: certifications (KCNA, KCSA, CKA, CKAD, CKS), Kubestronaut, and the community as a place to learn"],
      "four role cards (DevOps, SRE, platform engineer, developer) arranged around a Kubernetes cluster, with arrows showing the platform team providing golden paths that the developer uses.", ["D4"]),
], [
    "What serverless and FaaS mean",
    "What Knative Serving and Knative Eventing do",
    "Scale to zero and cold starts",
    "Event-driven autoscaling with KEDA",
    "What the OCI, CRI, CNI and CSI standardise",
    "What OpenTelemetry standardises",
    "Where Kubernetes costs come from and rightsizing",
    "OpenCost and FinOps",
    "SRE practices: SLOs, error budgets and toil",
    "Platform engineering and internal developer platforms",
]))

# ------------------------------------------------------------------------------------------------ 12
S_.append(sec("Observability: metrics, logs, traces and Prometheus", [
    R("core-obs.01", "Monitoring vs observability: metrics, logs and traces", ["D4"]),
    R("core-obs.02", "Metrics: counters, gauges, histograms and the RED and USE methods", ["D4"]),
    R("core-obs.04", "Distributed tracing and OpenTelemetry in one picture", ["D4"]),
    R("core-obs.06", "SLIs, SLOs and error budgets", ["D4"]),
    R("obs-prometheus.01", "Prometheus architecture: server, TSDB, exporters, Pushgateway and Alertmanager", ["D4"]),
    N("cloudnative.10", "Telemetry on Kubernetes: Prometheus, OpenTelemetry, Fluent Bit and where signals go", 6,
      "Describe how metrics, logs and traces are collected from a Kubernetes cluster and which tools handle each signal.",
      ["metrics: metrics-server feeds the Metrics API for kubectl top and autoscaling (not for monitoring history); Prometheus scrapes /metrics endpoints of applications, kube-state-metrics (object state) and node exporter (node health); the Prometheus Operator and ServiceMonitor resources; Grafana for dashboards",
       "logs: containers write to stdout and stderr, the runtime stores them on the node, kubectl logs reads them; a node-level agent (Fluent Bit or Fluentd, a DaemonSet) ships them to a backend such as Loki or Elasticsearch; logs are lost with the node unless shipped",
       "traces: applications instrumented with OpenTelemetry send spans over OTLP to an OpenTelemetry Collector, which exports to Jaeger, Tempo or a vendor",
       "the OpenTelemetry Collector as one pipeline for all three signals (receivers, processors, exporters), often as a DaemonSet plus a gateway",
       "Kubernetes events as a fourth source: short-lived (about an hour by default), so export them if you need history",
       "CNCF status: Prometheus, Fluentd, Jaeger and OpenTelemetry (since May 2026) are graduated"],
      "a cluster with Pods; three coloured streams leaving it: metrics scraped by Prometheus into Grafana, logs carried by a Fluent Bit DaemonSet to Loki, traces sent through an OpenTelemetry Collector to Jaeger.", ["D4"]),
], [
    "Monitoring vs observability",
    "Metrics, logs and traces: what each is best for",
    "Counters vs gauges vs histograms",
    "Traces and spans",
    "SLIs, SLOs, SLAs and error budgets",
    "Prometheus's pull model and its main components",
    "metrics-server vs Prometheus",
    "How container logs are collected with a node-level agent",
    "What the OpenTelemetry Collector does",
    "Which CNCF project handles which signal",
]))

# ------------------------------------------------------------------------------------------------ 13
S_.append(sec("The cloud native community and how Kubernetes is built", [
    N("cloudnative.12", "The CNCF: governance, the TOC and project maturity (sandbox, incubating, graduated)", 5,
      "Explain how the CNCF is organised and what sandbox, incubating and graduated mean for a project.",
      ["the Cloud Native Computing Foundation: part of the Linux Foundation, founded in 2015 with Kubernetes (donated by Google) as its first project; a vendor-neutral home for open source cloud native projects",
       "governance: the Governing Board (budget, marketing, business), the Technical Oversight Committee (TOC: technical vision, accepts projects and moves them between levels), Technical Advisory Groups (TAGs, for example security, observability) and the End User Community",
       "maturity levels: Sandbox (early, experimental), Incubating (used in production by several adopters, healthy contributors), Graduated (widely adopted, security audit, governance and committers from several organisations)",
       "graduated examples: Kubernetes, Prometheus, Envoy, CoreDNS, containerd, etcd, Helm, Argo, Flux, Istio, Linkerd, Cilium, Jaeger, Fluentd, Harbor, Falco, Knative, KEDA",
       "what the CNCF provides: neutral IP and trademark ownership, events (KubeCon + CloudNativeCon), certifications and training with the Linux Foundation, conformance programs (Certified Kubernetes)",
       "a project can be archived when it is no longer maintained"],
      "a three-step staircase labelled Sandbox, Incubating, Graduated with example project names on each step, and the TOC at the top deciding who moves up.", ["D4"]),
    N("cloudnative.13", "How Kubernetes is built: SIGs, KEPs, the release cycle and how to contribute", 6,
      "Describe how the Kubernetes project is organised and how a feature moves from proposal to stable.",
      ["open governance: the Steering Committee, Special Interest Groups (SIGs, for example SIG Network, SIG Node, SIG Storage, SIG Security, SIG Release, SIG Docs), Working Groups and committees",
       "Kubernetes Enhancement Proposals (KEPs): how significant changes are proposed, discussed and tracked",
       "feature stages: alpha (off by default, behind a feature gate), beta (on by default for most features since v1.24 new beta APIs are off by default), stable or GA",
       "the release cycle: about three minor releases a year (roughly every 15 weeks); each minor version gets about 14 months of patch support; the latest three minor versions are supported",
       "deprecation policy: GA APIs aren't removed within a major version; beta APIs are supported for a period after deprecation; release notes and deprecation guides warn ahead",
       "how to contribute: documentation, issues, code reviews, SIG meetings, the contributor guide, Slack (kubernetes.slack.com), good first issues; the code of conduct (CNCF Code of Conduct) applies everywhere",
       "conformance: Certified Kubernetes distributions pass the conformance tests (Sonobuoy) so workloads stay portable"],
      "a flow from an idea to a KEP, through a SIG review, then alpha, beta and stable boxes across three release trains on a calendar.", ["D4"]),
    N("cloudnative.14", "A map of the CNCF landscape: the key projects by category", 6,
      "Navigate the CNCF landscape and name the main project for each cloud native job.",
      ["the landscape (landscape.cncf.io) groups hundreds of projects and products by category; the bold ones to know are CNCF projects",
       "runtime: containerd, CRI-O; networking: Cilium, Calico (not a CNCF project but widely used), CoreDNS, Envoy; service mesh: Istio, Linkerd",
       "orchestration and scheduling: Kubernetes, KEDA, Karmada and Crossplane for multi-cluster and cloud resources; storage: Rook, Longhorn; registry: Harbor",
       "app definition and delivery: Helm, Argo, Flux, Buildpacks, Backstage, Operator Framework",
       "observability: Prometheus, OpenTelemetry, Jaeger, Fluentd and Fluent Bit, Thanos and Cortex for long-term Prometheus storage",
       "security and policy: Falco (runtime), Open Policy Agent and Gatekeeper, Kyverno, cert-manager, SPIFFE and SPIRE (workload identity), in-toto and TUF (supply chain)",
       "serverless: Knative; edge: KubeEdge; how to answer 'which project does X' questions: match the job to the category first"],
      "a grid of category tiles (runtime, networking, mesh, delivery, observability, security, serverless, storage) filling in with project names one by one.", ["D4"]),
], [
    "What the CNCF is and its relationship to the Linux Foundation",
    "The role of the Technical Oversight Committee",
    "Sandbox vs incubating vs graduated",
    "Examples of graduated CNCF projects",
    "What a SIG is",
    "What a KEP is",
    "Alpha, beta and stable feature stages",
    "How often Kubernetes releases and how long versions are supported",
    "Matching a CNCF project to its category",
    "Ways to contribute and the code of conduct",
]))

# ------------------------------------------------------------------------------------------------ 14
S_.append(sec("Final review and exam day", [
    L("Rapid review: Kubernetes Fundamentals", 6,
      "Recall the highest-yield facts of the largest domain (44%) quickly enough to answer in under a minute each.",
      ["architecture in one breath: kube-apiserver (front door, only component talking to etcd), etcd (key-value store of all cluster state), kube-scheduler (picks a node), kube-controller-manager (controllers that reconcile), cloud-controller-manager; kubelet, kube-proxy, container runtime on each node",
       "objects: Pod (smallest unit), ReplicaSet (keeps N copies), Deployment (rollouts), DaemonSet (one per node), StatefulSet (stable identity and storage), Job and CronJob; manifest fields apiVersion, kind, metadata, spec; status written by the system",
       "namespaces, labels and selectors; cluster-scoped objects (nodes, PersistentVolumes, ClusterRoles, StorageClasses, namespaces)",
       "scheduling: requests drive placement, limits cap use; QoS Guaranteed, Burstable, BestEffort; nodeSelector and affinity attract, taints repel unless tolerated; HPA scales Pods, VPA resizes, node autoscalers add nodes",
       "containers: namespaces isolate, cgroups limit; OCI image, runtime and distribution specs; CRI with containerd or CRI-O; runc; RuntimeClass for gVisor or Kata",
       "administration: kubectl and kubeconfig contexts, managed services vs kubeadm vs kind and minikube, three minor releases a year, CRDs and operators extend the API",
       "the common traps: Deployment vs StatefulSet, Service vs Ingress, liveness vs readiness, taint vs toleration direction"],
      "a fast sequence of fact cards, each flipping from a question to its answer, grouped under core concepts, administration, scheduling and containerization.", []),
    L("Rapid review: Container Orchestration", 6,
      "Recall the key facts of networking, security, troubleshooting and storage (28%) and avoid the common traps.",
      ["networking: every Pod gets its own IP and can reach every other Pod without NAT; CNI plugins implement it; Services give stable virtual IPs and DNS names (my-svc.my-ns.svc.cluster.local); ClusterIP (internal), NodePort, LoadBalancer, headless (no cluster IP); kube-proxy programs the rules; Ingress and the Gateway API for HTTP routing; NetworkPolicies need a CNI that enforces them",
       "service mesh: mTLS, traffic management and telemetry; sidecar vs ambient",
       "security: the 4Cs; authentication → authorization (RBAC) → admission; service accounts for workloads; Pod Security Standards privileged, baseline, restricted enforced by Pod Security Admission labels; Secrets are only base64-encoded unless encryption at rest is set up",
       "troubleshooting order: get, describe (events), logs (and --previous), exec, debug; Pending (no capacity, taints, unbound PVC), ImagePullBackOff (name, tag, registry auth), CrashLoopBackOff (app exits), OOMKilled (memory limit); Service with no endpoints means a selector mismatch",
       "storage: volumes live with the Pod; PersistentVolumes are cluster resources, PersistentVolumeClaims are requests, StorageClasses give dynamic provisioning through CSI drivers; access modes RWO, ROX, RWX, RWOP; reclaim Retain or Delete"],
      "four quadrants (networking, security, troubleshooting, storage) filling with short facts, then three trap cards turning red to green as the right answer is revealed.", []),
    L("Rapid review: application delivery and cloud native architecture", 5,
      "Recall the key facts of application delivery (16%) and cloud native architecture with observability (12%).",
      ["delivery: CI builds and tests, CD deploys; push vs pull (GitOps); the four GitOps principles (declarative, versioned and immutable, pulled automatically, continuously reconciled); Argo CD vs Flux; Helm charts, values and releases vs Kustomize bases and overlays; rolling, recreate, blue-green and canary; Argo Rollouts and Flagger",
       "debugging delivery: rollout status and history, rollback with kubectl rollout undo, sync status in GitOps tools",
       "architecture: the CNCF cloud native definition, microservices, immutable infrastructure, declarative APIs; serverless with Knative and scale to zero, KEDA; open standards OCI, CRI, CNI, CSI, OpenTelemetry; autoscaling and cost (rightsizing, OpenCost)",
       "observability: metrics, logs, traces; Prometheus pulls and stores metrics, Grafana visualises, OpenTelemetry standardises instrumentation, Fluent Bit and Fluentd ship logs, Jaeger stores traces; SLI, SLO, SLA and error budgets",
       "community: CNCF under the Linux Foundation, TOC, sandbox, incubating, graduated; SIGs and KEPs; about three Kubernetes releases a year; roles DevOps, SRE and platform engineering"],
      "two columns of fact cards (delivery, architecture) with a small observability triangle of metrics, logs and traces between them.", []),
    R("core-exam.04", "Answering scenario questions: keywords and elimination"),
    R("core-exam.06", "Using mock tests well: review, gap list and retake"),
    R("core-exam.07", "Exam day: online proctoring checklist and time management"),
], [
    "The control plane component that stores cluster state",
    "The workload for one Pod per node",
    "The QoS class of a Pod with no requests or limits",
    "The Service type for internal-only access",
    "What a Service with no endpoints usually means",
    "The Pod Security Standard that is most restrictive",
    "The four GitOps principles",
    "Blue-green vs canary",
    "The CNCF project maturity levels",
    "Eliminating wrong answers in scenario questions",
]))

# ------------------------------------------------------------------------------------------------ labs
# Eight short labs on one kind cluster named `kcna` (one control plane, two workers), kept between labs and deleted
# after the last one. Public images only (nginx, busybox, a Helm chart from a public repository), so nothing is built.
KEEP = "Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`)."
LABS = {
    2: [LAB("Lab: Create a kind cluster and tour the control plane", 6, 20,
            ["Open a GitHub Codespace from the blank template (or use your own computer with Docker), make the folder `kcna-lab/`, and install kind v0.33.0 and kubectl with the commands the guide gives; check both versions.",
             "Write `kcna-lab/kind.yaml` for one control-plane node and two workers, create the cluster with `kind create cluster --name kcna --config kind.yaml`, and list the nodes with `kubectl get nodes -o wide`.",
             "List the Pods in `kube-system` and match each one to its job: kube-apiserver, etcd, kube-scheduler, kube-controller-manager, CoreDNS, kube-proxy and the kindnet CNI.",
             "Use `kubectl api-resources` to find the short name and scope of Pods, Deployments, Namespaces and Nodes, and `kubectl explain deployment.spec.replicas` to read a field's documentation.",
             "Create a namespace `kcna`, set it as the context's default, then apply a small Pod manifest with two labels and an annotation and select it with `-l`."],
            "`kubectl get nodes` shows three Ready nodes, you can name the job of every `kube-system` Pod, and `kubectl get pods -l app=hello` in the `kcna` namespace returns your Pod.",
            "Delete the test Pod; keep the namespace. " + KEEP)],
    3: [LAB("Lab: Run, update and roll back a Deployment, and run a Job and a DaemonSet", 8, 25,
            ["Apply a Deployment `web` with three replicas of `nginx:1.27` from a manifest, then look at the ReplicaSet and Pods it owns and their owner references.",
             "Delete one Pod and watch the ReplicaSet replace it; scale to five replicas and back to three.",
             "Change the image to `nginx:1.28`, watch the rolling update with `kubectl rollout status`, read `kubectl rollout history`, and roll back with `kubectl rollout undo`.",
             "Run a Job that prints the date three times with `completions: 3`, and a CronJob that runs every minute; check their Pods and logs.",
             "Apply a DaemonSet of `busybox` that sleeps, and see one Pod per worker node (and why the control-plane node is skipped: its taint)."],
            "`web` runs three Pods on the image you rolled back to, the Job shows 3/3 completions, the CronJob has created at least one Job, and the DaemonSet shows one Pod per worker.",
            "Delete the Job, the CronJob and the DaemonSet; keep `web`. " + KEEP)],
    4: [LAB("Lab: Configure an app with a ConfigMap, a Secret, resources, probes and scheduling rules", 6, 25,
            ["Create a ConfigMap with a greeting and a Secret with a token, and give both to a `busybox` Pod as environment variables and as files in a volume; read them from inside the Pod.",
             "Decode the Secret with `kubectl get secret -o jsonpath` and `base64 -d`, to see that base64 is encoding, not encryption.",
             "Add CPU and memory requests and limits to the `web` Deployment and check each Pod's QoS class in `kubectl get pod -o jsonpath='{.status.qosClass}'`.",
             "Add readiness and liveness HTTP probes on port 80 to `web`, then break the readiness path and watch the new Pod stay unready (0/1) without restarting while the rollout waits and the old Pods keep serving; fix it.",
             "Taint one worker with `kubectl taint`, scale `web` and see where new Pods land; add a toleration and a `nodeSelector`, then remove the taint."],
            "The Pod prints the ConfigMap and Secret values, `web` Pods report the Burstable or Guaranteed class you chose, the probes pass, and you have seen a taint keep Pods off a node.",
            "Delete the test Pod, the ConfigMap and the Secret, and remove the taint; keep `web`. " + KEEP)],
    5: [LAB("Lab: Reach an app through a Service and DNS, then lock it down with a NetworkPolicy", 6, 25,
            ["Expose `web` with a ClusterIP Service, look at its cluster IP and its EndpointSlice, and call it from a `busybox` Pod by name, by `web.kcna` and by its full DNS name.",
             "Change the Service to NodePort and reach it from inside a kind node container with `docker exec`.",
             "Create a headless Service for `web` and compare its DNS answer (Pod IPs) with the ClusterIP Service's (one virtual IP).",
             "Apply a default-deny ingress NetworkPolicy to the namespace and watch the call from `busybox` time out (kind's default CNI, kindnet, enforces NetworkPolicy).",
             "Add a policy that allows ingress to `web` only from Pods labelled `access=web`, label the `busybox` Pod, and see the call work again."],
            "`busybox` reaches `web` by its DNS names, the headless Service returns Pod IPs, and with the policies in place only Pods labelled `access=web` can reach `web`.",
            "Delete the NetworkPolicies, the headless Service and the `busybox` Pod; keep `web` and its Service. " + KEEP)],
    6: [LAB("Lab: Give a service account least-privilege RBAC and enforce Pod Security Admission", 4, 20,
            ["Create a service account `reader` and check with `kubectl auth can-i --as=system:serviceaccount:kcna:reader` that it can do nothing yet.",
             "Create a Role that allows get, list and watch on Pods, bind it to `reader` with a RoleBinding, and check again: Pods yes, Secrets and deletes no.",
             "Run a Pod as `reader`, request a short-lived token with `kubectl create token reader`, and look at the projected token volume mounted in the Pod.",
             "Label a new namespace `psa-demo` with `pod-security.kubernetes.io/enforce=restricted`, try to create a privileged Pod and read the rejection, then create a Pod that meets the restricted standard."],
            "`kubectl auth can-i` shows `reader` can list Pods but not read Secrets or delete Pods, and the restricted namespace rejects the privileged Pod and accepts the compliant one.",
            "Delete the `psa-demo` namespace, the test Pod, the Role, the RoleBinding and the service account. " + KEEP)],
    7: [LAB("Lab: Keep data across Pod restarts with a PersistentVolumeClaim", 2, 15,
            ["Look at kind's default StorageClass with `kubectl get storageclass` and read its provisioner, reclaim policy and volume binding mode.",
             "Create a 1Gi PersistentVolumeClaim and see it stay Pending until a Pod uses it (WaitForFirstConsumer).",
             "Run a `busybox` Pod that mounts the claim and writes a file; see the PersistentVolume that was created and bound.",
             "Delete the Pod, start a new one with the same claim, and read the file back; compare with an emptyDir volume, whose data goes with the Pod."],
            "The claim is Bound to a dynamically created PersistentVolume, and the file written by the first Pod is read by the second.",
            "Delete the Pods and the claim, and check the PersistentVolume is removed by the Delete reclaim policy. " + KEEP)],
    8: [LAB("Lab: Fix three broken workloads", 3, 20,
            ["Apply the guide's three broken manifests: a Deployment with an image tag that doesn't exist, a Pod whose command exits at once, and a Deployment requesting more CPU than any node has.",
             "For each, find the cause with `kubectl get`, `kubectl describe` (events), `kubectl logs --previous` and `kubectl events`, and name the status you see: ImagePullBackOff, CrashLoopBackOff and Pending.",
             "Fix each one, then apply a Service whose selector doesn't match its Pods, see its EndpointSlice is empty, and fix the selector.",
             "Start an ephemeral debug container in a running `web` Pod with `kubectl debug -it --image=busybox --target=nginx` and look at the processes it shares."],
            "All three workloads run after your fixes, the Service has endpoints, and you have opened an ephemeral debug container.",
            "Delete the fixed test workloads and the extra Service. " + KEEP)],
    9: [LAB("Lab: Install an app with Helm and change it per environment with Kustomize", 5, 25,
            ["Install Helm with the command the guide gives and install the public podinfo chart from its OCI registry as release `demo`, with one value set on the command line.",
             "List releases, upgrade `demo` with a values file that changes the replica count, read `helm history`, and roll back to revision 1.",
             "Write a Kustomize base for `web` (Deployment and Service) and two overlays, `dev` (1 replica) and `prod` (3 replicas and an extra label); preview each with `kubectl kustomize` and apply `prod` with `kubectl apply -k`.",
             "Finish the course labs: uninstall `demo`, then delete the cluster."],
            "`helm history demo` shows the install, upgrade and rollback; `kubectl kustomize overlays/dev` and `overlays/prod` render different replica counts; then the cluster is deleted.",
            "Run `helm uninstall demo` and `kind delete cluster --name kcna`, check `kind get clusters` lists nothing, and stop or delete the Codespace."),
        ],
}
for i, labs in LABS.items():
    S_[i]["labs"] = labs


OUTLINE = {
    "slug": SLUG,
    "title": "KCNA: Kubernetes and Cloud Native Associate Exam Prep",
    "subtitle": "Kubernetes fundamentals, container orchestration, cloud native delivery and architecture, and how to pass the CNCF KCNA exam",
    "level": "beginner",
    "project": "A free kind cluster in a GitHub Codespace or on the learner's computer: explore the architecture, run "
               "Deployments, configure and schedule Pods, expose them with Services and NetworkPolicies, lock them down "
               "with RBAC and Pod Security, add storage, fix broken workloads and ship an app with Helm and Kustomize",
    "prerequisites": [],
    "exam": {"code": "KCNA", "domains": [
        {"tag": "D1", "name": "Kubernetes Fundamentals", "weight": "44%"},
        {"tag": "D2", "name": "Container Orchestration", "weight": "28%"},
        {"tag": "D3", "name": "Cloud Native Application Delivery", "weight": "16%"},
        {"tag": "D4", "name": "Cloud Native Architecture", "weight": "12%"},
    ]},
    "page": {
        "description": (
            "<p>Prepare for the <strong>Kubernetes and Cloud Native Associate (KCNA)</strong> exam from the CNCF and the "
            "Linux Foundation with short video lessons that explain Kubernetes and cloud native in plain English: "
            "containers and runtimes, the Kubernetes architecture and API, Pods, Deployments and other workloads, "
            "scheduling, Services, DNS, Ingress and the Gateway API, security with RBAC and Pod Security, storage, "
            "troubleshooting, GitOps, Helm and CI/CD, observability and the CNCF community.</p>"
            "<p>Every section follows the current four-domain curriculum (updated November 2025), with each lesson "
            "tagged by domain, a 10-question quiz with explained answers and hands-on labs that run free on a kind "
            "cluster in a GitHub Codespace or on your own computer. The course ends with rapid reviews of every domain "
            "and exam-day strategy, and two full-length practice exams test you by the official weights.</p>"
        ),
        "highlights": [
            "Follows the four domains and weights of the current KCNA curriculum (November 2025 update)",
            "Short video lessons, each tagged with its exam domain",
            "A 10-question quiz with explained answers after every section",
            "Free hands-on labs on a kind cluster in a Codespace or on your computer",
            "The wider ecosystem made simple: GitOps, service mesh, serverless, observability and the CNCF",
            "Rapid reviews of every domain and two full-length practice exams",
        ],
        "who_this_is_for": [
            "Anyone preparing for the Kubernetes and Cloud Native Associate (KCNA) exam",
            "Developers, administrators and students starting with Kubernetes",
            "Managers and architects who want a clear map of the cloud native ecosystem",
            "Anyone planning the CKA, CKAD or CKS who wants the foundations first",
        ],
        "prerequisites": [
            "Comfort with a terminal and basic Linux commands",
            "No Kubernetes experience needed; the labs give every command",
            "A free GitHub account for a Codespace, or Docker on your own computer",
        ],
        "learning_outcomes": [
            "Explain cloud native principles, containers, OCI and container runtimes",
            "Describe the Kubernetes architecture, API objects and how controllers reconcile desired state",
            "Run and update workloads with Pods, Deployments, DaemonSets, StatefulSets, Jobs and CronJobs",
            "Configure applications and control scheduling with requests, limits, affinity, taints and autoscaling",
            "Expose applications with Services, DNS, Ingress and the Gateway API, and restrict traffic with NetworkPolicies",
            "Secure workloads with authentication, RBAC, admission and Pod Security Standards",
            "Add persistent storage and troubleshoot broken Pods and Services",
            "Deliver applications with CI/CD, GitOps, Helm and Kustomize, and describe observability and the CNCF community",
        ],
        "seo_title": "KCNA Exam Prep: Kubernetes and Cloud Native Associate Course",
        "seo_description": "Prepare for the CNCF KCNA exam: Kubernetes fundamentals, orchestration, GitOps, observability and the cloud native ecosystem, with quizzes and free labs.",
        "tools": ["Kubernetes", "kubectl", "kind", "Helm", "Kustomize", "Prometheus", "Argo CD", "containerd"],
    },
    "sections": S_,
    "notes": [
        "Built from the official CNCF curriculum (generator/inputs/exam-guides/kcna-exam-prep.md, read 23 Dec 2026): four domains, 44/28/16/12%, since the update for exams from 24 November 2025 (observability folded into Cloud Native Architecture). Say 'about 60 questions, 75% to pass, check the official page' for the exam facts.",
        "Teach current Kubernetes (v1.38 in December 2026) and current names: Ingress NGINX is retired (use another Ingress controller or the Gateway API), native sidecar containers, in-place Pod resize, bound service account tokens, Pod Security Admission (PodSecurityPolicy was removed in v1.25), dockershim removed in v1.24. Never invent flags, fields or defaults: use only what kubernetes.io and the projects' docs state.",
        "Labs run free on a kind cluster (kind v0.33.0, whose default node image is Kubernetes v1.37.0; the lessons teach v1.38, and nothing the labs use differs) with kubectl in a GitHub Codespace (blank template, Docker available) or on the learner's computer with Docker, in one folder `kcna-lab/`. Every lab gives full file contents, checks with kubectl, and ends with how to delete the cluster (`kind delete cluster --name kcna`) and stop the Codespace.",
        "New shared lessons are written course-neutral (no 'in this course', no exam domain names in the video script; exam traps go in the reading text's 'Exam tips'): cloudnative.01-.15 (KCNA), core-containers.07. Reused as written or as their owners write them: core-exam.*, core-containers.*, core-obs.*, obs-prometheus.01, gitops-argo.01, core-security.10, k8s-security.*, k8s-core.* (CB31), k8s-dev.13 and .17 (CB34).",
    ],
    "source": "planned in a Claude session from the official CNCF curriculum; content written in Claude sessions (owner, 22 Dec)",
}


def main() -> int:
    if WAITING:
        print(f"waiting for {len(WAITING)} shared lessons planned by other sessions (not listed yet):\n  " + "\n  ".join(WAITING))
        # Until they are on main, sections with nothing listed yet are left out (lessons only; labs and quizzes
        # are written once every section is complete, so their section numbers never change).
        OUTLINE["sections"] = [s for s in S_ if s["lessons"]]
        for s in OUTLINE["sections"]:
            s["labs"] = []
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
