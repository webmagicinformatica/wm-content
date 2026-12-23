# Shared AWS lessons for the AWS Associate courses (CB21 SAA-C03, CB22 SOA-C03, CB23 DVA-C03)

Wave 5 (23 Dec 2026) builds three AWS Associate exam courses at the same time. They share one set of AWS fundamentals
lessons instead of three copies (one lesson, one video, many courses: README "One lesson, many courses"). This file
registers the shared keys so no two sessions write the same lesson under different keys.

**Rule:** before writing a new AWS lesson, look here and in `lessons/` on `main`. If a key below fits, list it in your
course (with your own `exam` tags) instead of writing a new one. If you need a shared lesson that isn't here, take the
next free number in the module, add a row here in the same pull request, and merge it to `main` early.

Already written before wave 5 (reuse as written): `aws-iam.01`-`.06`, `aws-ops.01`-`.02`, `aws-security.01`-`.04`,
`aws-net.01`, `aws-ai.01`-`.19`, `core-exam.01`-`.08`, `core-security.*`, `core-obs.*`.

## Planned by CB21 (SAA-C03), written by the CB21 session

Written course-neutral: no course name, no "in this course", no exam domain names in the script.

| Key | Title | Minutes |
|---|---|---|
| `aws-core.01` | AWS global infrastructure: Regions, Availability Zones and edge locations | 6 |
| `aws-core.02` | The AWS Well-Architected Framework: six pillars and the trade-offs between them | 6 |
| `aws-net.02` | Amazon VPC basics: CIDR blocks, subnets, route tables and internet gateways | 7 |
| `aws-net.03` | NAT gateways: outbound internet access for private subnets | 6 |
| `aws-net.04` | VPC endpoints and AWS PrivateLink: reach services without the internet | 6 |
| `aws-net.05` | Connecting VPCs: VPC peering and AWS Transit Gateway | 6 |
| `aws-net.06` | Hybrid connectivity: AWS Site-to-Site VPN, Client VPN and AWS Direct Connect | 7 |
| `aws-net.07` | Elastic Load Balancing: Application, Network and Gateway Load Balancers | 7 |
| `aws-net.08` | Amazon Route 53: records, alias records, routing policies and health checks | 8 |
| `aws-net.09` | Amazon CloudFront: caching, origins and securing content at the edge | 7 |
| `aws-compute.01` | Amazon EC2 instances: families, AMIs, storage and user data | 7 |
| `aws-compute.02` | EC2 purchasing options: On-Demand, Savings Plans, Reserved Instances and Spot | 7 |
| `aws-compute.03` | Amazon EC2 Auto Scaling: launch templates, scaling policies and health checks | 7 |
| `aws-compute.04` | AWS Lambda: functions, triggers, scaling and limits | 7 |
| `aws-compute.05` | Containers on AWS: Amazon ECR, Amazon ECS, Amazon EKS and AWS Fargate | 7 |
| `aws-storage.01` | Amazon S3 fundamentals: buckets, objects and storage classes | 7 |
| `aws-storage.02` | Securing Amazon S3: Block Public Access, bucket policies and encryption | 7 |
| `aws-storage.03` | Amazon S3 versioning, lifecycle rules and replication | 7 |
| `aws-storage.04` | Amazon EBS: volume types, snapshots and performance | 7 |
| `aws-storage.05` | Shared file storage: Amazon EFS and Amazon FSx | 7 |
| `aws-storage.06` | AWS Backup: central backup plans, vaults and cross-Region copies | 6 |
| `aws-db.01` | Amazon RDS: Multi-AZ, read replicas, backups and RDS Proxy | 8 |
| `aws-db.02` | Amazon Aurora: clusters, replicas, Serverless v2 and Global Database | 7 |
| `aws-db.03` | Amazon DynamoDB: keys, capacity modes, indexes and global tables | 8 |
| `aws-db.04` | Amazon ElastiCache: caching with Valkey, Redis OSS and Memcached | 6 |
| `aws-int.01` | Amazon SQS: queues, visibility timeout and dead-letter queues | 7 |
| `aws-int.02` | Amazon SNS and Amazon EventBridge: pub/sub messaging and event routing | 7 |
| `aws-int.03` | AWS Step Functions: orchestrating workflows | 6 |
| `aws-int.04` | Amazon API Gateway: REST, HTTP and WebSocket APIs | 6 |
| `aws-ops.03` | Amazon CloudWatch: metrics, alarms, logs and dashboards | 7 |
| `aws-ops.04` | AWS CloudFormation: infrastructure as code with templates and stacks | 7 |
| `aws-security.05` | AWS Secrets Manager and Parameter Store: keeping credentials out of code | 6 |
| `aws-security.06` | Amazon Cognito: sign-in for web and mobile app users | 6 |
| `aws-cost.01` | AWS cost management tools: Cost Explorer, Budgets, Cost and Usage Report and tags | 6 |

## Planned by CB22 (SOA-C03), written by the CB22 session

Operations-depth lessons that build on the CB21 overviews above. Written course-neutral.

| Key | Title | Minutes |
|---|---|---|
| `aws-ops.05` | Amazon CloudWatch metrics: namespaces, dimensions, resolution, custom metrics and metric math | 7 |
| `aws-ops.06` | The CloudWatch agent: memory, disk and logs from EC2, Amazon ECS and Amazon EKS | 7 |
| `aws-ops.07` | CloudWatch alarms: states, evaluation, missing data, composite alarms and actions | 8 |
| `aws-ops.08` | CloudWatch Logs: log groups, retention, metric filters, subscriptions and Logs Insights | 8 |
| `aws-ops.09` | CloudWatch dashboards, cross-account observability and Amazon SNS notifications | 7 |
| `aws-ops.10` | Monitoring containers, serverless and AI workloads: Prometheus, Grafana, Application Signals and X-Ray | 7 |
| `aws-ops.11` | Amazon EventBridge: event buses, rules, patterns, input transformers and troubleshooting | 8 |
| `aws-ops.12` | AWS Systems Manager: managed nodes, Session Manager, Run Command and Parameter Store | 8 |
| `aws-ops.13` | Systems Manager Automation runbooks: AWS-owned and custom, approvals and rate control | 7 |
| `aws-ops.14` | Patch Manager, State Manager and maintenance windows | 7 |
| `aws-ops.15` | AWS Backup: backup plans, vaults, cross-Region and cross-account copies and Vault Lock | 7 |
| `aws-ops.16` | AWS CloudFormation for operators: change sets, drift, stack policies, rollback and errors | 8 |
| `aws-ops.17` | CloudFormation StackSets and AWS RAM: deploying and sharing across accounts and Regions | 7 |
| `aws-net.10` | Building a VPC: CIDR blocks, subnets, route tables, internet and NAT gateways, IPv6 | 8 |
| `aws-net.11` | Private connectivity: gateway and interface endpoints, AWS PrivateLink and VPC peering | 8 |
| `aws-net.12` | Transit Gateway, Site-to-Site VPN, Client VPN and Direct Connect | 8 |
| `aws-net.13` | Amazon Route 53: hosted zones, records, alias, routing policies, health checks and query logging | 8 |
| `aws-net.14` | Route 53 Resolver: inbound and outbound endpoints, forwarding rules and hybrid DNS | 6 |
| `aws-net.15` | Amazon CloudFront: origins, behaviors, cache policies, invalidations and caching issues | 8 |
| `aws-net.16` | VPC Flow Logs and VPC Reachability Analyzer | 7 |

Free numbers for other sessions (after CB29's keys below): `aws-core.15+`, `aws-net.17+`, `aws-compute.07+`,
`aws-storage.08+`, `aws-db.06+`, `aws-int.05+`, `aws-ops.20+`, `aws-security.12+`, `aws-iam.08+`, `aws-apps.03+`,
`aws-arch.26+`, `aws-cost.05+`, and a new module such as `aws-dev` for developer topics (DVA-C03: SDKs, CodePipeline, X-Ray, SAM).

## Module `aws-dev` (owned by CB23, AWS Certified Developer – Associate)

Developer lessons, written for DVA-C03 and reusable by any AWS course. They go deeper than the matching `aws-int`, `aws-db`
and `aws-security` lessons; courses that need the architect's overview should use those instead.

| Key | Title |
|---|---|
| `aws-dev.01` | The AWS CLI and SDKs: credentials, profiles, Regions and the credential provider chain |
| `aws-dev.02` | Calling AWS APIs well: pagination, waiters, errors, retries with backoff and serialization |
| `aws-dev.03` | Loose coupling on AWS: synchronous vs asynchronous and event-driven patterns |
| `aws-dev.04` | AWS Lambda: handlers, events, context and the execution environment |
| `aws-dev.05` | Configuring Lambda: memory, timeout, environment variables, layers and extensions |
| `aws-dev.06` | Invoking Lambda: synchronous, asynchronous and event source mappings |
| `aws-dev.07` | Lambda errors and retries: destinations, dead-letter queues and partial batch failures |
| `aws-dev.08` | Lambda in a VPC: reaching private resources safely |
| `aws-dev.09` | Lambda concurrency and performance: scaling, reserved and provisioned concurrency, and memory tuning |
| `aws-dev.10` | Amazon API Gateway: REST, HTTP and WebSocket APIs and integration types |
| `aws-dev.11` | API Gateway requests and responses: validation, mapping templates, proxy integration and errors |
| `aws-dev.12` | API Gateway stages, deployments, custom domains, throttling and usage plans |
| `aws-dev.13` | Amazon SQS for developers: standard and FIFO queues, visibility timeout, long polling and DLQs |
| `aws-dev.14` | Amazon SNS for developers: topics, fan-out and message filtering |
| `aws-dev.15` | Amazon EventBridge for developers: event buses, rules, patterns, Pipes and Scheduler |
| `aws-dev.16` | AWS Step Functions for developers: state machines, error handling and Standard vs Express |
| `aws-dev.17` | Streaming data for developers: Amazon Kinesis Data Streams and Amazon Data Firehose |
| `aws-dev.18` | Amazon DynamoDB for developers: tables, keys, items and capacity |
| `aws-dev.19` | DynamoDB queries: Query vs Scan, read consistency and secondary indexes |
| `aws-dev.20` | DynamoDB features for applications: conditions, transactions, TTL, Streams and DAX |
| `aws-dev.21` | Amazon S3 for developers: SDK uploads, multipart, event notifications and lifecycle |
| `aws-dev.22` | Choosing a data store and a caching strategy: DynamoDB, RDS and Aurora, S3 and ElastiCache |
| `aws-dev.23` | Securing APIs: IAM, Amazon Cognito and Lambda authorizers in API Gateway |
| `aws-dev.24` | Presigned URLs and signed URLs: time-limited access with Amazon S3 and Amazon CloudFront |
| `aws-dev.25` | Encryption in application code: KMS APIs, data keys, client-side and server-side encryption |
| `aws-dev.26` | Certificates and keys for developers: ACM, AWS Private CA, TLS and SSH key pairs |
| `aws-dev.27` | Securing AI agents and AI logs: tool permissions, session isolation, human approval and redaction |
| `aws-dev.28` | AI-assisted development with Kiro: specs, steering, hooks, code review and security scanning |
| `aws-dev.29` | AI tools across testing, deployment and troubleshooting on AWS |
| `aws-dev.30` | Packaging Lambda functions: .zip archives, container images, layers and dependencies |
| `aws-dev.31` | Container images for deployment: Dockerfiles, Amazon ECR, tags, scanning and lifecycle policies |
| `aws-dev.32` | Environment configuration: Parameter Store, Secrets Manager, AWS AppConfig and Lambda aliases |
| `aws-dev.33` | AWS SAM: templates, sam build, sam local, sam sync and sam deploy |
| `aws-dev.34` | AWS CDK for developers: constructs, synth, diff, deploy and testing infrastructure |
| `aws-dev.35` | Testing serverless applications: test events, mocks, integration tests and test environments |
| `aws-dev.36` | AWS CloudFormation for developers: templates, parameters, outputs, change sets and rollback |
| `aws-dev.37` | AWS CodeBuild and AWS CodeArtifact: buildspec, phases, artifacts, caching and packages |
| `aws-dev.38` | AWS CodePipeline: sources, stages, actions, approvals and multi-environment releases |
| `aws-dev.39` | AWS CodeDeploy: AppSpec, lifecycle hooks, deployment configurations and rollback |
| `aws-dev.40` | Deploying containers: Amazon ECS task definitions and services, AWS Fargate and Amazon EKS |
| `aws-dev.41` | AWS Elastic Beanstalk and AWS Amplify: managed deployments, environments and branches |
| `aws-dev.42` | Logging for developers: structured logs, CloudWatch Logs and Logs Insights queries |
| `aws-dev.43` | Custom metrics and alarms: CloudWatch metrics, embedded metric format and notifications |
| `aws-dev.44` | Tracing distributed applications: AWS X-Ray, OpenTelemetry and CloudWatch Application Signals |
| `aws-dev.45` | Troubleshooting AWS applications: errors, throttling, timeouts, permissions and failed deployments |
| `aws-dev.46` | Optimizing applications: concurrency, compute sizing, connection pooling and messaging |
| `aws-dev.47` | Caching for performance: Amazon CloudFront, API Gateway caching, ElastiCache and DAX |

## Module `aws-devops` (owned by CB25, AWS Certified DevOps Engineer – Professional DOP-C02)

Professional-depth DevOps lessons (wave 6, 23 Dec 2026), written course-neutral for any AWS course. They build on the
`aws-dev.*` CI/CD lessons (CodeBuild, CodePipeline, CodeDeploy, SAM, CDK) and the `aws-ops.*` operations lessons, which
CB25 reuses as written. Other sessions: list these keys instead of writing the same topic again.

| Key | Title |
|---|---|
| `aws-devops.01` | Pipeline sources and triggers: AWS CodeConnections, GitHub, GitLab, AWS CodeCommit and Amazon S3 |
| `aws-devops.02` | AWS CodePipeline V2 in depth: triggers, variables, execution modes and stage conditions |
| `aws-devops.03` | Multi-account pipelines: cross-account roles, KMS-encrypted artifacts and deployment accounts |
| `aws-devops.04` | Automated tests in AWS pipelines: CodeBuild test reports, code coverage and pull request builds |
| `aws-devops.05` | Testing at scale: load tests, performance benchmarks, CloudWatch Synthetics canaries and exit codes |
| `aws-devops.06` | Security scans in the pipeline: Amazon Inspector, SBOMs, secret scanning and quality gates |
| `aws-devops.07` | Artifact repositories at scale: AWS CodeArtifact, Amazon S3 and Amazon ECR replication and pull through cache |
| `aws-devops.08` | EC2 Image Builder: recipes, components, pipelines and distributing AMIs and container images |
| `aws-devops.09` | Deploying containers safely: Amazon ECS rolling, blue/green, linear and canary deployments, and Amazon EKS |
| `aws-devops.10` | Immutable vs mutable deployments on EC2: instance refresh, Elastic Beanstalk policies and storage patterns |
| `aws-devops.11` | CloudFormation on instances: cfn-init, cfn-signal, creation policies, update policies and wait conditions |
| `aws-devops.12` | Extending CloudFormation: custom resources, macros, modules, nested stacks and Hooks |
| `aws-devops.13` | Governed, reusable infrastructure: AWS Service Catalog, CloudFormation Guard and AWS CDK Aspects |
| `aws-devops.14` | Choosing configuration management: Systems Manager, AWS Config, AWS AppConfig and the end of AWS OpsWorks |
| `aws-devops.15` | Automating account vending: Account Factory, AFT, Customizations for Control Tower and Organizations APIs |
| `aws-devops.16` | Fleet inventory, desired state and compliance with Systems Manager |
| `aws-devops.17` | Operational automation with code: AWS Lambda, the AWS SDKs and AWS Step Functions |
| `aws-devops.18` | Resilience from business requirements: SLAs, single points of failure and Multi-AZ by design |
| `aws-devops.19` | Multi-Region designs: Route 53 failover, DynamoDB global tables, Aurora Global Database, S3 replication and CloudFront origin failover |
| `aws-devops.20` | EC2 Auto Scaling in depth: target tracking, step, scheduled and predictive scaling, warm pools and lifecycle hooks |
| `aws-devops.21` | Scaling containers and serverless: ECS capacity providers, Karpenter, Lambda concurrency and DynamoDB auto scaling |
| `aws-devops.22` | Disaster recovery strategies: backup and restore, pilot light, warm standby and multi-site |
| `aws-devops.23` | Automated recovery: health checks, EC2 automatic recovery, Route 53 ARC and AWS Elastic Disaster Recovery |
| `aws-devops.24` | CloudWatch at scale: metric streams, anomaly detection and Contributor Insights |
| `aws-devops.25` | Real-time log processing: subscription filters, Kinesis, Firehose, Lambda, OpenSearch and central logging |
| `aws-devops.26` | Storing and analysing logs: KMS encryption, retention, S3 lifecycle, Athena and Amazon Quick Sight |
| `aws-devops.27` | Operational events: AWS Health, CloudTrail and EventBridge with fan-out, queue and workflow patterns |
| `aws-devops.28` | AWS Config remediation at scale: custom rules, automatic remediation and organization conformance packs |
| `aws-devops.29` | Troubleshooting failed deployments: CodePipeline, CodeBuild, CodeDeploy and CloudFormation |
| `aws-devops.30` | Troubleshooting scaling and containers: Auto Scaling activities, ECS task failures and EKS pods |
| `aws-devops.31` | Root cause analysis on AWS: Systems Manager OpsCenter, CloudWatch investigations and AWS Health |
| `aws-devops.32` | Security controls across accounts and Regions: Security Hub central configuration, Control Tower controls and automated response |
| `aws-devops.33` | Detecting security events: exposed access keys, public buckets, drift and anomalous API activity |

## Module `aws-arch` (owned by CB24, AWS Certified Solutions Architect – Professional SAP-C03)

Professional-depth architecture lessons, written course-neutral (no course or exam name, no "in this course") for SAP-C03
and reusable by any AWS course. They build on the `aws-net`, `aws-int`, `aws-db`, `aws-ops` and `aws-ai` lessons above,
which SAP-C03 reuses as written. SAP-C03 also lists CB25's `aws-devops.03`, `.06`, `.09`, `.12`, `.13`, `.21` and `.23`
(pipelines, scanning, container deployments, CloudFormation extensions, Guard and CDK Aspects, scaling containers and
serverless, automated recovery) instead of writing those topics again. Free numbers after this: `aws-arch.26+`.

| Key | Title | Minutes |
|---|---|---|
| `aws-arch.01` | Data perimeters on AWS: trusted identities, trusted resources and expected networks | 8 |
| `aws-arch.02` | Compliance by design: data residency, sovereignty, audit trails and evidence | 8 |
| `aws-arch.03` | Post-quantum cryptography on AWS: ML-KEM in TLS and ML-DSA keys in AWS KMS | 6 |
| `aws-arch.04` | Resilient hybrid connectivity: Direct Connect resiliency models, VPN backup and AWS Cloud WAN | 8 |
| `aws-arch.05` | IP planning at scale: Amazon VPC IPAM, subnet strategy and IPv6 dual stack | 7 |
| `aws-arch.06` | Ingress and image hygiene for containers: ALB, NLB, API Gateway, the AWS Load Balancer Controller and Amazon ECR | 7 |
| `aws-arch.07` | Service-to-service networking: Amazon VPC Lattice and Amazon ECS Service Connect | 7 |
| `aws-arch.08` | Multi-tenant SaaS architectures: silo, pool and bridge isolation | 8 |
| `aws-arch.09` | Messaging guarantees: delivery, ordering and idempotency with SQS, SNS, EventBridge and Kinesis | 8 |
| `aws-arch.10` | Durable workflows: AWS Step Functions and Lambda durable functions | 7 |
| `aws-arch.11` | Cross-account and cross-Region event routing with Amazon EventBridge | 7 |
| `aws-arch.12` | Edge and real-time patterns: CloudFront Functions, Lambda@Edge and WebSocket APIs | 7 |
| `aws-arch.13` | Lakehouses and data sharing: Apache Iceberg, AWS Lake Formation, Redshift Spectrum and AWS Clean Rooms | 8 |
| `aws-arch.14` | Architecting generative AI on AWS: multi-account Amazon Bedrock, RAG and agents | 8 |
| `aws-arch.15` | ML inference on Amazon SageMaker AI: real-time, serverless, asynchronous and batch | 7 |
| `aws-arch.16` | Governing AI applications: AgentCore Identity, human approval and AI audit trails | 7 |
| `aws-arch.17` | Cost allocation at scale: tag policies, cost categories, split cost allocation and chargeback | 7 |
| `aws-arch.18` | Cutting database, storage and observability costs: Aurora I/O-Optimized, Database Savings Plans, gp3 and log retention | 8 |
| `aws-arch.19` | Planning a large migration: discovery, portfolio assessment, the 7 Rs and migration waves | 8 |
| `aws-arch.20` | Rehosting and modernizing with AWS Transform: Transform MGN, VMware, mainframe and .NET | 8 |
| `aws-arch.21` | Modernizing legacy integration: Amazon MQ, API façades and the strangler fig pattern | 7 |
| `aws-arch.22` | Disaster recovery at scale: AWS Elastic Disaster Recovery, Application Recovery Controller and AWS Resilience Hub | 8 |
| `aws-arch.23` | Chaos engineering and ransomware protection: AWS Fault Injection Service, Object Lock and snapshot lock | 7 |
| `aws-arch.24` | Service-level objectives and user experience: CloudWatch Application Signals, Synthetics and RUM | 7 |
| `aws-arch.25` | Safe operational automation: circuit breakers, bulkheads, backoff, load shedding and quotas | 7 |

## Planned by CB29 (Cloud Practitioner CLF-C02), written by the CB29 session

Foundational lessons for the AWS Certified Cloud Practitioner course, written course-neutral (no course name, no exam
framing in the script) so any AWS course can open with them. Module `aws-apps` is new (business, end-user, developer,
frontend and IoT services at overview depth).

| Key | Title | Minutes |
|---|---|---|
| `aws-core.03` | What cloud computing is: on-demand resources, pay-as-you-go and the six advantages of the cloud | 6 |
| `aws-core.04` | Cloud models: IaaS, PaaS and SaaS, and cloud, hybrid and on-premises deployments | 6 |
| `aws-core.05` | High availability, scalability, elasticity and agility on AWS | 6 |
| `aws-core.06` | Designing for the cloud: design for failure, loose coupling, automation and managed services | 6 |
| `aws-core.07` | The AWS Cloud Adoption Framework (AWS CAF): perspectives, capabilities and business outcomes | 6 |
| `aws-core.08` | Migrating to AWS: the 7 Rs and the AWS migration services | 7 |
| `aws-core.09` | Cloud economics: fixed vs variable costs, total cost of ownership, licensing and rightsizing | 7 |
| `aws-core.10` | Ways to work with AWS: the console, the CLI, SDKs, APIs and infrastructure as code | 6 |
| `aws-core.11` | Using multiple Availability Zones and Regions: resilience, disaster recovery, latency and data sovereignty | 6 |
| `aws-core.12` | AWS Support plans: Basic, Business Support+, Enterprise and Unified Operations | 6 |
| `aws-core.13` | Finding answers on AWS: documentation, whitepapers, Prescriptive Guidance, Knowledge Center and re:Post | 5 |
| `aws-core.14` | AWS Partners and AWS Marketplace: ISVs, system integrators and AWS Professional Services | 5 |
| `aws-security.07` | The AWS shared responsibility model: security of the cloud, security in the cloud, and how the line moves | 6 |
| `aws-security.08` | Compliance on AWS: AWS Artifact, compliance programs and data residency | 6 |
| `aws-security.09` | Governance and auditing on AWS: CloudTrail, AWS Config, CloudWatch and access reports | 6 |
| `aws-security.10` | AWS security services at a glance: GuardDuty, Inspector, Macie, Detective and Security Hub | 6 |
| `aws-security.11` | Security help on AWS: Trusted Advisor checks, AWS Marketplace products, security resources and abuse reports | 5 |
| `aws-iam.07` | Protecting the root user and credentials: root-only tasks, MFA, access keys and password policies | 6 |
| `aws-compute.06` | Simpler ways to run applications: Amazon Lightsail, AWS Elastic Beanstalk and AWS Batch | 6 |
| `aws-db.05` | Choosing a database on AWS: self-managed or managed, relational, NoSQL, graph and in-memory | 7 |
| `aws-storage.07` | Hybrid storage and instance store: AWS Storage Gateway, EC2 instance store and AWS Elastic Disaster Recovery | 6 |
| `aws-apps.01` | Business applications and end-user computing: Amazon Connect, Amazon SES, WorkSpaces and AppStream 2.0 | 6 |
| `aws-apps.02` | Developer tools, frontend and IoT: CodeBuild, CodePipeline, X-Ray, AWS Amplify and AWS IoT Core | 6 |
| `aws-ops.18` | Managing and governing AWS at scale: Systems Manager, Control Tower, Service Catalog, License Manager and Service Quotas | 6 |
| `aws-ops.19` | AWS Trusted Advisor and AWS Health: best-practice checks, events and the Health API | 6 |
| `aws-cost.02` | Beyond On-Demand: Dedicated Hosts, Dedicated Instances, Capacity Reservations and Reserved Instance flexibility | 6 |
| `aws-cost.03` | Data transfer and storage pricing: what is free, what is charged, and storage tiers | 6 |
| `aws-cost.04` | Estimating and paying for AWS: Pricing Calculator, the Free Tier, the Billing console and consolidated billing | 6 |
