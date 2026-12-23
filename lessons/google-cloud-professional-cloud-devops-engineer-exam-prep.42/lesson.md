# Final review: foundations, CI/CD and SRE

Exam questions rarely ask "what is Cloud Deploy?". They describe a team, a constraint and a goal, and ask what you should do. The fastest way to answer is to recognise the **cue** in the scenario and match it to the service or practice it points to. This review covers foundations, CI/CD and site reliability, about two thirds of the exam by weight. Use it to test yourself: cover the right column and say the answer.

## Foundations and governance

| Scenario cue | Answer |
|---|---|
| Many teams and environments; rules must apply everywhere | Folders by environment or team, one project per app per environment, **organization policies** set high in the hierarchy so they inherit |
| Data must stay in one geography | The **resource locations** constraint (`gcp.resourceLocations`), regional resources, Assured Workloads for regulated data |
| Least privilege for a team | **Predefined roles** (custom if needed) granted to **groups** at the lowest useful level; no basic roles |
| An engineer must act as a deploy identity | **Impersonation** of a service account, with short-lived tokens |
| GitHub Actions or another cloud needs access | **Workload Identity Federation**: a pool, a provider and attribute conditions; no keys |
| One network shared by many projects | **Shared VPC** (host and service projects) |
| Two VPCs talk privately | **VPC Network Peering** (not transitive, no overlapping ranges) |
| Many VPCs and hybrid links with transitive routing | **Network Connectivity Center** |
| Private access to Google APIs or a published service | **Private Service Connect** |
| One view of metrics and logs from many projects | A **metrics scope**, and an **aggregated sink** to a central log bucket |

## Infrastructure, environments and developer tools

| Scenario cue | Answer |
|---|---|
| Google-managed Terraform runs with previews | **Infrastructure Manager** |
| Cloud resources as Kubernetes objects, reconciled continuously | **Config Connector** |
| Design application templates from components | **Application Design Center** |
| Build a foundation the recommended way | Google's **Terraform blueprints** and modules, with pinned versions |
| Same configuration on many GKE clusters | A **fleet** with **Config Sync**; **Policy Controller** to block bad manifests |
| Upgrades without hurting users | Release channels, maintenance windows and exclusions, surge or blue-green node upgrades, PodDisruptionBudgets |
| Run code that an agent generated | **GKE Agent Sandbox** |
| Secure, identical dev environments inside the VPC | **Cloud Workstations** with a custom image |
| An agent needs tools and data | An **MCP server**, with a least-privilege identity and approval for changes |

## CI/CD pipelines

| Scenario cue | Answer |
|---|---|
| Build and test on every push | A **Cloud Build trigger** running as a dedicated service account |
| Builds must reach private resources with no public IPs | Cloud Build **private pools** |
| Cache Docker Hub or PyPI | An Artifact Registry **remote** repository; **virtual** for one endpoint over many |
| Old images pile up | **Cleanup policies**; deploy by **digest** |
| Promote staging to production with sign-off | **Cloud Deploy** targets with `requireApproval` and the approver role |
| Different config per environment, same image | **Skaffold profiles** and **Kustomize overlays** |
| Pull-based GitOps | **Argo CD**, **Flux** or Config Sync |
| Try a release on a small share of users | **Canary** with traffic splitting, decided by success metrics |
| Instant switch and instant rollback | **Blue/green** |

## Secrets and the supply chain

| Scenario cue | Answer |
|---|---|
| A password the app needs at runtime | **Secret Manager**, injected at runtime by the service identity; pin a version or use latest |
| A secret only the build needs | Cloud Build `availableSecrets` and `secretEnv`; never bake it into the image |
| Versioned configuration values | **Parameter Manager** |
| TLS certificates for load balancers | **Certificate Manager** |
| Customer-controlled encryption keys | **Cloud KMS** keys as CMEK, with rotation |
| Find vulnerable packages in images | **Artifact Analysis** scanning |
| Only trusted, attested images may deploy | **Binary Authorization** |
| Prove where and how an artifact was built | **SLSA** build provenance |
| Nobody writes to production by hand | Separate projects and IAM per environment; only the pipeline deploys |

## Site reliability engineering

| Scenario cue | Answer |
|---|---|
| Measure what users feel | An **SLI** as good events divided by valid events |
| A target over time | An **SLO** over a rolling window; an **SLA** is a looser contract |
| 99.9% over 30 days | About 43 minutes of error budget |
| The error budget is spent | Follow the **error budget policy**: pause risky releases, work on reliability |
| Alert on the SLO without noise | **Burn-rate alerts**: fast burn and slow burn |
| Known peak or GPUs needed | Quotas, **reservations**, **Dynamic Workload Scheduler** |
| Scale with demand | MIG autoscaling, Cloud Run concurrency and min instances, HPA, VPA and the cluster autoscaler |
| A release caused an incident | **Mitigate first**: roll back, drain traffic or add capacity; then a blameless postmortem |

## The distractors you will see most

- **Basic roles** (Owner, Editor, Viewer) in an answer about least privilege.
- **Downloaded service account keys** where impersonation or federation works.
- **Secrets** in source code, images, build logs or environment files.
- **Alerting on every error** instead of on symptoms and SLO burn rate.
- **A custom script** where a managed service does the job.
- **Fixing the root cause first** while users are still affected.

If an option contains one of these, it is almost always wrong.

## Make your own one-page cheat sheet

1. Take each table above and cover the right column.
2. Write the answers from memory, then check them.
3. Keep only the rows you got wrong or hesitated on.
4. Add them to your gap list from your mock tests, and review that page each day until the exam.

## Exam tips

- Read the last sentence of the question first: it holds the requirement, such as "least operational overhead" or "most secure".
- When two answers both work, prefer the managed, Google-recommended one.
- Security answers prefer short-lived credentials, groups and the lowest useful level of the hierarchy.
- Incident answers start with mitigation, never with a long investigation.

## Key terms

- **Cue**: the phrase in a scenario that points to one service or practice.
- **Distractor**: a plausible wrong option.
- **Gap list**: the topics you got wrong or guessed, kept for review.
- **Error budget policy**: what the team agrees to do when the budget is spent.
