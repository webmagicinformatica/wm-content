# Final review: technology and services, and billing, pricing and support (Domains 3 and 4)

Domain 3 is the largest at **34%**, and Domain 4 adds **12%**. Together they are almost half the exam. This review is a cheat sheet of the facts that come up most, and the traps behind them.

## Domain 3: Cloud Technology and Services (34%)

**Ways to work with AWS**: the **AWS Management Console**, the **AWS CLI**, the **SDKs**, and **infrastructure as code** with **AWS CloudFormation** (templates that create the same resources every time).

**Global infrastructure**

- A **Region** is a separate geographic area with several **Availability Zones (AZs)**.
- An **AZ** is one or more data centres with independent power and networking. Use **several AZs** for high availability.
- **Edge locations** serve cached content (Amazon CloudFront) and DNS (Amazon Route 53) close to users.
- Reasons for **several Regions**: disaster recovery, lower latency for users far away, and data residency rules.

**Compute**: **Amazon EC2** (virtual servers, instance families for general, compute, memory and storage needs), **containers** on **Amazon ECS** or **Amazon EKS**, with **AWS Fargate** to run them without servers, **AWS Lambda** for event-driven code, **Elastic Load Balancing** and **Amazon EC2 Auto Scaling** to spread and scale load, and **Lightsail** and **Elastic Beanstalk** for simple hosting.

**Databases**: **Amazon RDS** and **Amazon Aurora** (relational), **Amazon DynamoDB** (key-value), **Amazon ElastiCache** (in memory), **Amazon Neptune** (graph), **Amazon DocumentDB** (documents), and **AWS DMS** to migrate.

**Networking**: an **Amazon VPC** has **public and private subnets**, an **internet gateway** and **route tables**. **Security groups** protect instances (stateful); **network ACLs** protect subnets (stateless). **Route 53** is DNS. Connect a data centre with **AWS Site-to-Site VPN** (over the internet, encrypted) or **AWS Direct Connect** (private, dedicated).

**Storage**: **Amazon S3** for objects, with classes from **S3 Standard** through **Standard-IA** and **One Zone-IA** to the **Glacier** classes for archives, and **S3 Intelligent-Tiering** when access is unknown; **Amazon EBS** block volumes; **instance store** (temporary); **Amazon EFS** and **Amazon FSx** file systems; **AWS Storage Gateway** for hybrid; **AWS Backup** for central backups.

**Analytics and AI**: Athena, Glue, Redshift, Kinesis, Amazon Quick; Comprehend, Textract, Rekognition, Lex, Polly, Transcribe, Translate, Amazon SageMaker AI and Amazon Bedrock.

**Other services**: **SQS**, **SNS** and **EventBridge** for integration; **Amazon Connect** and **SES** for business apps; **WorkSpaces** and **WorkSpaces Applications** (formerly AppStream 2.0) for end-user computing; **CodeBuild**, **CodePipeline** and **X-Ray** for developers; **AWS Amplify** for web and mobile; **AWS IoT Core** for devices.

## Domain 4: Billing, Pricing, and Support (12%)

**The pricing ladder for Amazon EC2**

| Option | Best for |
|---|---|
| **On-Demand** | Short, unpredictable work; no commitment |
| **Savings Plans** | A 1- or 3-year spend commitment, flexible across instance types (and Fargate and Lambda for Compute Savings Plans) |
| **Reserved Instances** | A 1- or 3-year commitment to an instance configuration; **Convertible** RIs can be exchanged; RI discounts can be **shared** across accounts in an organisation |
| **Spot Instances** | Up to 90% off spare capacity, but **can be interrupted** |
| **Dedicated Hosts** | A whole physical server, for licences tied to hardware |
| **Dedicated Instances** | Instances on hardware for one customer |
| **On-Demand Capacity Reservations** | Guaranteed capacity in an AZ, without a term |

**Data transfer**: data **in** to AWS is free; data **out** to the internet is charged, and transfer between Regions or AZs can cost too.

**Cost tools**: **AWS Pricing Calculator** estimates before you build; **AWS Budgets** alerts on cost or usage; **AWS Cost Explorer** analyses and forecasts; the **Cost and Usage Report** (now delivered through **Data Exports**) gives the most detailed data; **cost allocation tags** split costs by team or project; **AWS Organizations** gives **consolidated billing** with combined volume discounts.

**Support plans**: **Basic** (free, for everyone), **Business Support+**, **Enterprise Support** and **Unified Operations**. Developer, Business and Enterprise On-Ramp Support closed to new customers in December 2025 and end on 1 January 2027. Higher plans add faster response times, more Trusted Advisor checks and technical account management.

**Help and resources**: **AWS Trusted Advisor** and the **AWS Health Dashboard**; **AWS documentation**, **AWS Prescriptive Guidance**, the **AWS Knowledge Center** and **AWS re:Post**; **AWS Partners**, **AWS Marketplace** and **AWS Professional Services**.

## Common traps

- **Data in is free**; data out is not.
- **Spot can be interrupted**: never for work that must not stop.
- **Developer and Business Support are being retired**: the current plans are Basic, Business Support+, Enterprise and Unified Operations.
- **Cost Explorer doesn't alert; Budgets does.**
- **Edge locations are not AZs.**

## Last checklist for Domains 3 and 4

- I can explain Regions, AZs and edge locations, and name a reason for several Regions.
- I can pick a compute, database and storage service from a scenario.
- I can choose the right EC2 pricing option and cost tool.
- I can name the current support plans and where to get help.

## Exam tips

- "Interruptible, lowest cost" means **Spot** (D4); "steady use for 1 or 3 years" means **Savings Plans** or **Reserved Instances** (D4).
- "Estimate before building" means **Pricing Calculator** (D4).
- "Low latency for global users" points to **CloudFront** or **several Regions** (D3).

## Key terms

- **Consolidated billing**: one bill for many accounts in AWS Organizations.
- **Infrastructure as code**: defining resources in templates.
