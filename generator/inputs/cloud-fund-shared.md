# Shared vendor-neutral cloud lessons (`cloud-fund.*`, wave 9: CB44 Cloud Computing Fundamentals)

Wave 9 (24 Dec 2026). CB44 builds a vendor-neutral beginner course that reuses the intro lessons already in the
AWS, Azure and Google Cloud registries (`aws-associate-shared.md`, `azure-shared.md`, `gcp-shared.md`) and writes new
lessons only for the gaps: the concepts no single-vendor lesson teaches, and the side-by-side comparisons of AWS,
Azure and Google Cloud.

**Rule:** before writing a lesson that compares clouds or explains a general cloud idea, look here and in `lessons/`
on `main`. If a key fits, list it. If you need one that isn't here, take the next free number, add a row here in the
same pull request and merge it early. Lessons are written course-neutral: no course name, no "in this course", no
exam names or section numbers in the script. Product names are the Dec 2026 ones (Microsoft Entra ID, Microsoft
Foundry, Gemini Enterprise Agent Platform, Cloud Run functions, Google Cloud Observability, Infrastructure Manager).

**Family and owner:** `cloud-fund.*`, written by CB44 (`cloud-computing-fundamentals`), branch
`claude/cb44-cloud-fundamentals`. Other families nearby: `net.*` (CB43 Networking for Cloud and DevOps) goes deeper
on networking; `tf-core.*` (CB45 Terraform) on infrastructure as code.

| Key | Title | Minutes |
|---|---|---|
| `cloud-fund.01` | What cloud computing is: on-demand self-service and the five essential characteristics | 6 |
| `cloud-fund.02` | How a cloud provider works: data centres, virtualisation and APIs | 6 |
| `cloud-fund.03` | Serverless and managed services: beyond IaaS, PaaS and SaaS | 6 |
| `cloud-fund.04` | The shared responsibility model on AWS, Azure and Google Cloud | 6 |
| `cloud-fund.05` | Regions, availability zones and edge locations on AWS, Azure and Google Cloud | 7 |
| `cloud-fund.06` | Disaster recovery basics: RTO, RPO, backups and multi-region designs | 6 |
| `cloud-fund.07` | Free tiers and safe practice: AWS, Azure and Google Cloud accounts, budgets and clean-up | 7 |
| `cloud-fund.08` | How each cloud organises resources: AWS accounts, Azure subscriptions and resource groups, Google Cloud projects | 7 |
| `cloud-fund.09` | Consoles, command lines, SDKs and APIs: four ways to drive any cloud | 6 |
| `cloud-fund.10` | Virtual machines on three clouds: Amazon EC2, Azure Virtual Machines and Compute Engine | 7 |
| `cloud-fund.11` | Containers and Kubernetes services compared: Amazon ECS and EKS, AKS and Azure Container Apps, GKE and Cloud Run | 7 |
| `cloud-fund.12` | Serverless functions compared: AWS Lambda, Azure Functions and Cloud Run functions | 6 |
| `cloud-fund.13` | Block, file and object storage: what each is for | 6 |
| `cloud-fund.14` | Object storage compared: Amazon S3, Azure Blob Storage and Cloud Storage, with storage classes and lifecycle rules | 7 |
| `cloud-fund.15` | Virtual networks: VPCs and VNets, subnets, CIDR ranges and routes | 7 |
| `cloud-fund.16` | Cloud firewalls: security groups, network security groups and VPC firewall rules | 6 |
| `cloud-fund.17` | Load balancers, DNS and content delivery networks on three clouds | 7 |
| `cloud-fund.18` | Connecting your network to the cloud: VPNs and dedicated links (Direct Connect, ExpressRoute, Cloud Interconnect) | 6 |
| `cloud-fund.19` | Relational and NoSQL databases, and the managed database services of AWS, Azure and Google Cloud | 7 |
| `cloud-fund.20` | Analytics and AI on three clouds: data warehouses, Amazon Bedrock, Microsoft Foundry and Gemini Enterprise Agent Platform | 7 |
| `cloud-fund.21` | Identity and access on three clouds: AWS IAM, Microsoft Entra ID with Azure RBAC, and Google Cloud IAM | 7 |
| `cloud-fund.22` | Compliance, data residency and sovereignty in the cloud | 6 |
| `cloud-fund.23` | Cloud pricing models compared: pay-as-you-go, commitments, spot capacity and data transfer | 7 |
| `cloud-fund.24` | Keeping cloud costs under control: calculators, budgets, tags and labels, and FinOps habits | 6 |
| `cloud-fund.25` | Monitoring and logging on three clouds: Amazon CloudWatch, Azure Monitor and Google Cloud Observability | 6 |
| `cloud-fund.26` | Infrastructure as code on three clouds: AWS CloudFormation, Bicep, Infrastructure Manager and Terraform | 7 |
| `cloud-fund.27` | Well-architected frameworks: the pillars AWS, Azure and Google Cloud agree on | 6 |
| `cloud-fund.28` | AWS, Azure or Google Cloud? Strengths, overlaps and how to choose | 7 |
| `cloud-fund.29` | Cloud careers and certifications: roles, the three providers' paths and your next steps | 6 |

Reused as written by CB44 (from other registries): `gcp-cdl.01`, `.02`, `.05`, `.06`, `.08`, `.09`, `.23`, `.24`,
`.38`, `.42`; `aws-core.05`; `core-security.01`, `.02`, `.03`, `.05`, `.08`; `core-containers.01`; `core-obs.01`.
