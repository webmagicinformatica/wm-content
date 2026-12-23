# AWS Certified DevOps Engineer - Professional (DOP-C02): exam guide

Source: AWS, "AWS Certified DevOps Engineer - Professional (DOP-C02)" exam guide
(docs.aws.amazon.com/aws-certification/latest/devops-engineer-professional-02/, read 23 Dec 2026) and the certification
page aws.amazon.com/certification/certified-devops-engineer-professional (read 23 Dec 2026). DOP-C02 is the current
version; no successor or retirement date is announced (only the Korean-language version is retired after 31 Dec 2026).
The domain names, weights, task statements, knowledge and skills below are transcribed from the guide. Exam facts change,
so lessons must tell learners to check them on the official page.

**Exam facts (23 Dec 2026):** Professional level. 75 questions: 65 scored and 10 unscored (not identified). Question
types: multiple choice (one correct of four) and multiple response (two or more correct of five or more). 180 minutes.
Scaled score 100 to 1,000, pass mark **750**; compensatory scoring (no per-domain pass); unanswered questions are wrong
and there is no penalty for guessing. US$300 (see AWS's exam pricing page for local currency). Pearson VUE test centre or
online proctored. Valid for 3 years.

**Who it is for:** individuals who perform a DevOps engineer role; 2 or more years of experience provisioning, operating
and managing AWS environments, with experience of the software development lifecycle and programming and/or scripting.
The exam validates technical expertise in provisioning, operating and managing distributed systems and services on AWS,
and the ability to: implement and manage continuous delivery systems and methodologies on AWS; implement and automate
security controls, governance processes and compliance validation; define and deploy monitoring, metrics and logging
systems on AWS; implement systems that are highly available, scalable and self-healing on AWS; design, manage and
maintain tools to automate operational processes.

**Recommended general IT knowledge:** building highly automated infrastructure; administering operating systems; modern
development and operations processes and methodologies. **Recommended AWS knowledge:** securing AWS infrastructure.

**Out of scope for the candidate:** advanced networking knowledge (advanced routing algorithms, failover techniques);
deep-level security recommendations to developers; designing, querying and optimizing the performance of databases;
developing full-stack application code.

## Domains and weights

| Tag | Domain | Weight |
|---|---|---|
| D1 | SDLC Automation | 22% |
| D2 | Configuration Management and IaC | 17% |
| D3 | Resilient Cloud Solutions | 15% |
| D4 | Monitoring and Logging | 15% |
| D5 | Incident and Event Response | 14% |
| D6 | Security and Compliance | 17% |

## Domain 1: SDLC Automation (22%)

**Task 1.1: Implement CI/CD pipelines.** Knowledge of: software development lifecycle (SDLC) concepts, phases and models;
pipeline deployment patterns for single- and multi-account environments. Skills in: configuring code, image and
artifact repositories; using version control to integrate pipelines with application environments; setting up build
processes (for example, AWS CodeBuild); managing build and deployment secrets (for example, AWS Secrets Manager, AWS
Systems Manager Parameter Store); determining appropriate deployment strategies (for example, AWS CodeDeploy).

**Task 1.2: Integrate automated testing into CI/CD pipelines.** Knowledge of: different types of tests (unit,
integration, acceptance, user interface tests, security scans); reasonable use of different types of tests at different
stages of the CI/CD pipeline. Skills in: running builds or tests when generating pull requests or code merges (for
example, CodeBuild); running load/stress tests, performance benchmarking and application testing at scale; measuring
application health based on application exit codes; automating unit tests and code coverage; invoking AWS services in a
pipeline for testing.

**Task 1.3: Build and manage artifacts.** Knowledge of: artifact use cases and secure management; methods to create and
generate artifacts; artifact lifecycle considerations. Skills in: creating and configuring artifact repositories (for
example, AWS CodeArtifact, Amazon S3, Amazon ECR); configuring build tools for generating artifacts (for example,
CodeBuild, AWS Lambda); automating Amazon EC2 instance and container image build processes (for example, EC2 Image
Builder).

**Task 1.4: Implement deployment strategies for instance, container and serverless environments.** Knowledge of:
deployment methodologies for various platforms (Amazon EC2, Amazon ECS, Amazon EKS, Lambda); application storage patterns
(Amazon EFS, Amazon S3, Amazon EBS); mutable deployment patterns in contrast to immutable deployment patterns; tools and
services available for distributing code (CodeDeploy, Image Builder). Skills in: configuring security permissions to
allow access to artifact repositories (IAM, CodeArtifact); configuring deployment agents (CodeDeploy agent);
troubleshooting deployment issues; using different deployment methods (blue/green, canary).

## Domain 2: Configuration Management and IaC (17%)

**Task 2.1: Define cloud infrastructure and reusable components to provision and manage systems throughout their
lifecycle.** Knowledge of: infrastructure as code (IaC) options and tools for AWS; change management processes for
IaC-based platforms; configuration management services and strategies. Skills in: composing and deploying IaC templates
(AWS SAM, AWS CloudFormation, AWS CDK); applying CloudFormation stack sets across multiple accounts and AWS Regions;
determining optimal configuration management services (AWS OpsWorks, AWS Systems Manager, AWS Config, AWS AppConfig);
implementing infrastructure patterns, governance controls and security standards into reusable IaC templates (AWS
Service Catalog, CloudFormation modules, AWS CDK).

**Task 2.2: Deploy automation to create, onboard and secure AWS accounts in a multi-account or multi-Region
environment.** Knowledge of: AWS account structures, best practices and related AWS services. Skills in: standardizing
and automating account provisioning and configuration; creating, consolidating and centrally managing accounts (AWS
Organizations, AWS Control Tower); applying IAM solutions for multi-account and complex organization structures (SCPs,
assuming roles); implementing and developing governance and security controls at scale (AWS Config, AWS Control Tower,
AWS Security Hub, Amazon Detective, Amazon GuardDuty, Service Catalog, SCPs).

**Task 2.3: Design and build automated solutions for complex tasks and large-scale environments.** Knowledge of: AWS
services and solutions to automate tasks and processes; methods and strategies to interact with the AWS
software-defined infrastructure. Skills in: automating system inventory, configuration and patch management (Systems
Manager, AWS Config); developing AWS Lambda function automations for complex scenarios (AWS SDKs, Lambda, AWS Step
Functions); automating the configuration of software applications to the desired state (OpsWorks, Systems Manager State
Manager); maintaining software compliance (Systems Manager).

## Domain 3: Resilient Cloud Solutions (15%)

**Task 3.1: Implement highly available solutions to meet resilience and business requirements.** Knowledge of: Multi-AZ
and multi-Region deployments (compute layer, data layer); SLAs; replication and failover methods for stateful services;
techniques to achieve high availability (Multi-AZ, multi-Region). Skills in: translating business requirements into
technical resiliency needs; identifying and remediating single points of failure in existing workloads; enabling
cross-Region solutions where available (Amazon DynamoDB, Amazon RDS, Amazon Route 53, Amazon S3, Amazon CloudFront);
configuring load balancing to support cross-AZ services; configuring applications and related services to support
multiple Availability Zones and AWS Regions while minimizing downtime.

**Task 3.2: Implement solutions that are scalable to meet business requirements.** Knowledge of: appropriate metrics for
scaling services; loosely coupled and distributed architectures; serverless architectures; container platforms. Skills
in: identifying and remediating scaling issues; identifying and implementing appropriate auto scaling, load balancing and
caching solutions; deploying container-based applications (Amazon ECS, Amazon EKS); deploying workloads in multiple
Regions for global scalability; configuring serverless applications (Amazon API Gateway, AWS Lambda, AWS Fargate).

**Task 3.3: Implement automated recovery processes to meet RTO and RPO requirements.** Knowledge of: disaster recovery
concepts (RTO, RPO); AWS Backup and recovery strategies (pilot light, warm standby); recovery procedures. Skills in:
testing failover of Multi-AZ and multi-Region workloads (Amazon RDS, Amazon Aurora, Route 53, CloudFront); identifying and
implementing appropriate cross-Region backup and recovery strategies (AWS Backup, Amazon S3, AWS Systems Manager);
configuring a load balancer to recover from backend failure.

## Domain 4: Monitoring and Logging (15%)

**Task 4.1: Configure the collection, aggregation and storage of logs and metrics.** Knowledge of: how to monitor
applications and infrastructure; Amazon CloudWatch metrics (namespaces, metrics, dimensions and resolution); real-time
log ingestion; encryption options for at-rest and in-transit logs and metrics (client-side and server-side, AWS KMS);
security configurations (IAM roles and permissions to allow for log collection). Skills in: securely storing and
managing logs; creating CloudWatch metrics from log events by using metric filters; creating CloudWatch metric streams
(Amazon S3 or Amazon Kinesis Data Firehose options); collecting custom metrics (using the CloudWatch agent); managing
log storage lifecycles (Amazon S3 lifecycles, CloudWatch log group retention); processing log data by using CloudWatch
log subscriptions (Amazon Kinesis, AWS Lambda, Amazon OpenSearch Service); searching log data by using filter and
pattern syntax or Amazon CloudWatch Logs Insights; configuring encryption of log data (AWS KMS).

**Task 4.2: Audit, monitor and analyze logs and metrics to detect issues.** Knowledge of: anomaly detection alarms
(CloudWatch anomaly detection); common CloudWatch metrics and logs (CPU utilization with Amazon EC2, queue length with
Amazon RDS, 5xx errors with an Application Load Balancer); Amazon Inspector and common assessment templates; AWS Config
rules; AWS CloudTrail log events. Skills in: building CloudWatch dashboards and Amazon Quick Sight visualizations;
associating CloudWatch alarms with CloudWatch metrics (standard and custom); configuring AWS X-Ray for different services
(containers, Amazon API Gateway, Lambda); analyzing real-time log streams (Amazon Kinesis Data Streams); analyzing logs
with AWS services (Amazon Athena, CloudWatch Logs Insights).

**Task 4.3: Automate monitoring and event management of complex environments.** Knowledge of: event-driven,
asynchronous design patterns (S3 Event Notifications or Amazon EventBridge events to Amazon SNS or Lambda); capabilities
of auto scaling for a variety of AWS services (EC2 Auto Scaling groups, RDS storage auto scaling, Amazon DynamoDB, Amazon
ECS capacity provider, Amazon EKS autoscalers); alert notification and action capabilities (CloudWatch alarms to Amazon
SNS, Lambda, EC2 automatic recovery); health check capabilities in AWS services (ALB target groups, Amazon Route 53).
Skills in: configuring solutions for auto scaling (DynamoDB, EC2 Auto Scaling groups, RDS storage auto scaling, ECS
capacity provider); creating CloudWatch custom metrics and metric filters, alarms and notifications (Amazon SNS,
Lambda); configuring S3 events to process log files (by using Lambda) and deliver log files to another destination
(OpenSearch Service, CloudWatch Logs); configuring EventBridge to send notifications based on a particular event pattern;
installing and configuring agents on EC2 instances (AWS Systems Manager Agent, CloudWatch agent); configuring AWS Config
rules to remediate issues; configuring health checks (Route 53, ALB).

## Domain 5: Incident and Event Response (14%)

**Task 5.1: Manage event sources to process, notify and take action in response to events.** Knowledge of: AWS services
that generate, capture and process events (AWS Health, Amazon EventBridge, AWS CloudTrail); event-driven architectures
(fan out, event streaming, queuing). Skills in: integrating AWS event sources (AWS Health, EventBridge, CloudTrail);
building event processing workflows (Amazon SQS, Amazon Kinesis, Amazon SNS, AWS Lambda, AWS Step Functions).

**Task 5.2: Implement configuration changes in response to events.** Knowledge of: fleet management services (AWS
Systems Manager, AWS Auto Scaling); configuration management services (AWS Config). Skills in: applying configuration
changes to systems; modifying infrastructure configurations in response to events; remediating a non-desired system
state.

**Task 5.3: Troubleshoot system and application failures.** Knowledge of: AWS metrics and logging services (Amazon
CloudWatch, AWS X-Ray); AWS service health services (AWS Health, CloudWatch, Systems Manager OpsCenter); root cause
analysis. Skills in: analyzing failed deployments (AWS CodePipeline, AWS CodeBuild, AWS CodeDeploy, AWS CloudFormation,
CloudWatch synthetic monitoring); analyzing incidents regarding failed processes (auto scaling, Amazon ECS, Amazon EKS).

## Domain 6: Security and Compliance (17%)

**Task 6.1: Implement techniques for identity and access management at scale.** Knowledge of: appropriate usage of
different IAM entities for human and machine access (users, groups, roles, identity providers, identity-based policies,
resource-based policies, session policies); identity federation techniques (IAM identity providers and AWS IAM Identity
Center); permission management delegation by using IAM permissions boundaries; organizational SCPs. Skills in:
designing policies to enforce least privilege access; implementing role-based and attribute-based access control
patterns; automating credential rotation for machine identities (AWS Secrets Manager); managing permissions to control
access to human and machine identities (enabling MFA, AWS STS, IAM profiles).

**Task 6.2: Apply automation for security controls and data protection.** Knowledge of: network security components
(security groups, network ACLs, routing, AWS Network Firewall, AWS WAF, AWS Shield); certificates and public key
infrastructure (PKI); data management (data classification, encryption, key management, access controls). Skills in:
automating the application of security controls in multi-account and multi-Region environments (AWS Security Hub, AWS
Organizations, AWS Control Tower, AWS Systems Manager); combining security controls to apply defense in depth (AWS
Certificate Manager, AWS WAF, AWS Config, AWS Config rules, Security Hub, Amazon GuardDuty, security groups, network
ACLs, Amazon Detective, Network Firewall); automating the discovery of sensitive data at scale (Amazon Macie); encrypting
data in transit and data at rest (AWS KMS, AWS CloudHSM, ACM).

**Task 6.3: Implement security monitoring and auditing solutions.** Knowledge of: security auditing services and
features (AWS CloudTrail, AWS Config, VPC Flow Logs, AWS CloudFormation drift detection); AWS services for identifying
security vulnerabilities and events (GuardDuty, Amazon Inspector, IAM Access Analyzer, AWS Config); common cloud security
threats (insecure web traffic, exposed AWS access keys, S3 buckets with public access enabled or encryption disabled).
Skills in: implementing robust security auditing; configuring alerting based on unexpected or anomalous security events;
configuring service and application logging (CloudTrail, Amazon CloudWatch Logs); analyzing logs, metrics and security
findings.

## Current state to teach (checked 23 Dec 2026)

The guide is from 2023 and still names some products that have since changed. Teach the current state and mention the
old name once so learners recognise it in a question:

- **AWS OpsWorks** (Chef/Puppet stacks) reached end of life on 26 May 2024. Use Systems Manager (State Manager, Run
  Command with Ansible playbooks, Automation) and AWS Config instead; an exam answer naming OpsWorks is legacy.
- **AWS Systems Manager Incident Manager** closed to new customers on 7 Nov 2025 (existing accounts keep it). AWS points
  to Systems Manager OpsCenter and partner paging tools; CloudWatch investigations help with root cause analysis.
- **Amazon CodeGuru Security** was discontinued on 20 Nov 2025 (Amazon Inspector code security and Amazon Q Developer
  scan code instead). Amazon Q Developer IDE plugins reach end of support on 30 Apr 2027 (Kiro).
- **AWS CodeCommit** is generally available again (since 24 Nov 2025) after a period closed to new customers; most
  teams connect GitHub, GitLab or Bitbucket through **AWS CodeConnections** (formerly CodeStar Connections).
- **Amazon ECS** has built-in blue/green (July 2025) and linear and canary (October 2025) deployments, without CodeDeploy.
- **AWS X-Ray SDKs and daemon** are in maintenance (end of support 25 Feb 2027); instrument with OpenTelemetry (ADOT).
- **Amazon Kinesis Data Firehose** is now **Amazon Data Firehose**; **Amazon QuickSight** is **Amazon Quick Sight**
  (part of Amazon Quick Suite); **AWS CodeStar Connections** is **AWS CodeConnections**.
- **Amazon Inspector** "assessment templates" belong to Inspector Classic (retired); current Inspector scans EC2,
  Amazon ECR images, Lambda functions and code repositories continuously, with no templates.
