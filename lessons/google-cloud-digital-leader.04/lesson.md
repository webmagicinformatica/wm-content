# Final review: infrastructure, security and operations (sections 4 to 6)

The last three sections of the Cloud Digital Leader exam cover modernising infrastructure and applications, trust and
security, and scaling with Google Cloud operations. Together they make up a little under half of the exam. As before,
most questions are short business scenarios. This review gathers the most tested ideas, the distractors beside them,
and a plan for your final week.

## Modernising infrastructure and applications

- **The six Rs**: retire, retain, rehost (lift and shift), replatform (move and improve), refactor (change the code) and
  reimagine (rebuild or replace). Discovery and assessment, helped by Migration Center, come first.
- **Compute terms**: VMs have their own operating system; containers share the host kernel; microservices split an app
  into independent services; Kubernetes runs containers at scale; serverless means no servers to manage; Spot VMs are
  cheap but interruptible; autoscaling changes capacity and load balancing spreads traffic.

| Need | Product |
|---|---|
| Full control, lift and shift, specific operating system or licence | Compute Engine |
| Many containers at scale with Kubernetes | GKE (Autopilot to let Google manage nodes) |
| Least operations, scale to zero, pay for use | Cloud Run |
| Small code triggered by events | Cloud Run functions |
| Kubernetes across on-premises and other clouds as one fleet | GKE Enterprise |
| Query data in other clouds without moving it | BigQuery Omni |
| The AlloyDB engine anywhere | AlloyDB Omni |
| Secure, manage and monetise APIs | Apigee |

## Trust and security

- **Threats**: DDoS, ransomware, malware, cryptomining, phishing, misconfiguration, weak third parties, physical damage
  and LLM attacks such as prompt injection.
- **Shared responsibility**: the customer always owns its data, access and configuration. **CIA**: confidentiality,
  integrity, availability; plus control and compliance.
- **Terms**: least privilege, zero trust, security by default, posture, cyber resilience. **Authentication** (who you
  are), **authorization** (what you may do), **auditing** (what you did). Encryption **at rest, in transit and in use**.

| Need | Product |
|---|---|
| Insight into attackers, from Google, Mandiant and VirusTotal | Google Threat Intelligence |
| Find and prioritise misconfigurations and vulnerabilities in Google Cloud | Security Command Center |
| Ingest telemetry, detect and respond (SIEM and SOAR) | Google Security Operations |
| Screen prompts and responses | Model Armor |
| Discover and protect AI assets | AI Protection |
| Protect public web apps from DDoS and web attacks | Cloud Armor |
| Zero-trust access to apps without a VPN | Identity-Aware Proxy |
| Protect data while it is processed | Confidential Computing |
| Audit reports and certificates | Compliance Reports Manager |

Trust also comes from **Access Transparency**, **Access Approval**, **data residency** and **digital sovereignty**
options such as Assured Workloads.

## Scaling with Google Cloud operations

- **CapEx to OpEx**: the cloud turns up-front purchases into pay-for-use, and **TCO** counts hidden costs.
- **FinOps**: people, process and technology. Labels allocate costs; showback reports them; chargeback bills them.
- **Resource hierarchy**: organisation, folders, projects, resources; policies are inherited downward.
- **Consumption controls**: quotas limit use; budgets alert; billing reports show and forecast; Spot VMs and committed
  use discounts lower prices; Dynamic Workload Scheduler gets GPUs and TPUs.
- **Observability**: Cloud Monitoring, Cloud Logging, Cloud Trace, Cloud Profiler and Error Reporting.
- **Reliability**: redundancy, replication, tested backups, RTO and RPO, and the four golden signals (latency, traffic,
  errors, saturation).
- **SRE**: SLI measures, SLO is the internal target, SLA is the external contract, and the error budget is 100% minus
  the SLO.

## Common traps

| Trap | Truth |
|---|---|
| A budget stops spending at 100% | Budgets alert; they don't cap spend on their own |
| The SLA is stricter than the SLO | The SLA is looser, so the SLO warns first |
| Cloud Armor is a VPC firewall | Cloud Armor protects web apps at the edge; firewall rules control VPC traffic |
| Rehost means changing the code | Rehost moves as it is; refactor changes the code |

## Your final week

1. Take **two full practice exams**, timed, a few days apart.
2. **Review every wrong answer**, and every lucky guess: write why the right answer is right and why yours was wrong.
3. Keep a **gap list** of topics you missed, and **revisit the weakest sections** first.
4. The day before, review your gap list and these tables, then rest.

## Try it

1. Cover the product column of each table and name the product from the need.
2. For each trap, write a one-line scenario that would tempt you.
3. Book your two practice exam slots for the coming week.

## Exam tips

- **Budgets alert**, quotas limit.
- **SLA looser than SLO**; error budget = 100% minus SLO.
- **Cloud Armor** at the edge, **firewall rules** in the VPC, **IAP** instead of a VPN.
- **Rehost** moves as it is; **refactor** changes code.

## Key terms

- **Six Rs**: retire, retain, rehost, replatform, refactor, reimagine.
- **Defence in depth**: many layers of protection.
- **FinOps**: shared, data-driven management of cloud spend.
- **Error budget**: the unreliability an SLO allows.
