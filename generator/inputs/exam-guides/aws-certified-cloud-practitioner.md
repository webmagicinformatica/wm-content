# AWS Certified Cloud Practitioner (CLF-C02): exam guide

Source: AWS, "AWS Certified Cloud Practitioner (CLF-C02) Exam Guide"
(docs.aws.amazon.com/aws-certification/latest/cloud-practitioner-02/cloud-practitioner-02.html and its domain,
technologies and concepts, in-scope services, out-of-scope services and revisions pages), and the certification page
aws.amazon.com/certification/certified-cloud-practitioner. Read on 23 Dec 2026; the revisions page lists versions 1.0
(24 Jun 2026), 1.1 (28 Aug 2026), 1.2 (24 Sep 2026) and 1.3 (29 Oct 2026). CLF-C02 is the current exam code (no
successor announced on 23 Dec 2026). The domain names, weights, task statements and service lists below are
transcribed from the guide. The exam facts come from the guide and the certification page and change, so lessons must
tell learners to check them there. AWS publishes guide updates about one month before they reach the exam.

**Exam facts (23 Dec 2026):** foundational level. 65 questions: 50 scored and 15 unscored (the unscored ones are not
identified). Question types: multiple choice (one correct answer of four) and multiple response (two or more correct
answers of five or more). 90 minutes. Scaled score 100 to 1,000, pass mark 700; scoring is compensatory (no
per-domain pass needed); unanswered questions count as wrong and there is no penalty for guessing. US$100 (see AWS's
exam pricing page for local currency). Pearson VUE test centre or online proctored. The certification page notes that
the Italian and German versions are retired after 31 December 2026. Valid for 3 years.

**Who it is for:** individuals who can demonstrate overall knowledge of the AWS Cloud, independent of a specific job
role: up to 6 months of exposure to AWS Cloud design, implementation and/or operations; early in an AWS Cloud career,
or working with people in AWS Cloud roles. Recommended knowledge: AWS Cloud concepts, security and compliance in the
AWS Cloud, core AWS services, economics of the AWS Cloud.

**The exam validates that a candidate can:** explain the value of the AWS Cloud; understand and explain the AWS
shared responsibility model; understand the AWS Well-Architected Framework; understand security best practices;
understand AWS Cloud costs, economics and billing practices; describe and position the core AWS services, including
compute, network, database and storage services; identify AWS services for common use cases.

**Out of scope for the candidate:** coding; designing cloud architecture; troubleshooting; implementation; load and
performance testing.

## Domains and weights (of scored content)

| Tag | Domain | Weight |
|---|---|---|
| D1 | Cloud Concepts | 24% |
| D2 | Security and Compliance | 30% |
| D3 | Cloud Technology and Services | 34% |
| D4 | Billing, Pricing, and Support | 12% |

## Domain 1: Cloud Concepts (24%)

### Task 1.1: Define the benefits of the AWS Cloud.
Knowledge of: value proposition of the AWS Cloud.
Skills in: understanding the benefits of global infrastructure (for example, speed of deployment, global reach);
understanding the advantages of high availability, elasticity and agility.

### Task 1.2: Identify design principles of the AWS Cloud.
Knowledge of: AWS Well-Architected Framework.
Skills in: understanding the pillars of the Well-Architected Framework (operational excellence, security,
reliability, performance efficiency, cost optimization, sustainability); identifying differences between the pillars.

### Task 1.3: Understand the benefits of and strategies for migration to the AWS Cloud.
Knowledge of: cloud adoption strategies; resources to support the cloud migration journey.
Skills in: understanding the components of the AWS Cloud Adoption Framework (AWS CAF) (for example, reduced business
risk; improved environmental, social and governance [ESG] performance; increased revenue; increased operational
efficiency); identifying appropriate migration strategies (for example, database replication).

### Task 1.4: Understand concepts of cloud economics.
Knowledge of: aspects of cloud economics; cost savings of moving to the cloud.
Skills in: understanding the role of fixed costs compared with variable costs; understanding costs associated with
on-premises environments; understanding the differences between licensing strategies (for example, Bring Your Own
License [BYOL] compared with included licenses); understanding the concept of rightsizing; identifying benefits of
automation; understanding economies of scale (for example, cost savings).

## Domain 2: Security and Compliance (30%)

### Task 2.1: Understand the AWS shared responsibility model.
Knowledge of: AWS shared responsibility model.
Skills in: recognizing the components of the model; describing the customer's responsibilities on AWS; describing
AWS responsibilities; describing responsibilities that the customer and AWS share; describing how AWS and customer
responsibilities can shift depending on the service used (for example, Amazon RDS, AWS Lambda, Amazon EC2).

### Task 2.2: Understand AWS Cloud security, governance and compliance concepts.
Knowledge of: AWS compliance and governance concepts; benefits of cloud security (for example, encryption); where to
capture and locate logs associated with cloud security.
Skills in: identifying where to find AWS compliance information (for example, AWS Artifact); understanding compliance
needs among geographic locations or industries (for example, AWS compliance); describing how customers secure
resources on AWS (for example, Amazon Inspector, AWS Security Hub, Amazon GuardDuty, AWS Shield); identifying
encryption options (encryption in transit, encryption at rest); recognizing services that aid in governance and
compliance (for example, monitoring with Amazon CloudWatch; auditing with AWS CloudTrail and AWS Config; reporting
with access reports); recognizing compliance requirements that vary among AWS services.

### Task 2.3: Identify AWS access management capabilities.
Knowledge of: identity and access management (for example, AWS IAM); importance of protecting the AWS root user
account; principle of least privilege; AWS IAM Identity Center.
Skills in: understanding access keys, password policies and credential storage (for example, AWS Secrets Manager, AWS
Systems Manager); identifying authentication methods in AWS (for example, multi-factor authentication [MFA], IAM
Identity Center, cross-account IAM roles); defining groups, users, custom policies and managed policies in compliance
with the principle of least privilege; identifying tasks that only the account root user can perform; understanding
which methods can achieve root user protection; understanding the types of identity management (for example,
federated).

### Task 2.4: Identify components and resources for security.
Knowledge of: security capabilities that AWS provides; security-related documentation that AWS provides.
Skills in: describing AWS security features and services (for example, AWS WAF, AWS Firewall Manager, AWS Shield,
Amazon GuardDuty); understanding that third-party security products are available from AWS Marketplace; identifying
where AWS security information is available (for example, AWS Knowledge Center, AWS Security Center, AWS Security
Blog); understanding the use of AWS services for identifying security issues (for example, AWS Trusted Advisor).

## Domain 3: Cloud Technology and Services (34%)

### Task 3.1: Define methods of deploying and operating in the AWS Cloud.
Knowledge of: various ways of provisioning and operating in the AWS Cloud; various ways to access AWS services; types
of cloud deployment models.
Skills in: deciding between options such as programmatic access (for example, APIs, SDKs, CLI), the AWS Management
Console and infrastructure as code (IaC); evaluating requirements to determine whether to use one-time operations or
repeatable processes; identifying deployment models (for example, cloud, hybrid, on-premises).

### Task 3.2: Define the AWS global infrastructure.
Knowledge of: AWS Regions, Availability Zones and edge locations; high availability; use of multiple Regions; benefits
of edge locations.
Skills in: describing relationships among Regions, Availability Zones and edge locations; describing how to achieve
high availability by using multiple Availability Zones; recognizing that Availability Zones do not share single points
of failure; describing when to use multiple Regions (for example, disaster recovery, business continuity, low latency
for end users, data sovereignty).

### Task 3.3: Identify AWS compute services.
Knowledge of: AWS compute services.
Skills in: recognizing the appropriate use of various EC2 instance types (for example, compute optimized, storage
optimized); recognizing the appropriate use of various container options (for example, Amazon ECS, Amazon EKS);
recognizing the appropriate use of various serverless compute options (for example, AWS Fargate, Lambda); recognizing
that auto scaling provides elasticity; identifying the purposes of load balancers.

### Task 3.4: Identify AWS database services.
Knowledge of: AWS database services; database migration.
Skills in: deciding when to use EC2 hosted databases or AWS managed databases; identifying relational databases (for
example, Amazon RDS, Amazon Aurora); identifying NoSQL databases (for example, DynamoDB); identifying memory-based
databases (for example, Amazon ElastiCache); identifying database migration tools (for example, AWS Database Migration
Service [AWS DMS], AWS Schema Conversion Tool [AWS SCT]).

### Task 3.5: Identify AWS network services.
Knowledge of: AWS network services.
Skills in: identifying the components of a VPC (for example, subnets, gateways); understanding security in a VPC (for
example, network ACLs, security groups, Amazon Inspector); understanding the purpose of Amazon Route 53; identifying
network connectivity options to AWS (for example, AWS VPN, AWS Direct Connect).

### Task 3.6: Identify AWS storage services.
Knowledge of: AWS storage services.
Skills in: identifying the uses for object storage; recognizing the differences in Amazon S3 storage classes;
identifying block storage solutions (for example, Amazon EBS, instance store); identifying file services (for example,
Amazon EFS, Amazon FSx); identifying cached file systems (for example, AWS Storage Gateway); understanding use cases
for lifecycle policies; understanding use cases for AWS Backup.

### Task 3.7: Identify AWS AI/ML services and analytics services.
Knowledge of: AWS AI/ML services; AWS analytics services.
Skills in: understanding AI/ML services and the tasks that they accomplish (for example, Amazon SageMaker AI, Amazon
Lex); identifying the services for data analytics (for example, Amazon Athena, Amazon Kinesis, AWS Glue, Amazon Quick).

### Task 3.8: Identify services from other in-scope AWS service categories.
Knowledge of: application integration services (Amazon EventBridge, Amazon SNS, Amazon SQS); business application
services (Amazon Connect, Amazon SES); customer enablement services (for example, AWS Support); developer tool services
and capabilities (for example, AWS CodeBuild, AWS CodePipeline, AWS X-Ray); end-user computing services (Amazon
AppStream 2.0, Amazon WorkSpaces, Amazon WorkSpaces Secure Browser); frontend web and mobile services (AWS Amplify);
IoT services (for example, AWS IoT Core).
Skills in: choosing the appropriate service to deliver messages and to send alerts and notifications; choosing the
appropriate service to meet business application needs; choosing the appropriate option for business support
assistance; identifying the tools to develop, deploy and troubleshoot applications; identifying the services that can
present the output of virtual machines (VMs) on end-user machines; identifying the services that can create and deploy
frontend and mobile services; identifying the services that manage IoT devices.

## Domain 4: Billing, Pricing, and Support (12%)

### Task 4.1: Compare AWS pricing models.
Knowledge of: compute purchasing options (for example, On-Demand Instances, Reserved Instances, Spot Instances,
Savings Plans, Dedicated Hosts, Dedicated Instances, Capacity Reservations); storage options and tiers.
Skills in: identifying when to use various compute purchasing options; describing Reserved Instance flexibility;
describing Reserved Instance behavior in AWS Organizations; understanding incoming and outgoing data transfer costs
(for example, from one Region to another Region, within the same Region); understanding pricing options for various
storage options and tiers.

### Task 4.2: Understand resources for billing, budget and cost management.
Knowledge of: billing support and information; pricing information for AWS services; AWS Organizations; AWS cost
allocation tags.
Skills in: understanding the appropriate uses and capabilities of AWS Budgets and AWS Cost Explorer; understanding the
appropriate uses and capabilities of AWS Pricing Calculator; understanding AWS Organizations consolidated billing and
allocation of costs; understanding various types of cost allocation tags and their relation to billing reports (for
example, AWS Cost and Usage Report).

### Task 4.3: Identify AWS technical resources and AWS Support options.
Knowledge of: resources and documentation available on official AWS websites; AWS Support plans; role of the AWS
Partner Network, including independent software vendors and system integrators; AWS Support Center.
Skills in: locating AWS whitepapers, blogs and documentation on official AWS websites; identifying and locating AWS
technical resources (for example, AWS Prescriptive Guidance, AWS Knowledge Center, AWS re:Post); identifying AWS
Support options for AWS customers (for example, customer service and communities, Basic Support, AWS Business
Support+, AWS Enterprise Support, AWS Unified Operations); identifying the role of Trusted Advisor, AWS Health
Dashboard and the AWS Health API to help manage and monitor environments for cost optimization; identifying the role
of the AWS Trust and Safety team to report abuse of AWS resources; understanding the role of AWS Partners (for example,
AWS Marketplace, independent software vendors, system integrators); identifying the benefits of being an AWS Partner
(for example, partner training and certification, partner events, partner volume discounts); identifying the key
services that AWS Marketplace offers (for example, cost management, governance and entitlement); identifying technical
assistance options available at AWS (for example, AWS Professional Services, AWS solutions architects).

## In-scope AWS services (non-exhaustive, by category)

- **Analytics:** Amazon Athena, Amazon EMR, AWS Glue, Amazon Kinesis, Amazon OpenSearch Service, Amazon Quick, Amazon
  Redshift.
- **Application Integration:** Amazon EventBridge, Amazon SNS, Amazon SQS, AWS Step Functions.
- **Business Applications:** Amazon Connect, Amazon SES.
- **Cloud Financial Management:** AWS Budgets, AWS Cost and Usage Reports, AWS Cost Explorer, AWS Marketplace.
- **Compute:** AWS Batch, Amazon EC2, AWS Elastic Beanstalk, Amazon Lightsail, AWS Outposts.
- **Containers:** Amazon ECR, Amazon ECS, Amazon EKS.
- **Customer Enablement:** AWS Support.
- **Database:** Amazon Aurora, Amazon DocumentDB, Amazon DynamoDB, Amazon ElastiCache, Amazon Neptune, Amazon RDS.
- **Developer Tools:** AWS CLI, AWS CodeBuild, AWS CodePipeline, AWS X-Ray.
- **End User Computing:** Amazon AppStream 2.0, Amazon WorkSpaces, Amazon WorkSpaces Secure Browser.
- **Frontend Web and Mobile:** AWS Amplify.
- **Internet of Things:** AWS IoT Core.
- **Machine Learning:** Amazon Comprehend, Amazon Lex, Amazon Polly, Amazon Q, Amazon Rekognition, Amazon SageMaker AI,
  Amazon Textract, Amazon Transcribe, Amazon Translate.
- **Management and Governance:** AWS Auto Scaling, AWS CloudFormation, AWS CloudTrail, Amazon CloudWatch, AWS Compute
  Optimizer, AWS Config, AWS Control Tower, AWS Health Dashboard, AWS License Manager, AWS Management Console, AWS
  Organizations, AWS Service Catalog, Service Quotas, AWS Systems Manager, AWS Trusted Advisor, AWS Well-Architected
  Tool.
- **Migration and Transfer:** AWS Application Discovery Service, AWS Application Migration Service, AWS DMS, Migration
  Evaluator, AWS Migration Hub, AWS SCT.
- **Networking and Content Delivery:** Amazon API Gateway, Amazon CloudFront, AWS Direct Connect, AWS Global
  Accelerator, AWS PrivateLink, Amazon Route 53, AWS Transit Gateway, Amazon VPC, AWS VPN (AWS Site-to-Site VPN, AWS
  Client VPN).
- **Security, Identity and Compliance:** AWS Artifact, AWS Certificate Manager (ACM), AWS CloudHSM, Amazon Cognito,
  Amazon Detective, AWS Directory Service, AWS Firewall Manager, Amazon GuardDuty, AWS IAM, AWS IAM Identity Center,
  Amazon Inspector, AWS KMS, Amazon Macie, AWS Resource Access Manager (AWS RAM), AWS Secrets Manager, AWS Security
  Hub, AWS Shield, AWS WAF.
- **Serverless:** AWS Fargate, AWS Lambda.
- **Storage:** AWS Backup, Amazon EBS, Amazon EFS, AWS Elastic Disaster Recovery, Amazon FSx, Amazon S3, Amazon S3
  Glacier, AWS Storage Gateway.

Out-of-scope list: see the guide's out-of-scope page (version 1.3 removed Amazon Elastic Transcoder, AWS Elemental
MediaStore, Amazon Lookout for Metrics, Amazon Lumberyard, Amazon Monitron, AWS Panorama, AWS RoboMaker and Amazon
WorkDocs from that list, because those services are retired). Teach the in-scope services at "what it is and when to
use it" depth: the exam does not test coding, architecture design, troubleshooting or implementation.

## Current state to teach (checked 23 Dec 2026)

- **AWS Support plans:** Basic Support, Business Support+ (from US$29 a month per account), Enterprise Support and
  Unified Operations. Developer Support, Business Support and Enterprise On-Ramp closed to new subscriptions on
  2 Dec 2025 and end on 1 Jan 2027 (they stay in AWS GovCloud (US)).
- **AWS Free Tier:** since 15 Jul 2025 new accounts choose a free plan (up to six months, with up to US$200 of
  credits) or a paid plan; always-free offers continue. Check the Free Tier page for current terms.
- **Amazon Quick** is the current name of the business intelligence and AI workspace that grew out of Amazon QuickSight.
  **Amazon Q Business** closed to new customers on 31 Jul 2026 (Amazon Quick is the path). **Amazon Q Developer** IDE
  plugins and paid subscriptions reach end of support on 30 Apr 2027 (Kiro is the path); Amazon Q in the AWS
  Management Console is not affected.
