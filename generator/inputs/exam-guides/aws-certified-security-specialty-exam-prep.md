# AWS Certified Security - Specialty (SCS-C03): exam guide

Source: AWS, "AWS Certified Security - Specialty (SCS-C03) Exam Guide"
(docs.aws.amazon.com/aws-certification/latest/security-specialty-03/security-specialty-03.html and its domain, in-scope
services, out-of-scope services, technologies and concepts, appendix and revisions pages), and the certification page
aws.amazon.com/certification/certified-security-specialty. Read on 22 Dec 2026; the revisions page lists version 1.0
(26 Mar 2026). SCS-C03 replaced SCS-C02 on 2 Dec 2025. The domain names, weights, task statements, skills and service
lists below are transcribed from the guide. The exam facts come from the guide and the certification page and change,
so lessons must tell learners to check them there. AWS publishes guide updates about one month before they reach the
exam.

**Exam facts (22 Dec 2026):** Specialty level. 65 questions: 50 scored and 15 unscored (the unscored ones are not
identified). Question types in the guide: multiple choice (one correct of four), multiple response (two or more
correct of five or more), ordering (3-5 responses placed in order) and matching (3-7 prompts); the certification
page says "multiple choice or multiple response". 170 minutes. Scaled score 100 to 1,000, pass mark **750**; scoring
is compensatory (no per-domain pass needed); unanswered questions count as wrong and there is no penalty for
guessing. US$300 (see AWS's exam pricing page for local currency; 50% off with a voucher from an earlier AWS
certification). Pearson VUE test centre or online proctored. English, Japanese, Korean, Portuguese (Brazil),
Simplified Chinese and Spanish (Latin America) (the last three retire after 31 Dec 2026). Valid for 3 years;
recertify by passing the latest version.

**Who it is for:** individuals who have a responsibility to secure cloud solutions; the equivalent of 3-5 years of
experience securing cloud solutions (the certification page: five years of IT security experience and two or more
years of hands-on experience securing AWS workloads). The exam also validates that a candidate can: apply
specialized data classifications and AWS data protection mechanisms; implement data-encryption methods and AWS
encryption mechanisms; implement AWS mechanisms to follow secure internet protocols; use AWS security services and
features to ensure secure production environments; make decisions that account for tradeoffs between cost,
security, and deployment complexity; understand security operations and risks.

**Recommended AWS knowledge:** the shared responsibility model and its application; managing identity at scale;
multi-account governance; managing software supply chain risks; security incident prevention and response
strategies; vulnerability management in the cloud; developing firewall rules at scale for layers 3-7; incident root
cause analysis; experience responding to an audit; logging and monitoring strategies; data encryption at rest and in
transit; disaster recovery controls, including backup strategies.

**Out of scope for the candidate:** design cryptographic algorithms; analyze traffic on the packet level; architect
overall cloud deployments; manage end-user compute resources; train machine learning models.

**Changes from SCS-C02 (appendix):** Detection and Incident Response are now separate domains (C02 had "Threat
Detection and Incident Response" 14% and "Security Logging and Monitoring" 18%); IAM rose from 16% to 20%;
Infrastructure Security fell from 20% to 18%; Domain 6 renamed to "Security Foundations and Governance". Added:
validating findings to assess scope (2.2.3), OCSF ingestion and third-party WAF rules (3.1.4), GenAI guardrails and
the OWASP Top 10 for LLM Applications (3.2.7), inter-resource encryption in transit (5.1.3), imported vs AWS-generated
key material (5.3.3), masking sensitive data (5.3.4), keys and certificates across Regions (5.3.5). Removed: ASFF,
host-based firewalls, VPC Reachability Analyzer, fundamental TCP/IP concepts, policy element basics (Principal,
Action, Resource, Condition), TLS concepts, private and public VIFs, S3 static website hosting.

## Domain 1: Detection (16% of scored content)


1.1: Design and implement monitoring and alerting solutions for an AWS account or organization
- 1.1.1 Analyze workloads to determine monitoring requirements.
- 1.1.2 Design and implement workload monitoring strategies (for example, by configuring resource health checks).
- 1.1.3 Aggregate security and monitoring events.
- 1.1.4 Create metrics, alerts, and dashboards to detect anomalous data and events (for example, Amazon GuardDuty, Amazon Security Lake, AWS Security Hub, Amazon Macie).
- 1.1.5 Create and manage automations to perform regular assessments and investigations (for example, by deploying AWS Config conformance packs, Security Hub, AWS Systems Manager State Manager).

1.2: Design and implement logging solutions
- 1.2.1 Identify sources for log ingestion and storage based on requirements.
- 1.2.2 Configure logging for AWS services and applications (for example, by configuring an AWS CloudTrail trail for an organization, by creating a dedicated Amazon CloudWatch logging account, by configuring the Amazon CloudWatch Logs agent).
- 1.2.3 Implement log storage and log data lakes (for example, Security Lake) and integrate with third-party security tools.
- 1.2.4 Use AWS services to analyze logs (for example, CloudWatch Logs Insights, Amazon Athena, Security Hub findings).
- 1.2.5 Use AWS services to normalize, parse, and correlate logs (for example, Amazon OpenSearch Service, AWS Lambda, Amazon Managed Grafana).
- 1.2.6 Determine and configure appropriate log sources based on network design, threats, and attacks (for example, VPC Flow Logs, transit gateway flow logs, Amazon Route 53 Resolver logs).

1.3: Troubleshoot security monitoring, logging, and alerting solutions
- 1.3.1 Analyze the functionality, permissions, and configuration of resources (for example, Lambda function logging, Amazon API Gateway logging, health checks, Amazon CloudFront logging).
- 1.3.2 Remediate misconfiguration of resources (for example, by troubleshooting CloudWatch Agent configurations, troubleshooting missing logs).

## Domain 2: Incident Response (14% of scored content)


2.1: Design and test an incident response plan
- 2.1.1 Design and implement response plans and runbooks to respond to security incidents (for example, Systems Manager OpsCenter, Amazon SageMaker AI notebooks).
- 2.1.2 Use AWS service features and capabilities to configure services to be prepared for incidents (for example, by provisioning access, deploying security tools, minimizing the blast radius, configuring AWS Shield Advanced protections).
- 2.1.3 Recommend procedures to test and validate the effectiveness of an incident response plan (for example, AWS Fault Injection Service, AWS Resilience Hub).
- 2.1.4 Use AWS services to automatically remediate incidents (for example, Systems Manager, Automated Forensics Orchestrator for Amazon EC2, AWS Step Functions, Amazon Application Recovery Controller, Lambda functions).

2.2: Respond to security events
- 2.2.1 Capture and store relevant system and application logs as forensic artifacts.
- 2.2.2 Search and correlate logs for security events across applications and AWS services.
- 2.2.3 Validate findings from AWS security services to assess the scope and impact of an event.
- 2.2.4 Respond to affected resources by containing and eradicating threats, and recover resources (for example, by implementing network containment controls, restoring backups).
- 2.2.5 Describe methods to conduct root cause analysis (for example, Amazon Detective).

## Domain 3: Infrastructure Security (18% of scored content)


3.1: Design, implement, and troubleshoot security controls for network edge services
- 3.1.1 Define and select edge security strategies based on anticipated threats and attacks.
- 3.1.2 Implement appropriate network edge protection (for example, CloudFront headers, AWS WAF, AWS IoT policies, protecting against OWASP Top 10 threats, Amazon S3 cross-origin resource sharing [CORS], Shield Advanced).
- 3.1.3 Design and implement AWS edge controls and rules based on requirements (for example, geography, geolocation, rate limiting, client fingerprinting).
- 3.1.4 Configure integrations with AWS edge services and third-party services (for example, by ingesting data in Open Cybersecurity Schema Framework [OCSF] format, by using third-party WAF rules).

3.2: Design, implement, and troubleshoot security controls for compute workloads
- 3.2.1 Design and implement hardened Amazon EC2 AMIs and container images to secure compute workloads and embed security controls (for example, Systems Manager, EC2 Image Builder).
- 3.2.2 Apply instance profiles, service roles, and execution roles appropriately to authorize compute workloads.
- 3.2.3 Scan compute resources for known vulnerabilities (for example, scan container images and Lambda functions by using Amazon Inspector, monitor compute runtimes by using GuardDuty).
- 3.2.4 Deploy patches across compute resources to maintain secure and compliant environments by automating update processes and by integrating continuous validation (for example, Systems Manager Patch Manager, Amazon Inspector).
- 3.2.5 Configure secure administrative access to compute resources (for example, Systems Manager Session Manager, EC2 Instance Connect).
- 3.2.6 Configure security tools to discover and remediate vulnerabilities within a pipeline (for example, Amazon Q Developer, Amazon CodeGuru Security).
- 3.2.7 Implement protections and guardrails for generative AI applications (for example, by applying GenAI OWASP Top 10 for LLM Applications protections).

3.3: Design and troubleshoot network security controls
- 3.3.1 Design and troubleshoot appropriate network controls to permit or prevent network traffic as required (for example, security groups, network ACLs, AWS Network Firewall).
- 3.3.2 Design secure connectivity between hybrid and multi-cloud networks (for example, AWS Site-to-Site VPN, AWS Direct Connect, MAC Security [MACsec]).
- 3.3.3 Determine and configure security workload requirements for communication between hybrid environments and AWS (for example, by using AWS Verified Access).
- 3.3.4 Design network segmentation based on security requirements (for example, north/south and east/west traffic protections, isolated subnets).
- 3.3.5 Identify unnecessary network access (for example, AWS Verified Access, Network Access Analyzer, Amazon Inspector network reachability findings).

## Domain 4: Identity and Access Management (20% of scored content)


4.1: Design, implement, and troubleshoot authentication strategies
- 4.1.1 Design and establish identity solutions for human, application, and system authentication (for example, AWS IAM Identity Center, Amazon Cognito, multi-factor authentication [MFA], identity provider [IdP] integration).
- 4.1.2 Configure mechanisms to issue temporary credentials (for example, AWS STS, Amazon S3 presigned URLs).
- 4.1.3 Troubleshooting authentication issues (for example, CloudTrail, Amazon Cognito, IAM Identity Center permission sets, AWS Directory Service).

4.2: Design, implement, and troubleshoot authorization strategies
- 4.2.1 Design and evaluate authorization controls for human, application, and system access (for example, Amazon Verified Permissions, IAM paths, IAM Roles Anywhere, resource policies for cross-account access, IAM role trust policies).
- 4.2.2 Design attribute-based access control (ABAC) and role-based access control (RBAC) strategies (for example, by configuring resource access based on tags or attributes).
- 4.2.3 Design, interpret, and implement IAM policies by following the principle of least privilege (for example, permission boundaries, session policies).
- 4.2.4 Analyze authorization failures to determine causes or effects (for example, IAM Policy Simulator, IAM Access Analyzer).
- 4.2.5 Investigate and correct unintended permissions, authorizations, or privileges granted to a resource, service, or entity (for example, IAM Access Analyzer).

## Domain 5: Data Protection (18% of scored content)


5.1: Design and implement controls for data in transit
- 5.1.1 Design and configure mechanisms to require encryption when connecting to connect to resources (for example, by configuring Elastic Load Balancing [ELB] security policies, by enforcing TLS configurations).
- 5.1.2 Design and configure mechanisms for secure and private access to resources (for example, AWS PrivateLink, VPC endpoints, AWS Client VPN, AWS Verified Access).
- 5.1.3 Design and configure inter-resource encryption in transit (for example, inter-node encryption configurations for Amazon EMR, Amazon EKS, SageMaker AI, Nitro encryption).

5.2: Design and implement controls for data at rest
- 5.2.1 Design, implement, and configure data encryption at rest based on specific requirements (for example, by selecting the appropriate encryption key service such as AWS CloudHSM or AWS KMS or by selecting the appropriate encryption type such as client-side encryption or server-side encryption).
- 5.2.2 Design and configure mechanisms to protect data integrity (for example, S3 Object Lock, S3 Glacier Vault Lock, versioning, digital code signing, file validation).
- 5.2.3 Design automatic lifecycle management and retention solutions for data (for example, S3 Lifecycle policies, S3 Object Lock, Amazon EFS Lifecycle policies, Amazon FSx for Lustre backup policies).
- 5.2.4 Design and configure secure data replication and backup solutions (for example, Amazon Data Lifecycle Manager, AWS Backup, ransomware protection, AWS DataSync).

5.3: Design and implement controls to protect confidential data, credentials, secrets, and cryptographic key materials
- 5.3.1 Design management and rotation of credentials and secrets (for example, AWS Secrets Manager).
- 5.3.2 Manage and use imported key material (for example, by managing and rotating imported key material, by managing and configuring external key stores).
- 5.3.3 Describe the differences between imported key material and AWS generated key material.
- 5.3.4 Mask sensitive data (for example, CloudWatch Logs data protection policies, Amazon SNS message data protection).
- 5.3.5 Create and manage encryption keys and certificates across a single AWS Region or multiple Regions (for example, AWS KMS customer managed AWS KMS keys, AWS Private Certificate Authority).

## Domain 6: Security Foundations and Governance (14% of scored content)


6.1: Develop a strategy to centrally deploy and manage AWS accounts
- 6.1.1 Deploy and configure organizations by using AWS Organizations.
- 6.1.2 Implement and manage AWS Control Tower in new and existing environments, and deploy optional and custom controls.
- 6.1.3 Implement organization policies to manage permissions (for example, SCPs, RCPs, AI service opt-out policies, declarative policies).
- 6.1.4 Centrally manage security services (for example, delegated administrator accounts).
- 6.1.5 Manage AWS account root user credentials (for example, by centralizing root access for member accounts, managing MFA, designing break-glass procedures).

6.2: Implement a secure and consistent deployment strategy for cloud resources
- 6.2.1 Use infrastructure as code (IaC) to deploy cloud resources consistently and securely across accounts (for example, CloudFormation stack sets, third-party IaC tools, CloudFormation Guard, cfn-lint).
- 6.2.2 Use tags to organize AWS resources into groups for management (for example, by grouping by department, cost center, environment).
- 6.2.3 Deploy and enforce policies and configurations from a central source (for example, AWS Firewall Manager).
- 6.2.4 Securely share resources across AWS accounts (for example, AWS Service Catalog, AWS Resource Access Manager [AWS RAM]).

6.3: Evaluate the compliance of AWS resources
- 6.3.1 Create or enable rules to detect and remediate noncompliant AWS resources and to send notifications (for example, by using AWS Config to aggregate alerts and remediate non-compliant resources, Security Hub).
- 6.3.2 Use AWS audit services to collect and organize evidence (for example, AWS Audit Manager, AWS Artifact).
- 6.3.3 Use AWS services to evaluate architecture for compliance with AWS security best practices (for example, AWS Well-Architected Framework tool).

## In-scope AWS services (non-exhaustive)

Security affects all AWS services: many services are out of scope as a whole while their security aspects are in
scope (for example, the steps to set up S3 replication are out of scope, an S3 bucket policy is in scope).

### Analytics
* Amazon Athena
* Amazon OpenSearch Service
### Application Integration
* Amazon SNS
* AWS Step Functions
### Compute
* Amazon API Gateway
* Amazon EC2 (including EC2 Image Builder, EC2 Instance Connect)
* Amazon EKS
* Amazon EMR
* AWS Lambda
* Amazon Data Lifecycle Manager
### Developer Tools
* AWS Fault Injection Service
### Internet of Things
* AWS IoT Core
### Machine Learning
* Amazon Bedrock
* Amazon CodeGuru Security
* Amazon Q Business
* Amazon Q Developer
* Amazon SageMaker AI
### Management and Governance
* AWS CloudFormation
* AWS CloudTrail
* AWS CloudTrail Lake
* Amazon CloudWatch
* AWS Config
* AWS Control Tower
* Amazon Managed Grafana
* AWS Organizations
* AWS Resilience Hub
* AWS Resource Access Manager (AWS RAM)
* AWS Service Catalog
* AWS Systems Manager
* AWS Trusted Advisor
* AWS User Notifications
* AWS Well-Architected Tool
### Networking and Content Delivery
* Amazon Application Recovery Controller
* Amazon VPC
  + Network Access Analyzer
  + Network ACLs
  + Security groups
  + VPC endpoints
  + AWS Site-to-Site VPN
  + Flow Logs
  + VPC Endpoints
  + AWS Verified Access
* AWS Client VPN
* Amazon CloudFront
* Amazon Verified Permissions
* Amazon Route 53 (including Route 53 Resolver DNS Firewall)
* AWS Direct Connect
* Elastic Load Balancing (ELB)
* Network Access Analyzer
* AWS Transit Gateway
### Security, Identity, and Compliance
* AWS Artifact
* AWS Audit Manager
* AWS Certificate Manager (ACM)
* AWS CloudHSM
* Amazon Cognito
* Amazon Detective
* AWS Directory Service
* AWS Firewall Manager
* Automated Forensics Orchestrator for Amazon EC2
* Amazon GuardDuty
* IAM
* AWS IAM Identity Center
* Amazon Inspector
* AWS KMS
* Amazon Macie
* AWS Network Firewall
* AWS Private Certificate Authority
* AWS Secrets Manager
* AWS Security Hub
* Amazon Security Lake
* AWS Shield
* AWS Shield Advanced
* AWS STS
* AWS WAF
### Storage and Data Management
* Amazon S3
* AWS Backup
* AWS DataSync
* Amazon EFS (including EFS Lifecycle policies)
* Amazon FSx for Lustre

## Out-of-scope AWS services (non-exhaustive)

Amazon Managed Workflows for Apache Airflow (Amazon MWAA); AWS Payment Cryptography.

## Technologies and concepts

AWS CLI; AWS SDKs; AWS Management Console; secure remote access; certificate management; infrastructure as code (IaC).
