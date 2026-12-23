# A map of the CNCF landscape: the key projects by category

A teammate asks which tool to use for collecting metrics. Someone else wants certificates issued automatically inside the cluster, and a third person needs to scale an app on the length of a queue. You open the CNCF landscape for answers and find hundreds of names. The way through is to stop reading names and start with categories: every project does a job, and every job has a place on the map.

## What the landscape is

- The **CNCF landscape** lives at landscape.cncf.io. It is an interactive map of cloud native projects and products, kept by the Cloud Native Computing Foundation (CNCF).
- Entries are **grouped by category**, for example runtime, orchestration and management, app definition and development, and observability and analysis. Each category is split into smaller groups such as container runtime, service mesh or container registry. The exact grouping changes over time.
- Most entries are commercial products or open source tools hosted elsewhere. The **CNCF's own projects are marked** apart from the rest, and the filters let you show only them. Those are the ones to learn first.
- **Listed is not the same as CNCF-hosted.** Calico, a widely used network plugin, appears on the map, but it is a project of the company Tigera, not a CNCF project.

## The key projects by job

| Job | CNCF projects to know |
|---|---|
| Container runtime | containerd, CRI-O |
| Networking | Cilium (network plugin), CoreDNS (cluster DNS), Envoy (proxy) |
| Service mesh | Istio, Linkerd |
| Orchestration and scheduling | Kubernetes, KEDA, Karmada, Crossplane |
| Storage | Rook, Longhorn |
| Container registry | Harbor |
| App definition and delivery | Helm, Argo, Flux, Cloud Native Buildpacks, Backstage, Operator Framework |
| Observability | Prometheus, OpenTelemetry, Jaeger, Fluentd and Fluent Bit, Thanos, Cortex |
| Security and policy | Falco, Open Policy Agent and Gatekeeper, Kyverno, cert-manager, SPIFFE and SPIRE, in-toto, TUF |
| Serverless | Knative |
| Edge | KubeEdge |

What each one does, in a sentence:

- **containerd** and **CRI-O** are the container runtimes the kubelet talks to through the Container Runtime Interface (CRI).
- **Cilium** is a network plugin built on eBPF that can also enforce network policies. **CoreDNS** answers name lookups inside the cluster. **Envoy** is a high-performance proxy used inside many gateways and service meshes.
- **Istio** and **Linkerd** are service meshes: encryption, retries and telemetry between services without code changes.
- **Kubernetes** is the orchestrator. **KEDA** scales workloads on events, such as queue length, down to zero. **Karmada** runs applications across many clusters, and **Crossplane** manages cloud resources through the Kubernetes API.
- **Rook** runs storage systems such as Ceph inside the cluster; **Longhorn** provides distributed block storage. **Harbor** is a registry that stores and scans container images.
- **Helm** packages applications as charts. **Argo** and **Flux** deliver applications with GitOps. **Cloud Native Buildpacks** turn source code into images without a Dockerfile. **Backstage** is a developer portal, and the **Operator Framework** helps you build operators.
- **Prometheus** collects and stores metrics. **OpenTelemetry** is the standard way to instrument code for metrics, logs and traces. **Jaeger** stores and shows traces. **Fluentd** and its lighter sibling **Fluent Bit** collect and ship logs. **Thanos** and **Cortex** add long-term, scalable storage for Prometheus metrics.
- **Falco** detects suspicious behaviour in running containers. **Open Policy Agent** (often through **Gatekeeper**) and **Kyverno** check objects against policies at admission. **cert-manager** issues and renews TLS certificates. **SPIFFE** and **SPIRE** give workloads a verifiable identity. **in-toto** and **TUF** (The Update Framework) protect the software supply chain.
- **Knative** runs serverless workloads that scale to zero on requests. **KubeEdge** extends Kubernetes to edge devices.

Many of these are graduated, including Kubernetes, Prometheus, Envoy, containerd, Helm, Argo, Flux, Istio, Falco and OpenTelemetry. Others are at earlier maturity levels, and levels change, so check cncf.io/projects before you rely on one.

## Worked example: answering "which project does X"

Use the same three steps every time:

1. **Find the job** in the question. Ignore product names at first.
2. **Name the category** that job belongs to.
3. **Pick the project** in that category.

| The question describes | Category | Project |
|---|---|---|
| Scale an app to zero when no HTTP requests arrive | Serverless | Knative |
| Run workloads on small devices far from the data centre | Edge | KubeEdge |
| Keep Prometheus metrics for years | Observability | Thanos or Cortex |
| Alert when a shell opens inside a running container | Runtime security | Falco |
| Scale a Deployment on the length of a message queue | Event-driven autoscaling | KEDA |

## Try it

You need only a web browser.

1. Open landscape.cncf.io.
2. Use the filters to show only CNCF projects, and notice how much smaller the map becomes.
3. Find the observability and analysis area and locate Prometheus, OpenTelemetry and Jaeger.
4. Open the card for Falco and read its maturity level, description and repository link.
5. Search for Calico and check whether it is marked as a CNCF project.
6. Nothing was created, so there is nothing to clean up.

## Exam tips

- Exam questions often describe a job and ask for the project. Match the job to the category first, then choose.
- Calico is a common distractor: it is widely used, but it is not a CNCF project.
- Keep the observability tools apart: Prometheus for metrics, Jaeger for traces, Fluentd and Fluent Bit for logs, OpenTelemetry for instrumentation.
- Falco works at runtime; Open Policy Agent, Gatekeeper and Kyverno work at admission, before an object is stored.
- KEDA scales on events such as queues; Knative scales on requests.

## Key terms

- **CNCF landscape**: the interactive map of cloud native projects and products at landscape.cncf.io.
- **Category**: a group of entries on the landscape that do the same kind of job.
- **CNCF project**: a project hosted by the CNCF, at sandbox, incubating or graduated level.
- **Service mesh**: a layer of proxies that handles traffic, security and telemetry between services.
- **Supply chain security**: protecting how software is built, signed and delivered.
