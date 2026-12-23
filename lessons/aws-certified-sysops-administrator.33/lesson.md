# Service-matching drill: the SOA-C03 'which service' questions

Many exam questions describe a situation in three or four sentences and ask which service or feature solves it. The scenario usually contains one or two **deciding words**: "memory", "without SSH", "every account", "rotation", "static IP". Once you see them, the answer is often clear before you read the options. This drill groups the most common patterns by domain, so you can practise spotting them.

## How to use the drill

1. Read the scenario on the left and say the answer aloud before you look.
2. Notice the deciding words: they are in **bold**.
3. For every miss, write the pattern on a card and review it again in two days.

## Monitoring and remediation

| Scenario | Answer |
|---|---|
| Alarm on **memory** or **disk space** use on EC2 | CloudWatch agent (custom metrics in the CWAgent namespace) |
| Too many alarms fire together during one incident; **reduce noise** | Composite alarm with actions suppression |
| Turn **ERROR lines in logs** into an alarm | CloudWatch Logs metric filter, then an alarm |
| **Stream** logs to another service in near real time | Subscription filter (Lambda, Data Firehose, Kinesis) |
| React to an **EC2 state change** or **API call** | Amazon EventBridge rule |
| Run a command on **many instances** at once | Systems Manager Run Command |
| A multi-step fix with an **approval** step | Systems Manager Automation runbook |
| Shell access **without SSH keys or open ports** | Systems Manager Session Manager |
| Keep instances **patched** on a schedule | Patch Manager with a maintenance window |
| Fix a **non-compliant** resource automatically | AWS Config rule with automatic remediation |

## Performance and reliability

| Scenario | Answer |
|---|---|
| **Right-size** instances based on usage | AWS Compute Optimizer |
| gp2 volume runs out of **burst credits** | Change to gp3 with Elastic Volumes |
| Large uploads over **long distances** | S3 Transfer Acceleration (with multipart upload) |
| Many **short database connections** from Lambda | RDS Proxy |
| Shared file system for **Windows** | Amazon FSx for Windows File Server |
| **Read-heavy** database | Read replicas (Aurora replicas) |
| Survive the loss of one **Availability Zone** for a database | RDS Multi-AZ |
| **Back up** many services with one policy, by tag | AWS Backup |
| Restore a database to **a second before** a bad change | Point-in-time restore (creates a new instance) |
| Bring back an S3 object after a **delete** | Versioning: remove the delete marker |

## Deployment and provisioning

| Scenario | Answer |
|---|---|
| Deploy one template to **every account** in an OU, including new ones | CloudFormation StackSets with service-managed permissions |
| **Share subnets** or a Transit Gateway with other accounts | AWS Resource Access Manager (AWS RAM) |
| Build and test **golden AMIs** on a schedule | EC2 Image Builder |
| **Preview** what a stack update will replace | CloudFormation change set |
| Find **manual changes** to stack resources | CloudFormation drift detection |

## Security and compliance

| Scenario | Answer |
|---|---|
| **Rotate** database credentials automatically | AWS Secrets Manager |
| Find **sensitive data** such as PII in S3 | Amazon Macie |
| Find **software vulnerabilities** in EC2, ECR or Lambda | Amazon Inspector |
| Detect **threats** such as crypto mining or credential misuse | Amazon GuardDuty |
| **One view** of findings from many security services | AWS Security Hub |
| Find resources **shared outside** the account or organization | IAM Access Analyzer |
| **Block Regions** for every account | SCP on `aws:RequestedRegion`, or the Control Tower Region deny control |
| TLS certificate for **CloudFront** | ACM certificate in us-east-1 |

## Networking and content delivery

| Scenario | Answer |
|---|---|
| Private access to **S3 or DynamoDB** from private subnets | Gateway VPC endpoint |
| Private access to **other AWS services** | Interface VPC endpoint (PrivateLink) |
| Connect **many VPCs** and on-premises networks | AWS Transit Gateway |
| **Static IP addresses** or **UDP** for a global application | AWS Global Accelerator |
| **Cache** content close to users | Amazon CloudFront |
| Point the **zone apex** to a load balancer | Route 53 alias record |
| On-premises servers must resolve **private hosted zone** names | Route 53 Resolver inbound endpoint |
| **Prove** whether a network path can work, and what blocks it | VPC Reachability Analyzer |
| See **accepted and rejected** connections | VPC Flow Logs |
| Users' **internet** experience by city and provider | CloudWatch Internet Monitor |

## Tie-breakers

When two options both work, the question usually adds a constraint:

- **"Least operational overhead"** or **"most operationally efficient"**: choose the managed feature over custom code. AWS Backup over a Lambda script; Config remediation over a cron job; Secrets Manager rotation over your own rotation.
- **"Most cost-effective"**: the cheapest option that still meets the requirement, such as a gateway endpoint over a NAT gateway for S3.
- **"Without downtime"**: features that change resources in place, such as Elastic Volumes, or a blue/green approach.
- **"Across all accounts"**: Organizations-level tools: SCPs, StackSets, delegated administrators, organization trails.

## Worked example

"An operations team must run a shell command on 300 instances tagged `Env=prod`, with no SSH access and the least operational overhead." Deciding words: **many instances**, **no SSH**, **least overhead**. Answer: Systems Manager Run Command targeting the tag. Session Manager is also SSH-free, but it opens one interactive session at a time.

## Try it

1. Cover the right-hand column of one table and answer every row aloud.
2. Mark the ones you missed and explain to yourself why the correct answer fits better than your choice.
3. Nothing to clean up.

## Exam tips

- Find the deciding words before you read the options.
- Memory and disk on EC2 always need the CloudWatch agent.
- "Rotation" means Secrets Manager; "static IP" or "UDP" means Global Accelerator.
- "Every account" means an Organizations-level feature such as StackSets or SCPs.
- "Least operational overhead" favours managed integrations over custom code.

## Key terms

- **Deciding words**: the parts of a scenario that rule options in or out.
- **Tie-breaker**: a constraint such as cost or overhead that separates two working answers.
- **Managed integration**: a built-in feature that replaces custom code.
