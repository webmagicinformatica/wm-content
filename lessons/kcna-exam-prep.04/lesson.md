# Rapid review: application delivery and cloud native architecture

Your app is built, tested and ready. Now it has to reach the cluster, roll out safely, and stay observable once it runs. That journey covers the last two KCNA domains: Cloud Native Application Delivery (16%) and Cloud Native Architecture (12%), which now includes observability. Together they are roughly 17 of about 60 questions. Use this review to check fast recall.

## Delivery: CI/CD and GitOps

- **Continuous integration (CI)** builds and tests every change. **Continuous delivery** keeps every passing change ready to release; **continuous deployment** releases it automatically.
- Tag images by commit SHA or version, never `latest`, so every deploy is traceable.

| | Push deployment | Pull deployment (GitOps) |
|---|---|---|
| Who deploys | The pipeline runs `kubectl` or `helm` | An agent inside the cluster |
| Credentials | The pipeline holds cluster credentials | The cluster pulls from Git |
| Drift | Not detected | Detected and can be corrected |

The four **OpenGitOps principles**: the desired state is **declarative**; it is **versioned and immutable** (usually in Git); it is **pulled automatically**; and it is **continuously reconciled**, so drift between the cluster and Git is found and can be corrected.

**Argo CD** and **Flux** are both CNCF graduated GitOps tools. Argo CD uses Application resources and a web UI that shows sync and health status. Flux is a set of controllers (the GitOps Toolkit) with GitRepository, Kustomization and HelmRelease resources, driven from the command line.

## Packaging: Helm and Kustomize

| Helm | Kustomize |
|---|---|
| A **chart** is a package of templated manifests | Plain YAML, no templates |
| **Values** files fill in the templates | **Overlays** patch a shared **base** per environment |
| Each install in a cluster is a **release** you can upgrade or roll back | Built into kubectl: `kubectl apply -k` |

## Releasing and rolling back

- **RollingUpdate** (the Deployment default) replaces Pods a few at a time; **Recreate** stops all old Pods, then starts the new ones.
- **Blue-green** runs the new version beside the old and switches traffic at once. **Canary** sends a small share of traffic first, then more, while you watch the metrics.
- **Argo Rollouts** and **Flagger** automate canary and blue-green steps, with metric checks and automatic rollback.

```bash
kubectl rollout status deployment/web
kubectl rollout history deployment/web
kubectl rollout undo deployment/web
```

In GitOps, also check the tool's **sync status**, and fix a bad release by reverting the commit in Git. A manual `kubectl rollout undo` would be reverted by the agent.

To debug a delivery, check `kubectl rollout status` and `kubectl rollout history`, the events, and the GitOps tool's sync and health status; roll back with `kubectl rollout undo` (or a Git revert under GitOps).

## Architecture

- The CNCF definition in short: scalable applications in modern, dynamic environments, built with containers, service meshes, microservices, immutable infrastructure and declarative APIs, as loosely coupled systems that are resilient, manageable and observable.
- **Serverless**: **Knative** runs containers that scale to zero on requests; **KEDA** scales workloads on events such as queue length.
- **Open standards**: OCI (images and runtimes), CRI (kubelet to runtime), CNI (networking), CSI (storage) and OpenTelemetry (telemetry).
- **Cost**: rightsize requests from real usage, autoscale Pods and nodes, and see cost by namespace or label with **OpenCost**.

## Observability

- Three signals: **metrics** (numbers over time), **logs** (records of events) and **traces** (the path of one request across services).
- **Prometheus** pulls (scrapes) metrics from targets and stores them as time series. Short-lived batch jobs can push metrics to the Pushgateway, which Prometheus then scrapes. **Grafana** shows dashboards. **OpenTelemetry** standardises instrumentation for all three signals. **Fluent Bit** and **Fluentd** collect and ship logs. **Jaeger** stores and shows traces.
- An **SLI** measures service health, an **SLO** is the target, and an **SLA** is the contract with customers. The **error budget** is 100% minus the SLO: 99.9% over 30 days allows about 43 minutes of full outage.

## Community

- The **CNCF** is part of the Linux Foundation. Its **Technical Oversight Committee (TOC)** moves projects from **sandbox** to **incubating** to **graduated**.
- Kubernetes is run through **SIGs** (special interest groups); changes are proposed as **KEPs**. It ships about three minor releases a year.
- Roles: **DevOps** (culture and automation), **SRE** (SLOs and error budgets) and **platform engineering** (internal developer platforms).

## Try it

On a kind cluster (`kcna`) in your `kcna-lab/` folder:

```bash
kind create cluster --name kcna
kubectl create deployment web --image=nginx:1.27
kubectl set image deployment/web nginx=nginx:1.27-alpine
kubectl rollout status deployment/web
kubectl rollout history deployment/web
kubectl rollout undo deployment/web
```

1. Create the cluster and the Deployment, then change its image to start a rolling update.
2. Watch the rollout finish, then list the history: you should see two revisions.
3. Undo the rollout and check that the Pods run `nginx:1.27` again with `kubectl describe deployment web`.
4. Clean up: `kind delete cluster --name kcna`.

## Common mistakes

- Listing "pushed by the pipeline" as a GitOps principle. GitOps state is pulled automatically.
- Mixing up Helm and Kustomize: templates and values are Helm; bases and overlays are Kustomize.
- Confusing blue-green (switch all traffic at once) with canary (shift traffic step by step).
- Saying Prometheus receives pushed metrics by default. It pulls them by scraping.
- Treating the SLA and the SLO as the same thing. The SLO is the internal target; the SLA is the contract.

## Key terms

- **GitOps**: running a system from desired state in Git, pulled and reconciled by an agent.
- **Drift**: a difference between the live cluster and the desired state.
- **Release**: one installed instance of a Helm chart.
- **Canary**: a release that receives a small share of traffic first.
- **Error budget**: the unreliability an SLO allows.
