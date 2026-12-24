# Shared Google Cloud lessons (wave 8: CB38 Google Cloud Foundation, CB39 Cloud Digital Leader, CB40 Associate Cloud Engineer)

Wave 8 (24 Dec 2026) builds three Google Cloud courses at the same time. They share one set of lessons instead of
three copies (one lesson, one video, many courses: README "One lesson, many courses"). This file registers the shared
keys so no two sessions write the same lesson under different keys.

**Rule:** before writing a new Google Cloud lesson, look here and in `lessons/` on `main`. If a key fits, list it in
your course (with your own `exam` tags) instead of writing a new one. If you need a shared lesson that isn't here,
take the next free number in your own family, add a row here in the same pull request, and merge it to `main` early.
Shared lessons are written course-neutral: no course name, no "in this course", no exam domain names in the script;
exam traps go in the reading text's "Exam tips". Teach the current names (December 2026): Gemini Enterprise Agent
Platform (formerly Vertex AI), Agent Runtime (formerly Vertex AI Agent Engine), Cloud Run functions (formerly Cloud
Functions), Cloud NGFW, Google Cloud Observability.

**Families and owners:**

| Family | Owner (writes it) | Scope |
|---|---|---|
| `gcp-core.*` | CB38 Google Cloud Foundation | the hands-on foundation: infrastructure, hierarchy, billing, IAM, Compute Engine, VPC, storage and databases, Cloud Run, GKE, operations, IaC, security basics |
| `gcp-cdl.*` | CB39 Cloud Digital Leader | business and transformation topics: cloud value, data and AI for the business, modernisation, trust and security posture, scaling with Google Cloud operations and FinOps |
| `gcp-ace.*` | CB40 Associate Cloud Engineer | ACE depth beyond the foundation: e.g. Cloud Identity administration, VM Manager, data product operations, Database Center, Cloud Workstations, notebooks, Agent Runtime deployment |
| `gcp-start.*`, `gcp-iam.*`, `gcp-ops.*`, `gcp-security.*`, `gcp-ai.*` | written earlier (CB2, CB11, CB20) | reuse as written; a new number in these families needs a row here first |

Already written before wave 8 (reuse as written; titles are the library's):

| Key | Title |
|---|---|
| `gcp-start.01` | Set up a Google Cloud lab project: billing, budget alerts, Cloud Shell and gcloud |
| `gcp-start.02` | The resource hierarchy: organization, folders, projects, labels and tags |
| `gcp-iam.01` | Service accounts done right: impersonation, short-lived tokens and Workload Identity Federation |
| `gcp-security.01` | Cloud KMS: key rings, keys, rotation and CMEK |
| `gcp-security.02` | Secret Manager, Parameter Manager and Certificate Manager |
| `gcp-ops.01`-`.07` | Cloud Build, Cloud Deploy, SLOs, collecting logs (Ops Agent, audit logs, VPC Flow Logs), Logs Explorer, Monitoring metrics (custom, log-based, Managed Service for Prometheus), Cloud Trace |
| `gcp-ai.01`-`.10` | Google Cloud AI: agent stack, Agent Search, models, evaluation, Model Armor, Gemini/Gemma/Imagen/Veo, Agent Platform, AI APIs, SAIF, AI infrastructure |
| `k8s-core.01`-`.34`, `core-containers.01`-`.03` | Kubernetes and container foundations (registry `k8s-shared.md`) |

## Planned by CB38 (Google Cloud Foundation), written by the CB38 session

Checked against the current docs and the Associate Cloud Engineer guide v4.0 (live 30 June 2026), so CB40 can list
these with its own `exam` tags, and CB39 can list the overview ones.

| Key | Title | Minutes |
|---|---|---|
| `gcp-core.01` | Google Cloud's global infrastructure: regions, zones and choosing a location | 6 |
| `gcp-core.02` | Ways to work with Google Cloud: the console, Cloud Shell, gcloud, client libraries and APIs | 6 |
| `gcp-core.03` | Cloud Billing: billing accounts, linking projects and billing roles | 6 |
| `gcp-core.04` | Understanding your bill: reports, billing export to BigQuery and labels for cost | 6 |
| `gcp-core.05` | How Google Cloud pricing works: free tier, discounts, the pricing calculator, quotas and limits | 7 |
| `gcp-core.06` | Identities in Google Cloud: Google accounts, Cloud Identity, groups, service accounts and Workforce Identity Federation | 7 |
| `gcp-core.07` | IAM policies: principals, roles, bindings and inheritance | 7 |
| `gcp-core.08` | Basic, predefined and custom roles, and right-sizing access with IAM recommendations | 6 |
| `gcp-core.09` | Service accounts: create, attach and grant, without keys | 6 |
| `gcp-core.10` | Guardrails: organization policies, IAM conditions, deny policies and Privileged Access Manager | 7 |
| `gcp-core.11` | Compute Engine: machine families, machine types and images | 7 |
| `gcp-core.12` | Storage for VMs: Persistent Disk, Hyperdisk and Local SSD, with snapshots and schedules | 7 |
| `gcp-core.13` | Connecting to VMs: SSH, OS Login, IAP TCP forwarding, metadata and startup scripts | 6 |
| `gcp-core.14` | Instance templates and managed instance groups: autoscaling, autohealing and rolling updates | 7 |
| `gcp-core.15` | Spot VMs, availability policies, GPUs and TPUs, and VM Manager | 6 |
| `gcp-core.16` | VPC networks: global networks, regional subnets, IP ranges and routes | 7 |
| `gcp-core.17` | Firewall rules and Cloud NGFW policies: targets, network tags, secure tags and service accounts | 7 |
| `gcp-core.18` | Private and outbound access: static IPs, Cloud NAT, Private Google Access and Cloud DNS | 6 |
| `gcp-core.19` | Cloud Load Balancing: choosing a load balancer, and Network Service Tiers | 7 |
| `gcp-core.20` | Connecting networks: VPC Network Peering, Shared VPC, Cloud VPN and Cloud Interconnect | 7 |
| `gcp-core.21` | Cloud Storage: buckets, objects, storage classes and locations | 6 |
| `gcp-core.22` | Protecting data in Cloud Storage: access control, versioning, soft delete, lifecycle rules and signed URLs | 7 |
| `gcp-core.23` | Choosing a database and storage service: Cloud SQL, AlloyDB, Spanner, Firestore, Bigtable, Memorystore and Filestore | 7 |
| `gcp-core.24` | Cloud SQL in practice: create, connect, back up, high availability and read replicas | 7 |
| `gcp-core.25` | Data and analytics services: BigQuery, Pub/Sub, Dataflow and loading data | 7 |
| `gcp-core.26` | Choosing where code runs: Compute Engine, GKE, Cloud Run, Cloud Run functions and App Engine | 6 |
| `gcp-core.27` | Building and storing images: Cloud Build and Artifact Registry | 6 |
| `gcp-core.28` | Cloud Run services: deploy, revisions, traffic splitting and autoscaling | 7 |
| `gcp-core.29` | Event-driven apps: Cloud Run functions, Cloud Run jobs, Pub/Sub and Eventarc | 7 |
| `gcp-core.30` | Google Kubernetes Engine: Autopilot and Standard, regional and private clusters, node pools | 7 |
| `gcp-core.31` | Running apps on GKE: Artifact Registry, Services, Pod autoscaling and Workload Identity Federation for GKE | 7 |
| `gcp-core.32` | Cloud Monitoring: dashboards, uptime checks and alerting policies | 7 |
| `gcp-core.33` | Routing logs: the Log Router, sinks, log buckets and Log Analytics | 6 |
| `gcp-core.34` | Infrastructure as code on Google Cloud: Terraform, Infrastructure Manager and Config Connector | 7 |
| `gcp-core.35` | Help from the platform: Gemini Cloud Assist, Cloud Hub, Personalized Service Health and Active Assist | 6 |
| `gcp-core.36` | Security foundations: shared responsibility, Security Command Center and VPC Service Controls | 7 |

## Planned by CB39 (Cloud Digital Leader)

(CB39 adds its `gcp-cdl.*` rows here.)

## Planned by CB40 (Associate Cloud Engineer)

(CB40 adds its `gcp-ace.*` rows here.)
