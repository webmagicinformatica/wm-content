# Shared Google Cloud lessons (wave 8: CB38 Google Cloud Foundation, CB39 Cloud Digital Leader, CB40 Associate Cloud Engineer)

Wave 8 (24 Dec 2026) builds three Google Cloud courses at the same time. They share one set of lessons instead of
three copies (one lesson, one video, many courses: README "One lesson, many courses"). This file registers the shared
keys so no two sessions write the same lesson under different keys.

**Rule:** before writing a new Google Cloud lesson, look here and in `lessons/` on `main`. If a key fits, list it in
your course (with your own `exam` tags) instead of writing a new one. If you need a shared lesson that isn't here, take
the next free number in your own family, add a row here in the same pull request, and merge it to `main` early.
Shared lessons are written course-neutral: no course name, no "in this course", no exam names or section numbers in
the script; exam traps go in the reading text's "Exam tips". Product names are the Dec 2026 ones (Gemini Enterprise
Agent Platform, not Vertex AI; Managed Service for Apache Spark, not Dataproc, where the official docs use it).

**Families and owners:**

| Family | Owner (writes it) | Scope |
|---|---|---|
| `gcp-core.*` | CB38 Google Cloud Foundation | hands-on foundations: console, gcloud, IAM in practice, VPC, Compute Engine, GKE, Cloud Run, storage and databases in practice |
| `gcp-cdl.*` | CB39 Cloud Digital Leader | the business and concept view: cloud and transformation concepts, data and AI value, product-choice overviews, security and trust concepts, cost governance and reliability concepts |
| `gcp-ace.*` | CB40 Associate Cloud Engineer | administrator depth: setting up projects and billing, planning and deploying, operations, access and security tasks |
| `gcp-pca.*` | CB41 Professional Cloud Architect | architect depth: requirements, availability and DR, design choices, migration, AI architecture, security and compliance design, processes and operations |

Already written before wave 8 (reuse as written): `gcp-start.01` (lab project, budget alerts, Cloud Shell, gcloud),
`gcp-start.02` (resource hierarchy), `gcp-iam.01`, `gcp-security.01`-`.02` (Cloud KMS; Secret Manager),
`gcp-ops.01`-`.07` (Cloud Build, Cloud Deploy, SLOs, logging, monitoring, trace), `gcp-ai.01`-`.10` (agent stack,
Agent Search, models, evaluation, Model Armor, foundation models, Agent Platform, pre-built AI APIs, SAIF, AI
Hypercomputer), `core-exam.*`, `core-ai.*`, `core-security.*`.

**Overlap rule between `gcp-cdl.*` and `gcp-core.*`:** `gcp-cdl.*` lessons explain *what a product is for and when a
business picks it* (no commands, no console clicks). `gcp-core.*` lessons show *how to use it*. A foundation course can
list a `gcp-cdl.*` overview before its own hands-on `gcp-core.*` lesson, and the Digital Leader course can list a
`gcp-core.*` lesson when it fits.

## Planned by CB39 (Cloud Digital Leader), written by the CB39 session

Checked against the Cloud Digital Leader exam guide launched 12 Aug 2026. 5-6 minutes each.

| Key | Title |
|---|---|
| `gcp-cdl.01` | Cloud, infrastructure, open source and open standards: the words of digital transformation |
| `gcp-cdl.02` | What the cloud gives a business: scale, speed, cost, reach and insight |
| `gcp-cdl.03` | Why organisations transform, what holds them back, and the cost of standing still |
| `gcp-cdl.04` | What sets Google Cloud apart: AI, openness, data, security and its global network |
| `gcp-cdl.05` | Private cloud, hybrid cloud and multicloud: which fits which business |
| `gcp-cdl.06` | Networking basics: IP addresses, DNS, latency and bandwidth |
| `gcp-cdl.07` | Google's global network: regions, zones and edge locations |
| `gcp-cdl.08` | IaaS, PaaS and SaaS: what you manage and what you hand over |
| `gcp-cdl.09` | Why data matters, and databases vs data warehouses vs data lakes |
| `gcp-cdl.10` | Types of data: first, second and third party; structured, semi-structured and unstructured |
| `gcp-cdl.11` | The data supply chain: from data genesis to data activation |
| `gcp-cdl.12` | Data governance, openness and breaking down data silos |
| `gcp-cdl.13` | Choosing a Google Cloud database: Cloud SQL, AlloyDB, Spanner, Bigtable and Firestore |
| `gcp-cdl.14` | Cloud Storage and its storage classes: Standard, Nearline, Coldline, Archive and Autoclass |
| `gcp-cdl.15` | BigQuery: the serverless data warehouse |
| `gcp-cdl.16` | Moving databases to the cloud: migrate, then modernise |
| `gcp-cdl.17` | Looker: business intelligence for everyone, on BigQuery (also Data Studio, formerly Looker Studio) |
| `gcp-cdl.18` | Streaming analytics and data pipelines: Pub/Sub, Dataflow and Managed Service for Apache Spark |
| `gcp-cdl.19` | What machine learning is for: replacing rules, finding insight and scaling decisions |
| `gcp-cdl.20` | Agentic AI at work: how agents are changing industries and jobs |
| `gcp-cdl.21` | Choosing a Google Cloud AI solution: speed, effort, differentiation and skills |
| `gcp-cdl.22` | BigQuery ML: machine learning with SQL |
| `gcp-cdl.23` | Cloud migration terms: workloads, discovery and the six Rs |
| `gcp-cdl.24` | Compute terms: VMs, containers, microservices, serverless and Kubernetes |
| `gcp-cdl.25` | Compute Engine: virtual machines on Google's infrastructure |
| `gcp-cdl.26` | Modern applications and GKE: containers managed for you |
| `gcp-cdl.27` | Serverless with Cloud Run and Cloud Run functions |
| `gcp-cdl.28` | Hybrid and multicloud with Google Cloud: GKE Enterprise, AlloyDB Omni, BigQuery Omni and Looker |
| `gcp-cdl.29` | APIs as a business: public APIs, monetisation and Apigee |
| `gcp-cdl.30` | Cyber threats and their business impact: from DDoS to attacks on LLMs |
| `gcp-cdl.31` | Cloud security vs on-premises security: shared responsibility and the CIA triad |
| `gcp-cdl.32` | Security words that matter: least privilege, zero trust, security by default, posture and SecOps |
| `gcp-cdl.33` | Google's secure-by-design cloud, and securing every layer of the AI stack |
| `gcp-cdl.34` | Google Threat Intelligence, Security Command Center and Google Security Operations |
| `gcp-cdl.35` | AI in security and security for AI: Gemini in Security Operations, AI Protection and Model Armor |
| `gcp-cdl.36` | Network and data protection: VPC, VPN, Interconnect, Cloud Armor, IAP, Sensitive Data Protection and Confidential Computing |
| `gcp-cdl.37` | How Google Cloud earns trust: audits, transparency, data residency and digital sovereignty |
| `gcp-cdl.38` | From CapEx to OpEx: what the cloud does to total cost of ownership |
| `gcp-cdl.39` | Cloud financial governance: people, process and technology |
| `gcp-cdl.40` | Controlling consumption: quotas, budgets, billing reports, Spot VMs and Dynamic Workload Scheduler |
| `gcp-cdl.41` | Google Cloud Observability: Monitoring, Logging, Trace, Profiler and Error Reporting |
| `gcp-cdl.42` | Reliable and resilient: high availability, redundancy, backups and the four golden signals |
| `gcp-cdl.43` | DevOps and SRE for leaders: SLIs, SLOs, SLAs and error budgets |
| `gcp-cdl.44` | Data quality for AI: completeness, uniqueness, timeliness, validity, accuracy and consistency |
| `gcp-cdl.45` | Responsible and explainable AI: what it means for a business |

## Planned by CB38 (Google Cloud Foundation), written by the CB38 session

Checked against the current docs and the Associate Cloud Engineer guide v4.0 (live 30 June 2026), so CB40 can list
these with its own `exam` tags. These are the hands-on "how" lessons; the matching concept lessons are
`gcp-cdl.*` (overlap rule above).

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
| `gcp-core.33` | Routing logs: the Log Router, sinks, log buckets and Observability Analytics | 6 |
| `gcp-core.34` | Infrastructure as code on Google Cloud: Terraform, Infrastructure Manager and Config Connector | 7 |
| `gcp-core.35` | Help from the platform: Gemini Cloud Assist, Cloud Hub, Personalized Service Health and Active Assist | 6 |
| `gcp-core.36` | Security foundations: shared responsibility, Security Command Center and VPC Service Controls | 7 |

## Planned by CB40 (Associate Cloud Engineer)

Written by CB40 on branch `claude/cb40-gcp-ace` (lands with the course). Administrator depth beyond the `gcp-core.*`
foundation; course-neutral, so any Google Cloud course can list them.

| Key | Title | Minutes |
|---|---|---|
| `gcp-ace.01` | The gcloud CLI in depth: configurations, properties, output formats and filters | 7 |
| `gcp-ace.02` | Cloud Identity administration: users, groups, directory sync and standalone organizations | 7 |
| `gcp-ace.03` | Workforce Identity Federation: sign in to Google Cloud with your own identity provider | 6 |
| `gcp-ace.04` | Service APIs and quotas: enabling services, reading quotas and requesting increases | 6 |
| `gcp-ace.05` | Cloud Asset Inventory and Gemini Cloud Assist: finding and analysing your resources | 6 |
| `gcp-ace.06` | Images for Compute Engine: custom images, image families and machine images | 6 |
| `gcp-ace.07` | VM Manager in practice: OS patch management, OS inventory and OS policies | 6 |
| `gcp-ace.08` | Attaching GPUs and TPUs: VMs, GKE node pools and quotas | 6 |
| `gcp-ace.09` | kubectl for GKE: installing it, getting credentials and viewing cluster inventory | 6 |
| `gcp-ace.10` | GKE node pools in operation: add, change, autoscale, upgrade and remove | 6 |
| `gcp-ace.11` | Pod autoscaling on GKE: HPA, VPA and Autopilot resource requests | 6 |
| `gcp-ace.12` | Notebooks on Google Cloud: Agent Platform Workbench, Colab Enterprise and BigQuery | 6 |
| `gcp-ace.13` | File storage on Google Cloud: Filestore, NetApp Volumes and Managed Lustre | 6 |
| `gcp-ace.14` | Loading data: gcloud storage, BigQuery loads and Storage Transfer Service | 6 |
| `gcp-ace.15` | AlloyDB, Spanner, Firestore and Bigtable: querying, backing up and restoring | 7 |
| `gcp-ace.16` | BigQuery and Dataflow jobs: running queries, checking job status and estimating cost | 6 |
| `gcp-ace.17` | Managed Service for Apache Kafka and Memorystore: deploying managed streaming and caching | 6 |
| `gcp-ace.18` | Database Center and multi-region redundancy across data services | 6 |
| `gcp-ace.19` | Network operations: expanding subnets, reserving IP addresses and adding custom routes | 6 |
| `gcp-ace.20` | Cloud Foundation Fabric and FAST: a landing zone from ready-made Terraform | 6 |
| `gcp-ace.21` | Diagnosing applications: Cloud Profiler, Query Insights and index advisor | 6 |
| `gcp-ace.22` | IAM in practice: reading policies with gcloud and troubleshooting access | 6 |
| `gcp-ace.23` | Google-managed service accounts and service agents, and managing who can use a service account | 6 |

## Planned by CB41 (Professional Cloud Architect)

Written by CB41 on branch `claude/cb41-gcp-pca` (lands with the course). Architect-level design lessons beyond the
`gcp-core.*` and `gcp-ace.*` foundation: requirements, availability and DR, design choices, migration, AI architecture,
security and compliance design, processes and operations. Course-neutral, so any Google Cloud course can list them.

| Key | Title | Minutes |
|---|---|---|
| `gcp-pca.01` | The Google Cloud Well-Architected Framework: six pillars and how architects use them | 7 |
| `gcp-pca.02` | From business needs to requirements: functional, non-functional, KPIs and ROI | 6 |
| `gcp-pca.03` | Design trade-offs, workload disposition and future-proofing | 6 |
| `gcp-pca.04` | High availability and failover design: zonal, regional and multi-region architectures | 7 |
| `gcp-pca.05` | Backup and disaster recovery: RTO, RPO, DR patterns and testing the plan | 7 |
| `gcp-pca.06` | Scalability and performance: autoscaling, caching, content delivery and latency | 6 |
| `gcp-pca.07` | Choosing compute resources: custom machine types, Spot VMs, sole-tenant nodes and reservations | 7 |
| `gcp-pca.08` | GKE architecture for production: multi-cluster, fleets and container networking | 7 |
| `gcp-pca.09` | Choosing data processing solutions: BigQuery, Dataflow, Pub/Sub, Spark and Data Fusion | 7 |
| `gcp-pca.10` | Moving data: Storage Transfer Service, Transfer Appliance, Database Migration Service and Datastream | 6 |
| `gcp-pca.11` | Hybrid and multicloud connectivity: Cloud Interconnect, HA VPN, Cross-Cloud Interconnect and Network Connectivity Center | 7 |
| `gcp-pca.12` | Designing global front ends: Application Load Balancer, Cloud CDN, Cloud Armor and Service Extensions | 6 |
| `gcp-pca.13` | Network security at scale: hierarchical firewall policies, intrusion prevention and Secure Web Proxy | 6 |
| `gcp-pca.14` | Migration Center: discovery, assessment, TCO and planning migration waves | 6 |
| `gcp-pca.15` | Migrating workloads: Migrate to Virtual Machines, Migrate to Containers, VMware Engine and Bare Metal Solution | 7 |
| `gcp-pca.16` | Licensing and the financial impact of a migration: BYOL, licence-included images and TCO | 6 |
| `gcp-pca.17` | AI in business workflows: Gemini Enterprise agents, Gemini Notebook and models from Model Garden | 6 |
| `gcp-pca.18` | End-to-end ML on Agent Platform: pipelines, data integration and MLOps | 7 |
| `gcp-pca.19` | Training and serving at scale: GPUs, TPUs, consumption models and where to run them | 6 |
| `gcp-pca.20` | Separation of duties and a secure resource hierarchy | 6 |
| `gcp-pca.21` | Encryption choices: default encryption, CMEK, Autokey, Cloud HSM, Cloud EKM and Confidential Computing | 7 |
| `gcp-pca.22` | Secure remote access: Identity-Aware Proxy, Chrome Enterprise Premium and context-aware access | 6 |
| `gcp-pca.23` | VPC Service Controls in depth: perimeters, access levels, bridges and dry-run mode | 6 |
| `gcp-pca.24` | Designing for compliance: health records, children's privacy, payment cards and SOC 2 | 7 |
| `gcp-pca.25` | Data residency and sovereignty: Assured Workloads, resource locations and sovereign cloud options | 6 |
| `gcp-pca.26` | Audit logging for compliance: Cloud Audit Logs, Access Transparency, retention and evidence | 6 |
| `gcp-pca.27` | Testing and validating software and infrastructure: load, integration and policy tests | 6 |
| `gcp-pca.28` | Troubleshooting and root cause analysis: a method, the tools and blameless postmortems | 6 |
| `gcp-pca.29` | Service catalogs and governed self-service: Service Catalog, Application Design Center and Infrastructure Manager | 6 |
| `gcp-pca.30` | Stakeholders, change management and team readiness | 7 |
| `gcp-pca.31` | API management with Apigee: proxies, products, security and analytics | 6 |
| `gcp-pca.32` | Developer tools: Cloud Shell Editor, Cloud Code and local emulators | 6 |
| `gcp-pca.33` | Calling Google APIs well: client libraries, credentials, retries and quotas | 6 |
| `gcp-pca.34` | The operational excellence pillar: readiness, incidents, automation and continuous improvement | 6 |
| `gcp-pca.35` | Supporting solutions in production: Customer Care, Service Health and escalation | 6 |
| `gcp-pca.36` | Quality and reliability in production: chaos engineering, load testing and penetration testing | 6 |
