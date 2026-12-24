# Case study: EHR Healthcare

EHR Healthcare sells electronic health record software as a service to medical offices, hospitals and insurance providers. Its business is growing very fast, and it has chosen Google Cloud to replace its colocation facilities, one of which has a lease about to expire. This case study tests migration, hybrid connectivity, high availability, containers, observability, identity and compliance. Read the official PDF first, then use this lesson to turn it into designs.

## The situation in brief

- **Growth:** the business is growing exponentially; it needs to scale, adapt its disaster recovery plan and release software faster with continuous deployment.
- **Today:** apps hosted in several colocation facilities; customer-facing web apps recently containerised on a group of Kubernetes clusters.
- **Data:** MySQL, Microsoft SQL Server, Redis and MongoDB.
- **Must stay:** legacy file- and API-based integrations with insurance providers, on-premises, to be replaced over several years, with no plan to move them now.
- **Identity:** Microsoft Active Directory.
- **Monitoring:** various open-source tools; alerts by email that are often ignored.
- **Executive statement:** outages caused by misconfigured systems, too little capacity for traffic spikes and inconsistent monitoring; they want one scalable, resilient platform across environments.

## Requirements to designs

| Requirement | Design |
|---|---|
| Minimum 99.9% availability for customer-facing systems | **Regional GKE** clusters (nodes in several zones) behind a **global external Application Load Balancer** |
| Consistent management of container apps across environments | **GKE** with **fleets**, including clusters outside Google Cloud where needed; config and policy managed centrally |
| Secure, high-performance connection to on-premises | **Dedicated Interconnect** (or Partner Interconnect) with redundant connections; HA VPN as backup |
| Keep legacy insurance interfaces working | Hybrid connectivity plus an **API facade** (for example, Apigee) in front of the legacy APIs; files via Cloud Storage |
| Consistent logging, retention, monitoring and alerting | **Cloud Logging** with log buckets and retention, **Cloud Monitoring** dashboards and alerting policies sent to on-call channels, not just email |
| Dynamically scale and provision environments | GKE autoscaling, **infrastructure as code** (Terraform) and CI/CD |
| Reduce latency to all customers | Global load balancer, Cloud CDN for static content, multi-region deployment |
| Insights and predictions on industry trends | **BigQuery** as the analytics platform, ML with **Agent Platform** or BigQuery ML |
| Ingest data from new providers quickly | **Pub/Sub** and **Dataflow** pipelines, Cloud Storage landing zones, APIs |
| Regulatory compliance | **CMEK**, **VPC Service Controls**, **Cloud Audit Logs**, IAM least privilege, data location policies |
| Lower administration cost | Managed databases and managed Kubernetes |

## Data migration

- MySQL and SQL Server: **Cloud SQL** (with high availability), moved with **Database Migration Service**.
- Redis: **Memorystore for Redis**.
- MongoDB: **MongoDB Atlas** on Google Cloud (from the marketplace) for the least change, or **Firestore** if the app is rewritten.

## Identity

Keep Active Directory as the source of truth. Sync users and groups to **Cloud Identity** with **Google Cloud Directory Sync**, and use **single sign-on** with the existing identity provider, so people use one set of credentials.

## Practice questions

**1. EHR needs a connection between its on-premises insurance integrations and Google Cloud. It must be secure and high-performance. What should you recommend?**

- A. A single Cloud VPN tunnel
- B. Redundant Dedicated Interconnect connections
- C. Public IP addresses with firewall rules
- D. VPC Network Peering

**B.** "High-performance" rules out a single VPN tunnel, peering is only between VPC networks, and public IPs fail "secure". Redundancy supports the availability requirement.

**2. Alerts are sent by email and often ignored. What change best meets the requirement for proactive action?**

- A. Send more emails
- B. Cloud Monitoring alerting policies routed to on-call notification channels, with dashboards
- C. Export logs to a bucket weekly
- D. Add a second open-source tool

**B.** It gives central visibility and routes alerts to people who act on them.

**3. Which design meets 99.9% availability for customer-facing containerised apps with the least operational effort?**

- A. A zonal GKE cluster
- B. Self-managed Kubernetes on Compute Engine
- C. A regional GKE cluster behind a global external Application Load Balancer
- D. Single VMs in two zones with DNS failover

**C.** Regional GKE spreads nodes across zones, and it's managed.

## Exam tips

- The legacy insurance systems stay: answers that migrate them now ignore a constraint.
- "Consistent management across environments" points to GKE fleets.
- Compliance answers use layered controls: CMEK, VPC Service Controls and audit logs together.

## Key terms

- **Colocation facility:** a data centre where a company rents space for its own servers.
- **Fleet:** a group of Kubernetes clusters managed together.
- **API facade:** a modern API in front of an older system.
