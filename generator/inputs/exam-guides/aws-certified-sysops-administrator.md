# AWS Certified CloudOps Engineer - Associate (SOA-C03): exam guide

Source: AWS, "AWS Certified CloudOps Engineer - Associate: Exam Guide (SOA-C03)"
(docs.aws.amazon.com/aws-certification/latest/sysops-administrator-associate-03/, PDF read 23 Dec 2026) and the
certification page aws.amazon.com/certification/certified-cloudops-engineer-associate. The guide's change history
lists version 1.0 (30 Sep 2025), 1.1 (1 Jun 2026) and 1.2 (29 Oct 2026). SOA-C03 replaced SysOps Administrator -
Associate SOA-C02 on 30 Sep 2025 (C02 was in use until 29 Sep 2025), and the certification was renamed CloudOps
Engineer - Associate; the exam code stays SOA. The domain names, weights, task statements, skills and service lists
below are transcribed from the guide. The exam facts change, so lessons must tell learners to check them on the
official pages. AWS publishes guide updates at least one month before they reach the exam.

**Exam facts (23 Dec 2026):** Associate level. 65 questions: 50 scored and 15 unscored (not identified). Question
types: multiple choice (one correct of four) and multiple response (two or more correct of five or more). **No exam
labs** (SOA-C02 had them until March 2023; SOA-C03 has none). 130 minutes. Scaled score 100 to 1,000, pass mark
**720**; compensatory scoring (no per-domain pass); unanswered questions count as wrong and there is no penalty for
guessing. US$150 (see AWS's exam pricing page for local currency). Pearson VUE test centre or online proctored.
English, Japanese, Korean and Simplified Chinese (Korean and Simplified Chinese retire after 19 Nov 2026). Valid for
3 years. The exam uses official short service names (Amazon SNS, not Amazon Simple Notification Service); the
in-exam Help lists them.

**Who it is for:** CloudOps engineers. One year of experience with deployment, management, troubleshooting,
networking and security on AWS, and at least one year in a related operations role such as system administrator.
The exam validates the ability to deploy, manage and operate workloads on AWS, and to: support and maintain AWS
workloads according to the AWS Well-Architected Framework; perform operations by using the AWS Management Console
and the AWS CLI; implement security controls to meet compliance requirements; monitor, log and troubleshoot systems;
apply networking concepts (DNS, TCP, IP, firewalls); implement architectural requirements (high availability,
performance, capacity); perform business continuity and disaster recovery procedures; identify, classify and
remediate incidents.

**Recommended general IT knowledge:** monitoring, logging and troubleshooting techniques; networking concepts (DNS,
TCP, IP, firewalls); implementing architectural requirements; at least one scripting language; at least one major
operating system; cloud computing; containerization and orchestration basics; CI/CD and Git.

**Recommended AWS knowledge:** the AWS Well-Architected Framework; AWS storage and container solutions; AWS
monitoring tools; the AWS Management Console, the AWS CLI, IaC solutions and AWS CloudFormation; AWS networking and
security services; implementing AWS security controls and compliance requirements; cloud financial management;
operations within hybrid and multi-VPC environments; AWS database services (Amazon RDS, Amazon DynamoDB, Amazon
ElastiCache); AWS compute services (Amazon EC2, AWS Lambda, Amazon ECS).

**Out of scope for the candidate:** design distributed architectures; design CI/CD pipelines; design hybrid and
multi-VPC networking; develop software; define security, compliance and governance requirements; develop ransomware
defense strategies; assess and plan resource capacity; analyze costs and total cost of ownership; manage billing and
invoicing for AWS services.

## Content domains and weights (of scored content)

| Domain | Weight |
|---|---|
| 1. Monitoring, Logging, Analysis, Remediation, and Performance Optimization | 22% |
| 2. Reliability and Business Continuity | 22% |
| 3. Deployment, Provisioning, and Automation | 22% |
| 4. Security and Compliance | 16% |
| 5. Networking and Content Delivery | 18% |

### Domain 1: Monitoring, Logging, Analysis, Remediation, and Performance Optimization (22%)

**Task 1.1: Implement metrics, alarms, and filters by using AWS monitoring and logging services.**
- 1.1.1 Use AWS services (for example, Amazon CloudWatch, AWS CloudTrail, Amazon Managed Service for Prometheus) to
  configure monitoring and logging for workloads (for example, serverless, compute, AI).
- 1.1.2 Configure and manage the CloudWatch agent to collect metrics and logs from EC2 instances, Amazon ECS
  clusters, or Amazon EKS clusters.
- 1.1.3 Configure, identify, and troubleshoot CloudWatch alarms that can invoke AWS services directly or through
  Amazon EventBridge (for example, by creating composite alarms and identifying their invokable actions).
- 1.1.4 Create, implement, and manage customizable and shareable CloudWatch dashboards that display metrics and
  alarms for AWS resources across multiple accounts and AWS Regions.
- 1.1.5 Configure AWS services to send notifications to Amazon SNS and to invoke alarms that send notifications to
  Amazon SNS.

**Task 1.2: Identify and remediate issues by using monitoring and availability metrics.**
- 1.2.1 Analyze performance metrics and automate remediation strategies by using AWS services and functionality
  (for example, CloudWatch, Lambda, AWS Systems Manager, CloudTrail, Kiro, AWS DevOps Agent).
- 1.2.2 Use EventBridge to route, enrich, and deliver events, and troubleshoot any issues with event bus rules.
- 1.2.3 Create or run custom and predefined Systems Manager Automation runbooks (for example, by using AWS SDKs or
  custom scripts) to automate tasks and streamline processes on AWS.

**Task 1.3: Implement performance optimization strategies for compute, storage, and database resources.**
- 1.3.1 Optimize compute resources and remediate performance problems by using performance metrics, resource tags,
  and AWS tools.
- 1.3.2 Analyze Amazon EBS performance metrics, troubleshoot issues, and optimize volume types to improve
  performance and reduce cost.
- 1.3.3 Implement and optimize S3 performance strategies (for example, AWS DataSync, S3 Transfer Acceleration,
  multipart uploads, S3 Lifecycle policies) to enhance data transfer, storage efficiency, and access patterns.
- 1.3.4 Evaluate and select shared storage solutions (for example, Amazon EFS, Amazon FSx, Amazon S3 Files), and
  optimize the solutions (for example, EFS lifecycle policies) for specific use cases and requirements.
- 1.3.5 Monitor Amazon RDS metrics (for example, Amazon RDS Performance Insights, CloudWatch alarms) and modify
  configurations to increase performance efficiency (for example, Performance Insights proactive recommendations,
  RDS Proxy).
- 1.3.6 Implement, monitor, and optimize EC2 instances and their associated storage and networking capabilities
  (for example, EC2 placement groups).

### Domain 2: Reliability and Business Continuity (22%)

**Task 2.1: Implement scalability and elasticity.**
- 2.1.1 Configure and manage scaling mechanisms in compute environments.
- 2.1.2 Implement caching by using AWS services to enhance dynamic scalability (for example, Amazon CloudFront,
  Amazon ElastiCache).
- 2.1.3 Configure and manage scaling in AWS managed databases (for example, Amazon RDS, DynamoDB).

**Task 2.2: Implement highly available and resilient environments.**
- 2.2.1 Configure and troubleshoot Elastic Load Balancing (ELB) and Amazon Route 53 health checks.
- 2.2.2 Configure fault-tolerant systems (for example, Multi-AZ deployments).

**Task 2.3: Implement backup and restore strategies.**
- 2.3.1 Automate snapshots and backups for AWS resources (for example, EC2 instances, RDS DB instances, EBS volumes,
  S3 buckets, DynamoDB tables) by using AWS services (for example, AWS Backup).
- 2.3.2 Use various methods to restore databases (for example, point-in-time restore) to meet recovery time
  objective (RTO), recovery point objective (RPO), and cost requirements.
- 2.3.3 Implement versioning for storage services (for example, Amazon S3, Amazon FSx).
- 2.3.4 Follow disaster recovery procedures and best practices (for example, backup and restore, pilot light, warm
  standby, active/active).

### Domain 3: Deployment, Provisioning, and Automation (22%)

**Task 3.1: Provision and maintain cloud resources.**
- 3.1.1 Create and manage AMIs and container images (for example, EC2 Image Builder).
- 3.1.2 Create and manage AWS resources by using CloudFormation and the AWS CDK.
- 3.1.3 Identify and remediate deployment issues (for example, subnet sizing issues, CloudFormation errors,
  permissions issues).
- 3.1.4 Provision and share resources across multiple Regions and accounts (for example, AWS Resource Access Manager
  [AWS RAM], CloudFormation StackSets).
- 3.1.5 Implement deployment strategies and services.
- 3.1.6 Use and manage third-party tools to automate resource deployment (for example, Terraform, Git).

**Task 3.2: Automate the management of existing resources.**
- 3.2.1 Use AWS services to automate operational processes (for example, Systems Manager).
- 3.2.2 Implement event-driven automation by using AWS services and features (for example, Lambda, S3 Event
  Notifications, EventBridge, AWS DevOps Agent).

### Domain 4: Security and Compliance (16%)

**Task 4.1: Implement and manage security and compliance tools and policies.**
- 4.1.1 Implement IAM features (for example, password policies, multi-factor authentication [MFA], roles, federated
  identity, resource policies, policy conditions).
- 4.1.2 Troubleshoot and audit access issues by using AWS tools (for example, CloudTrail, IAM Access Analyzer, IAM
  policy simulator).
- 4.1.3 Implement multi-account strategies securely (for example, AWS Organizations, service control policies, IAM
  Identity Center).
- 4.1.4 Implement remediation based on the results of AWS Trusted Advisor security checks.
- 4.1.5 Enforce compliance requirements and continuous monitoring (for example, Region and service selections, AWS
  Config conformance packs).

**Task 4.2: Implement strategies to protect data and infrastructure.**
- 4.2.1 Implement and enforce a data classification scheme.
- 4.2.2 Implement, configure, and troubleshoot encryption at rest (for example, AWS KMS).
- 4.2.3 Implement, configure, and troubleshoot encryption in transit (for example, AWS Certificate Manager [ACM]).
- 4.2.4 Securely store secrets by using AWS services.
- 4.2.5 Configure reports and remediate findings from AWS services (for example, AWS Security Hub, Amazon GuardDuty,
  AWS Config, Amazon Inspector, AWS Security Agent).

### Domain 5: Networking and Content Delivery (18%)

**Task 5.1: Implement and optimize networking features and connectivity.**
- 5.1.1 Configure a VPC (for example, subnets, route tables, network ACLs, security groups, NAT gateways, internet
  gateway, egress-only internet gateway).
- 5.1.2 Configure private networking connectivity (for example, VPC endpoints, AWS PrivateLink, VPC peering).
- 5.1.3 Audit AWS network protection services (for example, Route 53 Resolver DNS Firewall, AWS WAF, AWS Shield, AWS
  Network Firewall) in a single account.
- 5.1.4 Optimize the cost of network architectures.

**Task 5.2: Configure domains, DNS services, and content delivery.**
- 5.2.1 Configure DNS (for example, Route 53 Resolver).
- 5.2.2 Implement Route 53 routing policies, configurations, and query logging.
- 5.2.3 Configure content and service distribution (for example, CloudFront, AWS Global Accelerator).

**Task 5.3: Troubleshoot network connectivity issues.**
- 5.3.1 Troubleshoot VPC configurations (for example, subnets, route tables, network ACLs, security groups, transit
  gateways, NAT gateways).
- 5.3.2 Collect and interpret networking logs to troubleshoot issues (for example, VPC flow logs, ELB access logs,
  AWS WAF web ACL logs, CloudFront logs, container logs).
- 5.3.3 Identify and remediate CloudFront caching issues.
- 5.3.4 Identify and troubleshoot hybrid connectivity issues and private connectivity issues.
- 5.3.5 Configure and analyze CloudWatch network monitoring services.

## In-scope AWS services (non-exhaustive)

- **Analytics:** Amazon Athena, Amazon Data Firehose.
- **Application Integration:** Amazon EventBridge, Amazon SNS, Amazon SQS, AWS Step Functions.
- **Business Applications:** Amazon SES.
- **Cloud Financial Management:** AWS Cost and Usage Reports, AWS Cost Explorer, Savings Plans.
- **Compute:** Amazon EC2, Amazon EC2 Image Builder, AWS Lambda.
- **Containers:** Amazon ECR, Amazon ECS, Amazon EKS.
- **Database:** Amazon Aurora, Amazon Aurora Serverless v2, Amazon DynamoDB, Amazon DynamoDB Accelerator (DAX),
  Amazon ElastiCache, Amazon RDS, Amazon RDS Proxy.
- **Developer Tools:** AWS X-Ray, Kiro.
- **Machine Learning and AI:** Amazon Bedrock.
- **Management and Governance:** AWS Auto Scaling, AWS CDK, AWS CloudFormation, AWS CloudTrail, Amazon CloudWatch,
  AWS Compute Optimizer, AWS Config, AWS Control Tower, AWS DevOps Agent, AWS Health Dashboard, Amazon Managed
  Grafana, Amazon Managed Service for Prometheus, AWS Organizations, AWS Resource Access Manager (AWS RAM), AWS
  Service Catalog, service control policies (SCPs), AWS Systems Manager, AWS Trusted Advisor, Amazon VPC IP Address
  Manager (IPAM).
- **Migration and Transfer:** AWS DataSync.
- **Network and Content Delivery:** Amazon Application Recovery Controller, AWS Client VPN, Amazon CloudFront,
  Elastic IP addresses, AWS Global Accelerator, AWS PrivateLink, Amazon Route 53, Amazon Route 53 Resolver DNS
  Firewall, AWS Site-to-Site VPN, AWS Transit Gateway, Amazon VPC, VPC endpoints, VPC Flow Logs, VPC peering, VPC
  Reachability Analyzer.
- **Security, Identity, and Compliance:** AWS Certificate Manager (ACM), Amazon EC2 security groups, egress-only
  internet gateways, Elastic Load Balancing (ELB), Amazon GuardDuty, AWS IAM Access Analyzer, AWS IAM Identity
  Center, IAM, Amazon Inspector, internet gateways, AWS KMS, Amazon Macie, AWS Network Firewall, NAT gateways,
  network ACLs, AWS Secrets Manager, AWS Security Agent, AWS Security Hub, AWS Shield, AWS WAF.
- **Storage:** AWS Backup, Amazon EBS, Amazon EFS, Amazon FSx, Amazon S3, AWS Storage Gateway.

## Out-of-scope AWS services (non-exhaustive)

Analytics: AWS Clean Rooms, AWS Data Exchange, Amazon EMR, Amazon FinSpace, Amazon MSK. Application Integration:
Amazon AppFlow, Amazon MWAA, Amazon SWF. Blockchain: Amazon Managed Blockchain. Business Applications: AWS
AppFabric, Amazon Connect, AWS End User Messaging SMS, Amazon One Enterprise, Amazon Pinpoint, AWS Supply Chain,
Amazon WorkMail. Compute: Amazon Lightsail, AWS Nitro Enclaves, AWS Parallel Computing Service, AWS SimSpace
Weaver. Database: Amazon Neptune, Amazon Timestream. Developer Tools: AWS AppConfig, AWS App Studio. End User
Computing: Amazon WorkSpaces applications, Amazon WorkSpaces. Frontend Web and Mobile: AWS Device Farm, Amazon
Location Service. Machine Learning and AI: Amazon CodeGuru, Amazon Comprehend, AWS Deep Learning AMIs, AWS
HealthLake, AWS HealthOmics, Amazon Lex, Amazon Polly, Amazon Rekognition, Amazon Textract, Amazon Transcribe,
Amazon Translate. Migration and Transfer: AWS Application Discovery Service, AWS Application Migration Service, AWS
Migration Hub, AWS Transfer Family. Network and Content Delivery: AWS App Mesh, AWS Cloud WAN. Security, Identity,
and Compliance: AWS CloudHSM, AWS Payment Cryptography, Amazon Security Lake, AWS Signer. Storage: Amazon FSx for
OpenZFS.

## Changes from SOA-C02 (guide appendix)

| SOA-C02 | SOA-C03 |
|---|---|
| 1 Monitoring, Logging, and Remediation 20% | 1 Monitoring, Logging, Analysis, Remediation, and Performance Optimization 22% |
| 2 Reliability and Business Continuity 16% | 2 Reliability and Business Continuity 22% |
| 3 Deployment, Provisioning, and Automation 18% | 3 Deployment, Provisioning, and Automation 22% |
| 4 Security and Compliance 16% | 4 Security and Compliance 16% |
| 5 Networking and Content Delivery 18% | 5 Networking and Content Delivery 18% |
| 6 Cost and Performance Optimization 12% | (moved into Task 1.3) |

Added: the CloudWatch agent on EC2, ECS and EKS (1.1); CloudFormation and the AWS CDK (3.1); enforcing compliance by
Region and service selection (4.1); CloudWatch network monitoring services (5.3). Removed: S3 static website
hosting (5.2). Moved: VPNs from 4.2 to 5.1; C02 Tasks 6.1 and 6.2 into 1.3.

Version 1.1 (1 Jun 2026) and 1.2 (29 Oct 2026) changes: monitoring for serverless, compute and AI workloads (1.1.1);
Kiro and AWS DevOps Agent in remediation (1.2.1) and AWS DevOps Agent and EventBridge in event-driven automation
(3.2.2); Amazon S3 Files among shared storage options (1.3.4); DR strategies named (2.3.4); AWS Organizations, SCPs
and IAM Identity Center named (4.1.3); AWS Config conformance packs and continuous monitoring (4.1.5); AWS Security
Agent (4.2.5); VPC endpoints, PrivateLink and VPC peering named (5.1.2). Added to in-scope services: Amazon Bedrock,
AWS DevOps Agent, AWS Health Dashboard, Kiro, AWS Security Agent. (AWS User Notifications was dropped from the 1.2.1
examples.)
