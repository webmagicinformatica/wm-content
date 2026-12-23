# AWS Certified Solutions Architect - Professional (SAP-C03): exam guide

Source: AWS, "AWS Certified Solutions Architect - Professional (SAP-C03)" exam guide
(docs.aws.amazon.com/aws-certification/latest/solutions-architect-professional-03/, read 23 Dec 2026), its pages
"Comparison of SAP-C02 and SAP-C03" and "In-Scope and Out-of-Scope Services and Features", and the certification page
aws.amazon.com/certification/certified-solutions-architect-professional (read 23 Dec 2026). **SAP-C02 was in use until
16 November 2026; SAP-C03 is the exam from 17 November 2026.** The domain names, weights, tasks, skills and service lists
below are transcribed from the guide. Exam facts change, so lessons must tell learners to check them on the official pages.

**Exam facts (23 Dec 2026):** Professional level. 75 questions: 65 scored and 10 unscored (not identified). Question
types: multiple choice (one correct of four) and multiple response (two or more correct of five or more; all must be
chosen to score). 180 minutes. Scaled score 100 to 1,000, pass mark **750**; compensatory scoring (no per-section pass);
unanswered questions are wrong and there is no penalty for guessing. US$300 (see AWS's exam pricing page for local
currency). Pearson VUE test centre or online proctored. English, Japanese, Korean, Portuguese (Brazil), Simplified
Chinese and Spanish (Latin America). Valid for 3 years.

**Who it is for:** individuals in a solutions architect role with 2 or more years of experience using AWS services to
design and implement cloud solutions; able to evaluate cloud application requirements, make architectural
recommendations, and give expert guidance on designs that span multiple applications and projects in a complex
organization, including architectures built for the cloud, serverless architectures and AI-integrated architectures in
multi-account environments. The exam validates the ability to: design architectures built for the cloud with AI/ML
integration; design security, compliance and governance architectures; design cost-optimized architectures; design for
resilience, migration and business continuity; design for operational excellence and automation.

**Out of scope for the candidate:** in-depth knowledge of operating systems; AI/ML model training, fine-tuning and data
science workflows; security incident forensics and detailed threat investigation; application code development and
debugging.

## Domains and weights

| Domain | Weight |
|---|---|
| 1. Architecture Design and Implementation Built for the Cloud | 25% |
| 2. Security, Compliance, and Governance | 25% |
| 3. Cost-Optimized Architecture Design | 15% |
| 4. Resilience, Migration, and Business Continuity | 15% |
| 5. Operational Excellence and Automation | 20% |

SAP-C02 had four domains (Design Solutions for Organizational Complexity 26%, Design for New Solutions 29%, Continuous
Improvement for Existing Solutions 25%, Accelerate Workload Migration and Modernization 20%). SAP-C03 reorganizes them
around the Well-Architected pillars, adds AI/ML integration (Task 1.2), responsible AI controls (Task 2.5), hybrid
compute, IPv6, lakehouse and data-sharing patterns, post-quantum cryptography, data residency, chaos engineering,
policy as code, AI evaluation and SLO design. Removed from the blueprint text: application upgrade path, delegating to
AWS, migration-tool security (AWS notes these may still be implicit).

## Content Domain 1: Architecture Design and Implementation Built for the Cloud (25%)

- Task 1.1: Design architectures built for the cloud.
- Task 1.2: Integrate AI and ML services into architectures.
- Task 1.3: Design hybrid cloud integration patterns.
- Task 1.4: Design network architectures.
- Task 1.5: Design data, storage, and database architectures.
### Task 1.1: Design architectures built for the cloud.
- Skill 1.1.1: Design event-driven architectures that use appropriate messaging patterns such as idempotency, ordering, and delivery guarantees (for example, by using Amazon EventBridge, Amazon SQS FIFO queues and standard queues, Amazon SNS, Amazon Kinesis with partition keys).
- Skill 1.1.2: Design stateless applications that use externalized state management (for example, by using Amazon DynamoDB, Amazon S3, Amazon ElastiCache).
- Skill 1.1.3: Design serverless data processing and analysis pipelines (for example, by using Amazon Kinesis Data Streams, AWS Glue, Amazon Athena, AWS Lambda).
- Skill 1.1.4: Design multi-step workflows that have durable execution patterns (for example, by using AWS Step Functions, durable Lambda functions).
- Skill 1.1.5: Implement cross-account and cross-Region event routing patterns that use event buses and event forwarding.
- Skill 1.1.6: Design container orchestration for microservices by using managed services (for example, Amazon EKS, Amazon ECS, AWS Fargate).
- Skill 1.1.7: Design service mesh architectures that facilitate microservice communication and observability (for example, by using Amazon VPC Lattice, Amazon ECS Service Connect).
- Skill 1.1.8: Manage container images by configuring security scans and lifecycle policies (for example, by using Amazon ECR).
- Skill 1.1.9: Design auto scaling patterns for serverless and containerized workloads (for example, by using Lambda concurrency, Horizontal Pod Autoscaler, Cluster Autoscaler, Amazon ECS service auto scaling, AWS Application Auto Scaling).
- Skill 1.1.10: Design ingress patterns and optimize resources for specific usage patterns (for example, Application Load Balancer, Network Load Balancer, AWS Load Balancer Controller, Amazon API Gateway).
- Skill 1.1.11: Design edge architectures to meet latency requirements (for example, by using Amazon CloudFront Functions, Lambda@Edge).
- Skill 1.1.12: Design architectures that support real-time data processing by using WebSocket and publish-subscribe patterns (for example, by using API Gateway WebSocket APIs).
- Skill 1.1.13: Design multi-tenant architectures that use tenant isolation patterns (for example, siloed or pooled resources, Amazon Cognito tenant context, row-level security, tenant-specific encryption).
### Task 1.2: Integrate AI and ML services into architectures.
- Skill 1.2.1: Design generative AI integrations for applications, including for multi-account deployment patterns (for example, by using Amazon Bedrock).
- Skill 1.2.2: Design AI agent architectures that integrate with tools (for example, by using Amazon Bedrock AgentCore, Amazon Bedrock Knowledge Bases).
- Skill 1.2.3: Design ML inference architectures (for example, Amazon SageMaker AI endpoints).
- Skill 1.2.4: Design RAG architectures, including ingestion and retrieval strategies (for example, Amazon Bedrock knowledge bases that use vector stores).
### Task 1.3: Design hybrid cloud integration patterns.
- Skill 1.3.1: Design hybrid connectivity that provides redundancy and failover capabilities (for example, by using AWS Direct Connect, AWS VPN, AWS Transit Gateway).
- Skill 1.3.2: Design data synchronization strategies for hybrid workloads (for example, by using AWS DataSync, AWS Storage Gateway, AWS Transfer Family).
- Skill 1.3.3: Design integration patterns to modernize legacy systems by using data transformations (for example, by using API Gateway, Lambda, Amazon MQ).
- Skill 1.3.4: Design DNS solutions for hybrid environments (for example, by using Amazon Route 53 Resolver endpoints, Route 53 private hosted zones, split-horizon DNS, conditional forwarding).
- Skill 1.3.5: Design hybrid compute patterns (for example, by using Amazon EKS Anywhere, Amazon ECS Anywhere, AWS Outposts, AWS Local Zones).
### Task 1.4: Design network architectures.
- Skill 1.4.1: Design multi-VPC architectures that provide hybrid and multi-account connectivity (for example, VPC peering, AWS PrivateLink).
- Skill 1.4.2: Design VPC architectures by using subnet strategies, IP address management, and network segmentation (for example, by using Amazon VPC IP Address Manager [IPAM], public and private subnets).
- Skill 1.4.3: Design network security architectures that include traffic inspection, traffic filtering, and application layer protection (for example, by using AWS Network Firewall, AWS WAF, Gateway Load Balancers, security groups, network ACLs, VPC Flow Logs).
- Skill 1.4.4: Design IPv6 adoption and dual-stack migration strategies.
- Skill 1.4.5: Design global traffic routing strategies for multi-Region applications (for example, by using Route 53 routing policies, AWS Global Accelerator).
### Task 1.5: Design data, storage, and database architectures.
- Skill 1.5.1: Design data lake and lakehouse architectures (for example, by using Amazon S3, AWS Lake Formation, Amazon Redshift Spectrum, Apache Iceberg).
- Skill 1.5.2: Design real-time and batch analytics pipelines (for example, by using Amazon EMR, Amazon Redshift, Amazon Managed Streaming for Apache Kafka [Amazon MSK], Amazon AppFlow).
- Skill 1.5.3: Select appropriate database services based on workload requirements such as access patterns, consistency needs, and scalability (for example, Amazon RDS, Amazon Aurora, Amazon DynamoDB, Amazon Redshift).
- Skill 1.5.4: Design database scaling solutions to provide high availability (for example, by using read replicas, Amazon Aurora Global Database, Amazon DynamoDB global tables, Amazon RDS Multi-AZ deployments).
- Skill 1.5.5: Design storage architectures based on access patterns and performance requirements (for example, by using Amazon S3, Amazon EBS, Amazon EFS, Amazon FSx).
- Skill 1.5.6: Design data caching strategies to optimize performance (for example, by using ElastiCache, DynamoDB Accelerator [DAX]).
- Skill 1.5.7: Design data cataloging and cross-account data sharing patterns (for example, AWS Glue Data Catalog, Lake Formation, AWS Clean Rooms).

## Content Domain 2: Security, Compliance, and Governance (25%)

- Task 2.1: Design identity security architectures.
- Task 2.2: Design solutions to implement encryption and key management strategies.
- Task 2.3: Design multi-account governance and compliance solutions.
- Task 2.4: Design architectures to meet compliance requirements.
- Task 2.5: Design security and responsible AI controls.
### Task 2.1: Design identity security architectures.
- Skill 2.1.1: Implement identity federation by using standard protocols (for example, AWS IAM Identity Center, SAML 2.0, OpenID Connect, System for Cross-domain Identity Management [SCIM]).
- Skill 2.1.2: Design application authentication and authorization solutions (for example, by using Amazon Cognito user pools, identity pools, OAuth 2.0, Amazon EKS Pod Identity).
- Skill 2.1.3: Design least-privilege access controls such as cross-account access and temporary credentials (for example, by using IAM roles, IAM policies, permissions boundaries, external IDs, session policies, attribute-based access control [ABAC]).
- Skill 2.1.4: Design data perimeter controls and external access validation solutions (for example, by using AWS Identity and Access Management Access Analyzer, VPC endpoint policies, AWS Verified Access).
- Skill 2.1.5: Design workload identities for hybrid and multi-cloud environments (for example, by using IAM Roles Anywhere).
### Task 2.2: Design solutions to implement encryption and key management strategies.
- Skill 2.2.1: Implement encryption at rest by using customer managed keys and automatic key rotation (for example, by using AWS KMS).
- Skill 2.2.2: Implement encryption in transit by using certificate management (for example, TLS 1.3, AWS Certificate Manager [ACM], AWS Private CA).
- Skill 2.2.3: Implement dedicated hardware security modules to comply with regulations (for example, AWS CloudHSM).
- Skill 2.2.4: Design post-quantum cryptography strategies (for example, by using AWS KMS with Module-Lattice Digital Signature Algorithm [ML-DSA], Module-Lattice-Based Key-Encapsulation Mechanism [ML-KEM]).
### Task 2.3: Design multi-account governance and compliance solutions.
- Skill 2.3.1: Design organizational structures that include features such as guardrails, landing zones, and automated account provisioning (for example, by using AWS Organizations, OUs, AWS Control Tower, AWS Control Tower Account Factory).
- Skill 2.3.2: Implement centralized logging and configuration management solutions, including solutions for AI model invocations and responses (for example, by using AWS CloudTrail organization trails, AWS Config aggregation, AWS GuardDuty, Amazon Security Lake, AWS Security Hub, Amazon CloudWatch Logs).
- Skill 2.3.3: Configure cross-account resource sharing (for example, AWS Resource Access Manager [AWS RAM], AWS Transit Gateway).
- Skill 2.3.4: Design policy enforcement by using SCPs and RCPs.
- Skill 2.3.5: Implement automated compliance monitoring (for example, by using AWS Config rules, AWS Security Hub CSPM).
- Skill 2.3.6: Configure automated vulnerability scanning and patch management (for example, by using Amazon Inspector, AWS Systems Manager Patch Manager).
### Task 2.4: Design architectures to meet compliance requirements.
- Skill 2.4.1: Design architectures to meet data protection requirements (for example, by implementing encryption, access controls, audit logging).
- Skill 2.4.2: Design solutions to meet regulatory requirements such as data sovereignty controls.
- Skill 2.4.3: Implement audit trail management for regulated workloads, including for AI services.
- Skill 2.4.4: Design data residency controls such as AWS Region-specific deployments and transfer restrictions.
- Skill 2.4.5: Implement compliance evidence collection and reporting solutions (for example, by using AWS Artifact).
- Skill 2.4.6: Implement risk assessment solutions for cloud architectures such as threat modeling and mitigation strategies.
### Task 2.5: Design security and responsible AI controls.
- Skill 2.5.1: Implement content filtering and compliance controls for generative AI services (for example, by using Amazon Bedrock Guardrails).
- Skill 2.5.2: Implement access controls for generative and agentic AI applications (for example, by using Amazon Bedrock AgentCore Identity).
- Skill 2.5.3: Design human oversight workflows that include approval mechanisms for AI operations (for example, by using AWS Step Functions).

## Content Domain 3: Cost-Optimized Architecture Design (15%)

- Task 3.1: Design architectures based on AWS pricing models.
- Task 3.2: Optimize data transfer and network costs.
- Task 3.3: Design cost allocation and visibility solutions.
- Task 3.4: Optimize storage and database costs.
### Task 3.1: Design architectures based on AWS pricing models.
- Skill 3.1.1: Select appropriate purchase options based on usage patterns, including commitment-based and capacity-based options (for example, provisioned capacity, Reserved Instances, AWS Savings Plans, Spot Instances, On-Demand Instances).
- Skill 3.1.2: Design cost-optimized architectures to meet workload requirements (for example, by using Graviton-based instances, AWS Step Functions Standard Workflows or Express Workflows, AWS Lambda functions).
- Skill 3.1.3: Implement rightsizing and scaling strategies based on performance metrics (for example, by using AWS Compute Optimizer, scheduled scaling, target tracking policies, AWS Fargate Spot).
- Skill 3.1.4: Optimize costs for AI/ML workloads by selecting the appropriate service tier, implementing batching strategies, and designing caching patterns (for example, by using Amazon Bedrock, Amazon SageMaker AI).
### Task 3.2: Optimize data transfer and network costs.
- Skill 3.2.1: Design content delivery architectures, origin selection strategies, caching strategies, and failover patterns (for example, by using Amazon CloudFront, Amazon CloudFront Origin Shield).
- Skill 3.2.2: Optimize data transfer costs by using strategies such as private connectivity, Regional traffic patterns, and inter-Availability Zone/inter-Region strategies (for example, by using VPC endpoints, NAT gateways, Availability Zone-aware architectures).
- Skill 3.2.3: Configure cost-aware, multi-Region data replication (for example, by using Amazon S3 Cross-Region Replication, Amazon DynamoDB global tables).
- Skill 3.2.4: Design cost-effective network architectures (for example, by using AWS Transit Gateway data processing charges, AWS PrivateLink pricing models).
- Skill 3.2.5: Optimize data transfer costs for AI/ML workloads by using strategies such as cross-Region inference routing.
### Task 3.3: Design cost allocation and visibility solutions.
- Skill 3.3.1: Design tagging strategies for cost allocation (for example, by using tags for business units, projects, and environments).
- Skill 3.3.2: Configure cost reporting and analytics solutions that use detailed billing data (for example, by using AWS Cost Explorer, AWS Cost and Usage Reports).
- Skill 3.3.3: Implement policy-based tagging enforcement for cost allocation (for example, by using SCPs, AWS Config rules, tag policies).
- Skill 3.3.4: Implement chargeback and showback capabilities for cost allocation (for example, by using cost categories, split cost allocation, token usage monitoring for Amazon Bedrock).
- Skill 3.3.5: Configure cost monitoring and alerting solutions that include budget thresholds and anomaly detection (for example, by using AWS Budgets, AWS Cost Anomaly Detection).
### Task 3.4: Optimize storage and database costs.
- Skill 3.4.1: Implement intelligent storage tiering and lifecycle policies (for example, by using Amazon S3 Intelligent-Tiering, S3 Lifecycle policies, S3 Glacier storage classes, Amazon EFS lifecycle policies).
- Skill 3.4.2: Optimize block storage costs by selecting appropriate volume types and provisioning appropriate input/output operations per second (IOPS) (for example, Amazon EBS gp3 volumes, EBS gp2 volumes, Provisioned IOPS).
- Skill 3.4.3: Optimize database costs by selecting appropriate capacity modes and reserved capacity (for example, DynamoDB capacity modes, Amazon RDS reserved DB instances, Amazon Aurora serverless, Aurora I/O-Optimized, Database Savings Plans).
- Skill 3.4.4: Implement backup and disaster recovery mechanisms that use cost-optimized retention policies (for example, by using AWS Backup, Amazon Data Lifecycle Manager).
- Skill 3.4.5: Design cost-effective observability solutions that include features such as log filtering, metric aggregation, and retention optimization.

## Content Domain 4: Resilience, Migration, and Business Continuity (15%)

- Task 4.1: Design migration strategies by using AWS frameworks.
- Task 4.2: Design disaster recovery architectures.
- Task 4.3: Design solutions to meet business continuity and resiliency requirements.
### Task 4.1: Design migration strategies by using AWS frameworks.
- Skill 4.1.1: Design discovery and portfolio assessment solutions to map dependencies and plan migration waves.
- Skill 4.1.2: Implement rehosting strategies (for example, by using AWS Transform MGN [previously known as AWS Application Migration Service], AWS Transform).
- Skill 4.1.3: Design database and data migration strategies (for example, by using AWS Database Migration Service, AWS DataSync).
- Skill 4.1.4: Design replatforming strategies that use managed services to reduce operational overhead (for example, Amazon RDS, Amazon Aurora, Amazon ECS, AWS Lambda).
- Skill 4.1.5: Implement refactor strategies such as microservices decomposition, serverless adoption, and incremental modernization patterns (for example, strangler fig pattern).
- Skill 4.1.6: Modernize legacy workloads, including mainframes, applications, and databases.
### Task 4.2: Design disaster recovery architectures.
- Skill 4.2.1: Design disaster recovery solutions to meet business requirements (for example, RTO, RPO, costs).
- Skill 4.2.2: Configure continuous replication to recover quickly from incidents (for example, by using AWS Elastic Disaster Recovery).
- Skill 4.2.3: Establish disaster recovery assessment and recovery procedures (for example, by using AWS Resilience Hub, AWS Systems Manager runbooks).
- Skill 4.2.4: Implement multi-Region disaster recovery solutions that include features such as data replication and failover (for example, by using Amazon Route 53 health checks, AWS Global Accelerator, Amazon Application Recovery Controller).
- Skill 4.2.5: Establish disaster recovery testing and validation procedures (for example, by using AWS Resilience Hub).
- Skill 4.2.6: Implement multi-cluster container strategies to provide high availability and disaster recovery (for example, by using Amazon EKS, Amazon ECS).
### Task 4.3: Design solutions to meet business continuity and resiliency requirements.
- Skill 4.3.1: Configure centralized backup governance and cross-account backup policies (for example, by using AWS Backup).
- Skill 4.3.2: Design failover tests and measure recovery times (for example, by using AWS Fault Injection Service, Amazon Route 53 health checks).
- Skill 4.3.3: Design technically resilient architectures that have features such as redundancy, fault tolerance, and self-healing capabilities.
- Skill 4.3.4: Protect data against ransomware and accidental deletion (for example, by using Amazon S3 Object Lock, Amazon EBS snapshot lock, AWS Backup Vault Lock).
- Skill 4.3.5: Implement chaos engineering with controlled failure scenarios (for example, by using AWS Fault Injection Service experiment templates, steady-state hypotheses).

## Content Domain 5: Operational Excellence and Automation (20%)

- Task 5.1: Design infrastructure as code.
- Task 5.2: Design CI/CD and DevSecOps pipelines.
- Task 5.3: Design observability and monitoring solutions.
- Task 5.4: Design operational automation and resilient systems.
### Task 5.1: Design infrastructure as code.
- Skill 5.1.1: Implement infrastructure as code by using declarative and imperative approaches (for example, AWS CloudFormation, AWS CDK).
- Skill 5.1.2: Design policy as code to perform proactive validation, enforcement, and drift remediation (for example, by using AWS CloudFormation Hooks, AWS CDK aspects, AWS Config rules, SCPs).
- Skill 5.1.3: Manage secrets in infrastructure code (for example, by using AWS Secrets Manager, AWS Systems Manager Parameter Store).
- Skill 5.1.4: Design multi-account and multi-Region infrastructure deployments (for example, by using CloudFormation StackSets).
### Task 5.2: Design CI/CD and DevSecOps pipelines.
- Skill 5.2.1: Design CI/CD solutions to orchestrate automated build and deployment pipelines (for example, by using AWS CodePipeline, AWS CodeBuild, AWS CodeDeploy, AWS CodeCommit).
- Skill 5.2.2: Implement security scanning in pipelines to assess vulnerabilities and sign artifacts (for example, by using Amazon Inspector, Amazon ECR image scanning).
- Skill 5.2.3: Configure multi-account and multi-Region deployment pipelines that include features such as role delegation and artifact promotion (for example, by using CodePipeline cross-account deployments).
- Skill 5.2.4: Evaluate AI/ML applications and validate outputs (for example, by using Amazon Bedrock Evaluations).
- Skill 5.2.5: Implement deployment strategies that provide rollback capabilities (for example, blue/green, canary, rolling deployments).
### Task 5.3: Design observability and monitoring solutions.
- Skill 5.3.1: Implement observability by collecting metrics, logs, and distributed tracing by using standardized instrumentation (for example, by using Amazon CloudWatch, AWS X-Ray, AWS Distro for OpenTelemetry).
- Skill 5.3.2: Implement monitoring for containerized applications (for example, by using Amazon ECS, Amazon EKS with Container Insights).
- Skill 5.3.3: Implement multi-account log aggregation with cross-account subscriptions and centralized archives (for example, by using Amazon CloudWatch Logs subscriptions, Amazon S3 archival storage tiers).
- Skill 5.3.4: Configure alerting solutions (for example, by using CloudWatch alarms, Amazon SNS, AWS Systems Manager).
- Skill 5.3.5: Monitor metrics for AI/ML workloads, including model performance, AI agent performance, inference latency, and model drift.
- Skill 5.3.6: Design monitoring solutions for the user experience by using strategies such as synthetic transactions and real user monitoring (for example, by using Amazon CloudWatch Synthetics, Amazon CloudWatch RUM).
- Skill 5.3.7: Design service-level objectives (SLOs) that have measurable indicators and alerts (for example, by using CloudWatch, CloudWatch Application Signals).
### Task 5.4: Design operational automation and resilient systems.
- Skill 5.4.1: Implement health monitoring, capacity planning, and operational responses (for example, by using CloudWatch alarms, Amazon EventBridge, AWS Systems Manager, Service Quotas).
- Skill 5.4.2: Configure controlled remediation solutions that have safety constraints (for example, circuit breakers, rate limits, bulkhead patterns, retry patterns with exponential backoff).
- Skill 5.4.3: Configure auto scaling policies that are based on metrics and scheduled scaling policies (for example, target tracking scaling, predictive scaling for Auto Scaling groups).
- Skill 5.4.4: Design automated failure recovery solutions that use health checks and replacement strategies (for example, by using Auto Scaling health checks, Amazon ECS task replacement, AWS Lambda retry policies).
- Skill 5.4.5: Configure automated runbooks and incident response procedures for operational tasks such as patching, remediation, and scaling.

## In-scope AWS services and features (non-exhaustive)
- **Analytics:** Amazon AppFlow, Amazon Athena, Amazon EMR, Amazon Kinesis Data Streams, Amazon Managed Streaming for Apache Kafka (Amazon MSK), Amazon OpenSearch Service, Amazon QuickSight, Amazon Redshift, AWS Clean Rooms, AWS Glue, AWS Lake Formation
- **Application Integration:** Amazon EventBridge, Amazon MQ, Amazon SNS, Amazon SQS, AWS Step Functions
- **Cloud Financial Management:** AWS Budgets, AWS Cost and Usage Report, AWS Cost Categories, AWS Cost Explorer, Reserved Instances, Savings Plans
- **Compute:** Amazon EC2, AWS Application Auto Scaling, AWS Elastic Beanstalk, AWS Fargate, AWS Lambda, AWS Local Zones, AWS Outposts
- **Containers:** Amazon ECR, Amazon ECS, Amazon EKS
- **Database:** Amazon Aurora, Amazon DocumentDB, Amazon DynamoDB, Amazon ElastiCache, Amazon Keyspaces, Amazon MemoryDB, Amazon Neptune, Amazon RDS, Amazon Timestream
- **Developer Tools:** AWS CDK, AWS CloudFormation, AWS CodeBuild, AWS CodeCommit, AWS CodeDeploy, AWS CodePipeline, AWS Distro for OpenTelemetry, AWS X-Ray
- **Machine Learning and Artificial Intelligence:** Amazon Bedrock, Amazon SageMaker AI
- **Management and Governance:** Amazon CloudWatch, AWS CloudTrail, AWS Compute Optimizer, AWS Config, AWS Control Tower, AWS Organizations, AWS Resilience Hub, AWS Resource Access Manager (AWS RAM), Service Quotas, AWS Systems Manager
- **Migration and Transfer:** AWS Transform MGN (previously known as AWS Application Migration Service), AWS Data Transfer Terminal, AWS DMS, AWS DataSync, AWS SCT, AWS Storage Gateway, AWS Transfer Family, AWS Transform
- **Networking and Content Delivery:** Amazon API Gateway, Amazon CloudFront, Amazon Route 53, Amazon VPC, Amazon VPC Lattice, AWS Cloud WAN, AWS Direct Connect, AWS Global Accelerator, AWS Network Firewall, AWS PrivateLink, AWS Transit Gateway, AWS VPN, Elastic Load Balancing (ELB)
- **Security, Identity, and Compliance:** Amazon Cognito, Amazon GuardDuty, Amazon Inspector, Amazon Security Lake, Amazon Verified Permissions, AWS Certificate Manager (ACM), AWS CloudHSM, AWS Directory Service, IAM, AWS KMS, AWS Secrets Manager, AWS Security Hub, AWS Shield, AWS Verified Access, AWS WAF
- **Storage:** Amazon Data Lifecycle Manager, Amazon EBS, Amazon EFS, Amazon FSx, Amazon S3, AWS Backup, AWS Elastic Disaster Recovery
- **Testing and Resilience:** AWS Fault Injection Service

## Out of scope
- **Blockchain:** Amazon Managed Blockchain (AMB)
- **Compute:** Amazon Lightsail
- **Databases:** Amazon RDS Custom for Oracle
- **Frontend Web and Mobile Services:** AWS Device Farm
- **Game Tech:** Amazon GameLift
- **Machine Learning (ML) and Artificial Intelligence (AI):** Amazon Comprehend Medical, Amazon Transcribe Medical, AWS DeepComposer, AWS DeepRacer
- **Media:** Amazon Interactive Video Service (Amazon IVS), AWS Elemental MediaConvert, AWS Elemental MediaLive
- **Quantum Technologies:** Amazon Braket
- **Satellite:** AWS Ground Station

## Services new to the in-scope list in SAP-C03

Amazon Bedrock, Amazon Data Lifecycle Manager, Amazon MemoryDB, Amazon Security Lake, Amazon Verified Permissions,
Amazon VPC Lattice, AWS Application Auto Scaling, AWS CDK, AWS Clean Rooms, AWS Cloud WAN, AWS CodeCommit, AWS Cost
Categories, AWS Data Transfer Terminal, AWS Distro for OpenTelemetry, AWS Fault Injection Service, AWS Local Zones, AWS
Resilience Hub, AWS Transform, AWS Verified Access, Reserved Instances. SAP-C03 lists parent service names, with their
sub-features included. AWS Application Migration Service is now named **AWS Transform MGN**.

