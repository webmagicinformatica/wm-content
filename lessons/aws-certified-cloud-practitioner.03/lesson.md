# Final review: cloud concepts and security and compliance (Domains 1 and 2)

Domains 1 and 2 together are **54%** of the exam. This review is a cheat sheet: the facts that come up most often, and the traps that catch people. If any line here feels unfamiliar, go back to that section before your exam.

## Domain 1: Cloud Concepts (24%)

**The six advantages of cloud computing**

1. Trade fixed expense for **variable expense**.
2. Benefit from massive **economies of scale**.
3. **Stop guessing capacity**.
4. Increase **speed and agility**.
5. Stop spending money running and maintaining **data centres**.
6. **Go global** in minutes.

**Service models**: **IaaS** (you manage the OS and up, such as Amazon EC2), **PaaS** (you manage the app and data, such as AWS Elastic Beanstalk), **SaaS** (you just use the software).

**Three words that get mixed up**

| Word | Meaning |
|---|---|
| **High availability** | Keeps running when a part fails, using several Availability Zones |
| **Elasticity** | Grows and shrinks automatically with demand |
| **Agility** | Try new ideas quickly and cheaply |

**The six Well-Architected pillars**: operational excellence, security, reliability, performance efficiency, cost optimisation and sustainability.

**AWS CAF**: six perspectives, **Business, People and Governance** (business-facing) and **Platform, Security and Operations** (technical). Business outcomes: reduced business risk, improved ESG performance, increased revenue and increased operational efficiency.

**The 7 Rs of migration**: retire, retain, rehost (lift and shift), relocate, repurchase (move to SaaS), replatform (lift, tinker and shift), refactor (re-architect).

**Cloud economics**: on-premises costs are mostly **fixed** (capital expense); cloud costs are **variable** (operating expense). **BYOL** (bring your own licence) reuses licences you own; **licence-included** pricing has the licence in the hourly price. **Rightsizing** means matching instance types and sizes to actual use.

## Domain 2: Security and Compliance (30%)

**Shared responsibility**: AWS is responsible for security **of** the cloud (hardware, facilities, the global network, managed service software). You are responsible for security **in** the cloud (your data, IAM, settings, and the OS on EC2). The more managed the service, the less you do: on **Amazon EC2** you patch the guest OS; on **Amazon RDS** AWS patches the database; on **AWS Lambda** AWS runs everything but your code.

**Evidence and monitoring**: **AWS Artifact** gives AWS's compliance reports; **AWS CloudTrail** records API calls; **AWS Config** tracks resource settings; **Amazon CloudWatch** watches metrics and logs.

**Encryption**: **at rest** with keys from **AWS KMS**; **in transit** with TLS certificates from **AWS Certificate Manager (ACM)**.

**Identity**:

- The **root user** has full access. Use it only for the few tasks that need it (such as closing a standalone account or changing the root email address), turn on **MFA**, and don't create access keys for it.
- **IAM users** are people or apps with long-term credentials; **groups** collect users; **roles** give temporary credentials; **policies** are JSON documents that allow or deny actions.
- **Least privilege**: grant only what is needed.
- **IAM Identity Center** gives staff single sign-on to many accounts; **federation** lets users sign in with an existing identity provider.

**Security services**

| Service | Job |
|---|---|
| Amazon GuardDuty | Threat detection |
| Amazon Inspector | Vulnerability scanning |
| Amazon Macie | Sensitive data in S3 |
| Amazon Detective | Investigation |
| AWS Security Hub (with Security Hub CSPM for standards checks) | One view of security findings; CSPM runs best-practice checks |
| AWS Shield | DDoS protection (Standard is free) |
| AWS WAF | Web request filtering |
| AWS Firewall Manager | Firewall rules across accounts |
| AWS Trusted Advisor | Best-practice checks, including security |

Security products from other vendors are found in **AWS Marketplace**.

## Common traps

- **AWS being compliant doesn't make your workload compliant.** AWS's reports cover AWS's part; you still configure your own resources correctly.
- **Security groups are stateful**: return traffic is allowed automatically. Network ACLs are stateless.
- **IAM policies can't limit the root user** inside its own account.
- **Elasticity is not high availability**: one is about load, the other about failure.

## Last checklist for Domains 1 and 2

- I can list the six advantages and the six pillars.
- I can match a CAF capability to its perspective and name a 7 Rs strategy from a scenario.
- I can say who patches what for EC2, RDS and Lambda.
- I know the root user tasks and how to protect the root user.
- I can tell GuardDuty, Inspector, Macie and Detective apart.

## Exam tips

- "Variable expense" and "stop guessing capacity" are advantages of the cloud (D1).
- "Security **of** the cloud" is AWS; "security **in** the cloud" is the customer (D2).
- Download compliance reports from **AWS Artifact** (D2).

## Key terms

- **Shared responsibility model**: the split of security tasks between AWS and the customer.
- **Least privilege**: giving only the permissions a task needs.
