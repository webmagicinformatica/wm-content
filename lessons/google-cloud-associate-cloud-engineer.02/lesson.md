# Final review: setting up the environment and planning a solution

The first two exam sections, setting up a cloud solution environment and planning and implementing a cloud solution, carry about half of the marks. Most of their questions are decisions: which product, which level of the hierarchy, which tool. This checklist gathers the decision rules that come up most often. Tick each line you can explain in one sentence, and revisit the topic for any you can't.

## Setting up the environment

- **Hierarchy**: organization > folders > projects > resources. IAM allow policies and organization policies are **inherited** downwards; IAM access is **additive**, so grant at the lowest level that works.
- **Organization policies** set guardrails, such as allowed regions or no external IPs on VMs, on the organization, a folder or a project.
- **Cloud Identity** manages users and groups. Grant roles to **groups**, not individuals. **Google Cloud Directory Sync** automates syncing from Active Directory.
- **Workforce Identity Federation** lets users of an external identity provider, such as Microsoft Entra ID or Okta, use Google Cloud without creating Google accounts for them.
- **APIs** must be enabled per project: `gcloud services enable run.googleapis.com`.
- **Quotas**: view them and request increases on the **Quotas & System Limits** page.
- **Cloud Asset Inventory** lists and searches every resource and policy; **Gemini Cloud Assist** can analyse resources in plain language.
- **Billing**: a billing account pays for linked projects; **budgets** send alerts but don't stop spending; **billing export to BigQuery** is how you analyse costs in detail.

Example question: *Users sign in with Microsoft Entra ID and must reach the console without new accounts.* Answer: Workforce Identity Federation.

## Compute choices

| Need | Choose |
|---|---|
| Full control of the OS, lift and shift | Compute Engine |
| Many identical VMs that scale with load | A managed instance group (MIG) from an instance template, with autoscaling |
| Fault-tolerant batch at the lowest price | **Spot VMs** (can be stopped at any time) |
| A VM shape between predefined sizes | A **custom machine type** |
| Kubernetes without managing nodes | **GKE Autopilot**; GKE Standard when you need node-level control |
| Stateless containers over HTTP or events, scale to zero | **Cloud Run** |
| A small function triggered by an event | **Cloud Run functions** |
| Deploy and scale an AI agent | **Agent Runtime** on Gemini Enterprise Agent Platform |

**GPUs or TPUs**: GPUs for general accelerated work and the widest framework support; TPUs for large-scale training and serving of models built for them.

Example: *A nightly batch job can restart if interrupted and must be as cheap as possible.* Answer: Spot VMs.

## Storage and data choices

- **Cloud Storage classes** by access pattern: **Standard** (frequent), **Nearline** (about monthly, 30-day minimum), **Coldline** (about quarterly, 90-day minimum), **Archive** (yearly or less, 365-day minimum).
- **File storage**: Filestore (NFS), NetApp Volumes (NFS and SMB), Managed Lustre (parallel throughput for AI and HPC).
- **Databases**:
  - **Cloud SQL**: managed MySQL, PostgreSQL and SQL Server in one region.
  - **AlloyDB**: PostgreSQL-compatible with higher performance and built-in analytics.
  - **Spanner**: relational, strongly consistent, scales horizontally and across regions.
  - **Firestore**: serverless document database for web and mobile apps.
  - **Bigtable**: wide-column NoSQL for very high throughput and low latency, such as time series and IoT.
  - **BigQuery**: serverless analytics warehouse.
- **Messaging and caching**: Pub/Sub for serverless messaging; Managed Service for Apache Kafka for Kafka apps; Memorystore for caching.
- **Loading data**: `gcloud storage cp` for files; `bq load` for tables; Storage Transfer Service for other clouds, file servers and schedules; Transfer Appliance when the network would take weeks.

Example: *Global orders need strong consistency and must survive a regional outage.* Answer: Spanner with a multi-region configuration.

## Networking

- **Custom mode VPC** for production, so you choose every subnet range.
- **Shared VPC**: a host project owns the network, service projects use its subnets, and a central team controls it.
- **VPC Network Peering** connects two VPCs privately; it is **not transitive**.
- **Firewalls**: VPC firewall rules, and **Cloud NGFW** network firewall policies that can target **secure Tags** (controlled by IAM) or service accounts. Rules have direction, action, source or destination, targets, protocols and ports.
- **Hybrid**: **Cloud VPN** (encrypted over the internet, quick to set up) or **Cloud Interconnect** (Dedicated or Partner, private, high bandwidth).
- **Load balancers**: the global external Application Load Balancer for HTTP(S) worldwide; Network Load Balancers for TCP or UDP; internal load balancers for private traffic.
- **Network Service Tiers**: Premium uses Google's network end to end; Standard uses the public internet and costs less.

Example: *Several teams' projects must use one centrally managed network.* Answer: Shared VPC.

## Tooling

- **Terraform** for infrastructure as code; **Infrastructure Manager** runs it as a managed service.
- **Fabric FAST**: a ready-made Terraform landing zone in stages.
- **Config Connector**: manage Google Cloud resources as Kubernetes objects.
- **Helm**: package and install Kubernetes applications.
- **Gemini CLI**: an AI agent in your terminal; **Google Antigravity**: an agent-first development environment; **Gemini Cloud Assist**: AI help in the console for designing, operating and troubleshooting; **Application Design Center**: design application templates visually and deploy them.

## The traps

- Pick the **most managed** option that meets every requirement.
- Grant the **least privilege**: predefined or custom roles to groups, not basic roles to users.
- Pick the **cheapest storage class** that fits the access pattern, remembering minimum storage durations.
- Read for the **constraint word**: "global", "existing Kafka apps", "no code changes", "lowest cost", "SMB".

## Exam tips

- Eliminate options that break a stated constraint before comparing the rest.
- Basic roles (Owner, Editor, Viewer) are almost never the right answer.
- Peering is not transitive; a hub needs Shared VPC or Network Connectivity Center.
- Budgets alert; they don't cap spending.

## Key terms

- **Inheritance**: policies set higher in the hierarchy apply below.
- **Shared VPC**: one host project's network used by service projects.
- **Spot VM**: a low-price VM that can be stopped at any time.
- **Minimum storage duration**: the period you pay for after writing to a colder class.
- **Landing zone**: the foundation that workloads are deployed into.
