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
| `aws-int.02` | Amazon SNS and Amazon EventBridge: publish/subscribe and event routing | 7 |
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

Free numbers for other sessions: `aws-core.03+`, `aws-net.17+`, `aws-compute.06+`, `aws-storage.07+`, `aws-db.05+`,
`aws-int.05+`, `aws-ops.18+`, `aws-security.07+`,
`aws-cost.02+`, and a new module such as `aws-dev` for developer topics (DVA-C03: SDKs, CodePipeline, X-Ray, SAM).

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
