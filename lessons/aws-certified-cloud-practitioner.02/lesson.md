# Service-matching drill: the CLF-C02 'which service' questions

Many Cloud Practitioner questions describe a need and ask **which AWS service** meets it. The four options are often look-alikes from the same family. The way through is to find the **one requirement that decides**, then rule out the services that don't meet it.

## The method

1. Read the last sentence first: what is being asked?
2. Find the **deciding word**: *audit* or *configuration*, *threat* or *vulnerability*, *email* or *notification*, *cache* or *database*.
3. Cross out options that don't do that job, even if they sound related.
4. Pick the service whose main purpose matches. The exam rewards the most direct fit.

## Monitoring and governance

| Service | Deciding idea |
|---|---|
| **AWS CloudTrail** | **Who did what**: an audit log of API calls |
| **AWS Config** | **What a resource looks like** over time, and whether it follows rules |
| **Amazon CloudWatch** | **Metrics, logs and alarms** on performance |

## Security services

| Service | Deciding idea |
|---|---|
| **Amazon GuardDuty** | **Threat detection** from logs |
| **Amazon Inspector** | **Vulnerability** scanning of EC2, containers and Lambda |
| **Amazon Macie** | **Sensitive data** in Amazon S3 |
| **Amazon Detective** | **Investigating** the root cause of a finding |
| **AWS Shield** | **DDoS** protection |
| **AWS WAF** | Filtering **web requests** (SQL injection, bad IPs) |
| **AWS Firewall Manager** | Managing firewall rules **across many accounts** |

## Messaging

| Service | Deciding idea |
|---|---|
| **Amazon SNS** | **Push notifications** to many subscribers |
| **Amazon SQS** | A **queue** that decouples systems |
| **Amazon SES** | **Email** from applications |
| **Amazon EventBridge** | **Routing events** by rules, and schedules |

## Data and storage

| Service | Deciding idea |
|---|---|
| **Amazon RDS** | **Relational**, SQL, transactions |
| **Amazon DynamoDB** | **Key-value**, serverless, any scale |
| **Amazon Redshift** | **Data warehouse** for analytics |
| **Amazon ElastiCache** | **In-memory cache**, microseconds |
| **Amazon EBS** | **Block** disk for one instance, persistent |
| **Instance store** | **Temporary** local disk |
| **Amazon EFS** | **Shared file** system for many Linux instances |
| **Amazon S3** | **Objects**, any amount, via the web |

## Networking

- **AWS Direct Connect**: a **private, dedicated** line; **AWS Site-to-Site VPN**: **encrypted** over the internet, quick to set up.
- **Amazon CloudFront**: **caches content** at edge locations; **AWS Global Accelerator**: routes traffic over the AWS network to **static IP addresses**, without caching.

## Management and cost

- **AWS Trusted Advisor**: **best-practice checks** across cost, security, performance, fault tolerance and service limits. **AWS Compute Optimizer**: **rightsizing** recommendations for compute.
- **AWS Cost Explorer**: **analyse** past and forecast spend. **AWS Budgets**: **alerts** when spend crosses a threshold.
- **AWS Organizations**: **manage many accounts** and consolidated billing. **AWS Control Tower**: **sets up** a governed multi-account landing zone.
- **AWS Artifact**: **download AWS's** compliance reports. **AWS Audit Manager**: **collect evidence** for **your own** audits.

## AI and analytics

- **Amazon Comprehend**: meaning in **text**. **Amazon Textract**: **extract text** and tables from documents. **Amazon Rekognition**: **images and video**.
- **Amazon Athena**: **SQL on files in S3**. **AWS Glue**: **ETL** and the data catalog. **Amazon Redshift**: the **warehouse**. **Amazon Quick**: **dashboards** and business intelligence.

## Ten rapid-fire scenarios

| Scenario | Answer | Trap |
|---|---|---|
| Who deleted the bucket? | CloudTrail | Config |
| Is encryption still on for every volume? | AWS Config | CloudTrail |
| Unusual API calls from a strange IP | GuardDuty | Inspector |
| Find credit-card numbers in S3 | Macie | GuardDuty |
| Email a receipt to a customer | SES | SNS |
| Get an alert when the month's spend passes US$500 | Budgets | Cost Explorer |
| Private, consistent link to the data centre | Direct Connect | Site-to-Site VPN |
| Pull fields from scanned invoices | Textract | Rekognition |
| Query CSV files in S3 with SQL, no servers | Athena | Redshift |
| Download AWS's SOC 2 report | AWS Artifact | Audit Manager |

## Exam tips

- Look for the verb: *record* (CloudTrail), *track configuration* (Config), *monitor* (CloudWatch), *alert on budget* (Budgets).
- The most direct fit wins over a service that could be made to work.
- Watch for "across accounts" (Firewall Manager, Organizations) and "your own audit" (Audit Manager).

## Key terms

- **Deciding requirement**: the one detail that separates the right service from its look-alikes.
- **Look-alike services**: services in the same family with different main jobs.
