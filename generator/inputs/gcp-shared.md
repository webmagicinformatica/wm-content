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
