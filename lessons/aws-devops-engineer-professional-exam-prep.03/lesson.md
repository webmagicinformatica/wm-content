# Final review: SDLC automation, IaC and resilience (Domains 1 to 3)

This review packs the most tested facts and traps of the first three domains into one pass. Read it the day before the exam: each point is a fact you should recall at once, with the trap that catches people.

## Domain 1: SDLC Automation (22%)

### Pipelines

- **Sources and triggers**: CodePipeline V2 triggers filter on branches, file paths and tags. Source actions include CodeCommit, S3, ECR and Git providers through **CodeConnections**.
- **Execution modes** (V2): **superseded** (newer run replaces a waiting one), **queued** (runs one after another) and **parallel** (runs independently).
- **Stage conditions** (V2) check rules on entry, on success or on failure, for example a CloudWatch alarm or a time window, and can fail or roll back a stage.
- **Cross-account deployment**: the artifact bucket must use a **customer managed KMS key** whose key policy lets the other account decrypt; the other account has a role the pipeline assumes. *Trap: the AWS managed S3 key can't be shared across accounts.*
- **Secrets in builds**: reference **Secrets Manager** or **Parameter Store** in the buildspec `env` section; never put them in plain-text environment variables.

### Testing

- CodeBuild **report groups** collect test and coverage reports (JUnit, Cucumber, Cobertura and more).
- A failing command's **non-zero exit code** fails the build phase. That's how tests and coverage gates block a pipeline.
- **CloudWatch Synthetics canaries** test a deployed endpoint; an alarm on them can roll back a deployment.
- **Amazon Inspector** scans ECR images and can export **SBOMs**; *CodeGuru Security has been discontinued, so code scanning answers point to Inspector code security.*

### Artifacts

- **CodeArtifact**: **upstream repositories** and external connections to public registries; **package origin controls** block dependency-substitution attacks.
- **ECR**: **cross-Region and cross-account replication**, **pull through cache** for public registries, lifecycle policies, **immutable tags**, and enhanced scanning with Inspector.
- **EC2 Image Builder**: pipelines that build, test and distribute AMIs and container images on a schedule or when a base image changes.

### Deployments

- **CodeDeploy configurations**: EC2 in-place `OneAtATime`, `HalfAtATime`, `AllAtOnce`; Lambda and ECS `Canary` and `Linear` options, or `AllAtOnce`.
- **Hooks**: EC2 `BeforeInstall`, `AfterInstall`, `ApplicationStart`, `ValidateService`; Lambda `BeforeAllowTraffic` and `AfterAllowTraffic`.
- **Automatic rollback** on deployment failure or on CloudWatch alarms.
- **ECS**: the **deployment circuit breaker** rolls back failed rolling deployments; **native blue/green, linear and canary** deployments with bake time and lifecycle hooks.
- **Elastic Beanstalk policies**: all at once, rolling, rolling with additional batch, **immutable**, traffic splitting; blue/green with a **CNAME swap**.
- **Auto Scaling instance refresh** replaces instances with a minimum healthy percentage, checkpoints and automatic rollback.

## Domain 2: Configuration Management and IaC (17%)

### CloudFormation

- **cfn-init** applies `AWS::CloudFormation::Init` metadata; **cfn-signal** reports success to a **CreationPolicy** or **WaitCondition**; **cfn-hup** detects metadata changes.
- **UpdatePolicy** on Auto Scaling groups: `AutoScalingRollingUpdate` or `AutoScalingReplacingUpdate`.
- **Custom resources** (Lambda or SNS) run logic during create, update and delete; they must always send a response, or the stack waits until it times out.
- **Macros** and **transforms** (such as `AWS::Serverless`) change the template before deployment.
- **Nested stacks** reuse templates inside one deployment; **exports and imports** share values between independent stacks. *Trap: you can't delete or change an export while another stack imports it.*
- **Hooks** check resources before they are created or changed; **StackSets** deploy to many accounts and Regions; **drift detection** finds manual changes.

### Accounts and configuration

- **Control Tower** landing zone, **Account Factory**, **AFT** for Terraform and Git, **CfCT** for CloudFormation and SCPs, and lifecycle events such as **CreateManagedAccount** in EventBridge.
- **Service Catalog** portfolios and products with **launch constraints**.
- **Systems Manager**: **State Manager** associations for desired state, **Inventory** with Resource Data Sync, **Automation** runbooks, Patch Manager, and **rate controls**.
- **Step Functions** for long, many-step operations with Map states and task-token approvals.
- *Trap: AWS OpsWorks ended in May 2024.*

## Domain 3: Resilient Cloud Solutions (15%)

### High availability

- Find **single points of failure**: one instance, one AZ, one NAT gateway, a single-AZ database.
- **Static stability**: provision enough capacity in each AZ to survive losing one AZ without scaling.
- **Multi-Region data**: **DynamoDB global tables** (active-active), **Aurora Global Database** (one writer, fast cross-Region failover), **S3 Cross-Region Replication**.
- **Route 53** health checks with failover, latency or weighted routing.

### Scaling

- **Target tracking** (keep a metric near a value), **step scaling**, **scheduled** and **predictive** scaling.
- **Lifecycle hooks** pause instances while launching or terminating, for example to drain connections or copy logs.
- **Warm pools** keep pre-initialized instances ready to cut scale-out time.
- DynamoDB on-demand or auto scaling; Aurora replicas with auto scaling; Lambda concurrency.

### Disaster recovery

| Strategy | RTO and RPO | Cost |
|---|---|---|
| Backup and restore | Hours | Lowest |
| Pilot light | Tens of minutes | Low: core data running, compute off |
| Warm standby | Minutes | Medium: scaled-down copy running |
| Multi-site active-active | Near zero | Highest |

- **AWS Backup** with cross-Region and cross-account copies and vault lock.
- **Elastic Disaster Recovery** replicates servers continuously for fast recovery.
- **Application Recovery Controller** controls failover between Regions.
- *Trap: test recovery; a backup you've never restored isn't a plan.*

## Exam tips

- If two deployment answers both work, choose the one with **automatic rollback** on alarms when the question mentions risk.
- If a question needs **zero downtime for data** across Regions, active-active (global tables) beats backup and restore.
- For IaC answers, prefer **built-in features** (StackSets, Hooks, drift detection) over custom scripts.

## Key terms

- **Execution mode**: how CodePipeline V2 handles overlapping runs.
- **Circuit breaker**: ECS feature that stops and rolls back a failing deployment.
- **Static stability**: staying healthy through a failure without needing to scale or change.
- **RPO and RTO**: how much data you can lose, and how long recovery can take.
