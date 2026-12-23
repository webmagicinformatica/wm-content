# Disaster recovery at scale: AWS Elastic Disaster Recovery, Application Recovery Controller and AWS Resilience Hub

A payments company has a disaster recovery plan. It is a document written two years ago, describing a second Region that nobody has failed over to since. The business says the recovery time objective (RTO) is fifteen minutes and the recovery point objective (RPO) is one minute. Nobody can say whether the design meets those numbers, or what the failover steps are today. Disaster recovery at scale means choosing a strategy that matches the targets, proving it with assessments and drills, and making failover a controlled, rehearsed operation.

## Matching the strategy to RTO, RPO and cost

| Strategy | What runs in the recovery Region | Typical RTO / RPO | Cost |
|---|---|---|---|
| **Backup and restore** | Only backups | Hours | Lowest |
| **Pilot light** | Data replicated; core services ready but switched off or minimal | Tens of minutes | Low |
| **Warm standby** | A scaled-down but working copy | Minutes | Medium |
| **Multi-site active/active** | Full production in both Regions | Near zero | Highest |

Pick the cheapest strategy that meets the targets, per application. Not every system needs active/active. Replication is what drives RPO: continuous replication such as **Amazon Aurora Global Database**, **Amazon DynamoDB global tables** or block-level server replication gives a much lower RPO than periodic backups.

For servers you can't redesign, **AWS Elastic Disaster Recovery** replicates them continuously at the block level into a low-cost staging area in the recovery Region and launches recovery instances when needed. It also supports **drills** that launch instances without interrupting replication, and **failback** to the original site.

## Assessing with AWS Resilience Hub

**AWS Resilience Hub** checks whether an application can meet its targets:

1. **Define the application** from its resources, for example CloudFormation stacks, Terraform state files, resource groups or an Amazon EKS cluster.
2. **Attach a resiliency policy** with RTO and RPO targets for different kinds of disruption: application, infrastructure, Availability Zone and Region.
3. **Run an assessment.** Resilience Hub estimates the achievable RTO and RPO and shows whether the policy is met.
4. **Act on recommendations**: resiliency changes (such as adding a replica), and operational ones such as CloudWatch alarms, standard operating procedures (SOPs) as Systems Manager documents, and AWS Fault Injection Service experiments.
5. **Track drift**: re-assess after changes, for example from a pipeline, so the application doesn't quietly fall out of policy.

## Controlling failover with Amazon Application Recovery Controller

**Amazon Application Recovery Controller (ARC)** gives you tools for moving traffic and recovery steps reliably:

- **Region switch plans** orchestrate a full Regional recovery. A plan has workflows made of steps, and each step runs **execution blocks** in sequence or in parallel: scaling up EC2 Auto Scaling groups or Amazon EKS pods, failing over an Aurora Global Database, changing ARC routing controls, running a Lambda function, waiting for **manual approval**, and more. Region switch supports active/passive (failover and failback) and active/active (shift away and return), and runs from a **data plane in each Region**, so you don't depend on the impaired Region to recover. Plans can run manually or be triggered by CloudWatch alarms.
- **Routing controls** are simple on/off switches that flip Route 53 health checks, for manual, reliable traffic failover.
- **Zonal shift** moves traffic away from one impaired **Availability Zone** for supported resources, such as load balancers, for a limited time. **Zonal autoshift** lets AWS do this for you when it detects an AZ impairment, and runs regular practice runs.
- **Readiness checks** are no longer open to new customers; AWS points to Region switch for similar capabilities.

Underneath, **Amazon Route 53** health checks and **failover records** move DNS traffic, and **AWS Global Accelerator** moves traffic between Regional endpoints quickly without waiting for DNS caches to expire.

## Multi-cluster containers

For containerized applications, run **Amazon EKS** or **Amazon ECS** clusters in both Regions:

- **Amazon ECR** cross-Region replication copies images, so the recovery Region doesn't pull from the impaired one.
- **GitOps** tools or pipelines deploy the same version to both clusters, so they don't drift apart.
- State lives in replicated data stores, not in the clusters.

## Drills

A plan you have never run is a guess. Schedule drills:

- Elastic Disaster Recovery drills launch recovery instances without stopping replication.
- Run Region switch plans in practice mode against non-production or during planned windows.
- Keep the DR runbook as **AWS Systems Manager Automation** documents, start them on a schedule with **Amazon EventBridge Scheduler**, and record the actual time to recover against the RTO.

## Worked example

The payments company (RTO 15 minutes, RPO 1 minute):

1. Strategy: **warm standby** in a second Region.
2. Data: Aurora Global Database for the ledger; DynamoDB global tables for sessions.
3. Compute: EKS clusters in both Regions, ECR replication, GitOps deploying both. Two legacy servers use Elastic Disaster Recovery.
4. Resilience Hub assesses the app against a policy of 15 minutes and 1 minute, and recommends alarms and an SOP.
5. A Region switch plan scales the standby cluster, fails over Aurora, waits for approval and flips routing controls.
6. A quarterly drill runs the plan; the measured recovery time is recorded.

## Try it

This is a read-only exploration.

1. Open the **AWS Resilience Hub** console, choose **Policies > Create resiliency policy**, and look at the suggested policy tiers and the RTO and RPO fields for each disruption type. Cancel.
2. Open the **Amazon Application Recovery Controller** console and look at the **Region switch** and **Zonal shift** pages: what a plan contains and which resources support zonal shift.
3. Nothing is created; nothing to clean up.

## Exam tips

- Match the strategy to RTO and RPO: cheapest that meets the targets.
- "Measure whether an application meets its RTO and RPO, with recommendations" points to **AWS Resilience Hub**.
- "Orchestrate a multi-step Regional failover without depending on the failed Region" points to **ARC Region switch**.
- AZ impairment points to **zonal shift or zonal autoshift**; servers you can't redesign point to **Elastic Disaster Recovery**.

## Key terms

- **RTO / RPO:** the maximum acceptable downtime, and the maximum acceptable data loss measured in time.
- **Resiliency policy:** Resilience Hub's RTO and RPO targets per disruption type.
- **Region switch plan:** an ARC plan of steps and execution blocks for Regional recovery.
- **Zonal autoshift:** AWS-initiated traffic shift away from an impaired Availability Zone.
