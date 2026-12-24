# Final review: designing, provisioning and securing solutions

The first three exam sections (designing and planning, managing and provisioning, and security and compliance) make up about 60% of the exam. This review packs their decision rules onto one page. Read each rule, ask yourself which requirement would trigger it, and note any rule you can't explain in your own words: that's a gap to revisit before the practice exams.

## Requirements and the Well-Architected pillars

- Six pillars: **operational excellence, security, reliability, cost optimisation, performance optimisation, sustainability**.
- **Business requirements** are outcomes; **technical requirements** are how. Translate each into a measurable target (SLO, RTO, RPO, budget).
- When two answers work, choose the one that best fits the stated priorities and needs less operational work.

## Availability, DR and scale

| Need | Rule |
|---|---|
| Survive a zone failure | Regional resources: regional MIGs, regional GKE, Cloud SQL HA, regional Cloud Run |
| Survive a region failure | Multi-region or a standby in a second region; global load balancer |
| RTO/RPO near zero | Active-active, synchronous or multi-region data (Spanner, multi-region storage) |
| Hours of RTO acceptable | Backup and restore or a cold standby: cheapest |
| Spiky traffic | Autoscaling, serverless, queues to absorb bursts |

## Compute, storage, data and network

- **Compute:** Cloud Run for stateless containers with little ops; GKE for control and many services; Compute Engine for full control or special licences; Cloud Run functions for small event-driven tasks.
- **Storage:** Cloud Storage for objects (classes and Autoclass for cost); Filestore for shared files; Cloud SQL for regional relational; AlloyDB for high-performance PostgreSQL; Spanner for global relational scale; Firestore for documents; Bigtable for huge, low-latency key-value; BigQuery for analytics.
- **Data processing:** Pub/Sub for events; Dataflow for batch and streaming pipelines; Managed Service for Apache Spark (formerly Dataproc) for existing Spark and Hadoop; BigQuery for SQL analytics.
- **Moving data:** Storage Transfer Service online; Transfer Appliance for large offline moves; Database Migration Service for databases; Datastream for change data capture.
- **Network:** HA VPN for quick, encrypted links; Dedicated or Partner Interconnect for high bandwidth; Cross-Cloud Interconnect to other clouds; global Application Load Balancer with Cloud CDN and Cloud Armor in front; hierarchical firewall policies for rules that must apply everywhere; Private Service Connect to reach services privately.

## Migration and licensing

- Discover and assess with **Migration Center**; plan **waves** by dependencies, pilot first.
- Rehost with **Migrate to Virtual Machines** or **VMware Engine** when deadlines are close; replatform with **Migrate to Containers**; **Bare Metal Solution** for Oracle with special needs.
- Per-core licences without mobility rights: **sole-tenant nodes** with BYOL. No licences: licence-included images.

## AI and ML

- Staff productivity: **Gemini Enterprise** (agents and connectors) and **Gemini Notebook** (the guide's NotebookLM).
- Your app: models from **Model Garden** on **Gemini Enterprise Agent Platform** (the guide's Agent Builder and Vertex AI), grounded with **Agent Search**, with human review for customer-facing content.
- MLOps: **Agent Platform Pipelines**, Feature Store, Model Registry, endpoints, model monitoring.
- Scale: GPUs or TPUs; Spot with checkpoints, reservations or Dynamic Workload Scheduler.
- Prebuilt APIs (Vision, Speech, Translation) for standard tasks.

## Security and compliance

- **Resource hierarchy:** organisation, folders, projects; IAM inherited downward; **organisation policies** for guardrails such as resource locations.
- **IAM:** groups, predefined or custom roles, least privilege; service accounts without keys (Workload Identity Federation, attached service accounts).
- **Keys:** Google-managed by default; **CMEK** in Cloud KMS when you must control keys; Cloud HSM or Cloud EKM for stricter needs.
- **Perimeters:** VPC Service Controls around sensitive data to stop exfiltration.
- **Secrets** in Secret Manager, never in code.
- **Residency:** location policies and Assured Workloads.
- **Evidence:** Cloud Audit Logs, locked log buckets, Security Command Center.
- **Securing AI:** Model Armor, Sensitive Data Protection, least-privilege model endpoints.

## The most common traps

1. An **unmanaged** answer when a managed service meets the need.
2. A **single-zone** design for a high-availability requirement.
3. **Keys or passwords in code** or service account key files when keyless options exist.
4. Migrating a system the case study says must **stay**.
5. Choosing the most powerful product when a simpler one meets every requirement.

## Exam tips

- Underline numbers in questions: 99.9% versus 99.99%, minutes versus hours of RTO.
- "Least operational overhead" almost always means managed or serverless.
- Security answers are layered: identity, network, data and evidence.

## Key terms

- **RTO:** how long recovery may take. **RPO:** how much data you may lose.
- **Guardrail:** a policy that prevents a class of mistakes everywhere.
- **Exfiltration:** data being copied out without permission.
