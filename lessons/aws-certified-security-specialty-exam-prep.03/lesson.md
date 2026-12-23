# Shared responsibility and how AWS security services fit together

An S3 bucket full of customer records is found open to the internet. Whose fault is it: AWS's, or the team that built the application? AWS runs the storage hardware and the S3 service. But the team chose the bucket policy. The **shared responsibility model** answers questions like this one, and it decides which security tools are yours to configure.

## Security of the cloud, security in the cloud

AWS splits security into two parts:

- **Security of the cloud** is AWS's job: data centres, hardware, the network between them, and the software that runs each service (the hypervisor, the managed service's operating system and platform).
- **Security in the cloud** is your job: your data, who can access it (IAM), how you configure each service, encryption choices, network rules and your own code.

The line between the two moves depending on the kind of service you use.

| | Amazon EC2 | AWS Lambda | Managed service (S3, DynamoDB) |
|---|---|---|---|
| Physical hosts and network | AWS | AWS | AWS |
| Guest operating system and patching | **You** | AWS | AWS |
| Runtime or platform | **You** | AWS (you choose the runtime version) | AWS |
| Network rules (security groups) | **You** | You, if attached to a VPC | Mostly resource policies |
| Your code | **You** | **You** | Not applicable |
| Data, IAM, encryption settings | **You** | **You** | **You** |

Amazon RDS sits in between: AWS patches the host and the database engine, and you control network access, database users and encryption settings.

The more managed the service, the less you operate. But the bottom row never moves: **your data, access control and configuration are always yours**. An open bucket is a customer configuration problem.

## The security lifecycle

A useful way to place each control is the five functions of the NIST Cybersecurity Framework (version 2.0 adds a sixth, Govern, which the governance services below cover):

1. **Identify**: know what accounts, resources and data you have.
2. **Protect**: stop bad things from happening (identity, network, encryption).
3. **Detect**: notice when something goes wrong.
4. **Respond**: contain and investigate.
5. **Recover**: restore normal service.

Many exam questions are really asking which stage you are in. "Prevent this from happening" wants a protective control. "Be notified when this happens" wants a detective one.

## A map of the services

| Group | Services | What they do |
|---|---|---|
| Identity (protect) | IAM, IAM Identity Center | Who can sign in and what they can do |
| Govern | AWS Organizations, AWS Control Tower, AWS Config | Account structure, guardrails, configuration rules and history |
| Detect | AWS CloudTrail, Amazon GuardDuty, AWS Security Hub, Amazon Inspector, Amazon Macie, Amazon Security Lake | API logs, threat findings, posture checks, vulnerability scans, sensitive data discovery, a security data lake |
| Respond | Amazon Detective, plus automation with Amazon EventBridge, AWS Lambda and AWS Systems Manager | Investigate findings and run response steps |
| Network and edge (protect) | AWS WAF, AWS Shield, AWS Network Firewall | Filter web requests, absorb DDoS attacks, inspect VPC traffic |
| Data (protect) | AWS KMS, AWS CloudHSM, AWS Secrets Manager, AWS Certificate Manager (ACM) | Encryption keys, dedicated hardware security modules, secrets rotation, TLS certificates |

A few notes:

- **Security Hub** gathers findings from GuardDuty, Inspector, Macie and other tools into one view. Its posture checks against standards are now called **Security Hub CSPM**; console names may differ from older material.
- **AWS Config** records resource configuration over time and evaluates it with rules, so it serves both governance and detection.
- **CloudTrail** is the record of API calls. Almost every investigation starts there.

## The AWS Security Reference Architecture

The **AWS Security Reference Architecture (AWS SRA)** is AWS's guidance on where these services live in a multi-account organization. The core idea is three special accounts:

- The **management account** owns the organization and its policies. Keep workloads and daily security tooling out of it.
- A **security tooling account** is the delegated administrator for services such as GuardDuty and Security Hub. Your security team works here.
- A **log archive account** stores CloudTrail and Config logs centrally, where workload teams can't change or delete them.

Workload accounts sit alongside these, grouped into organizational units.

## Worked example: an open bucket

A Macie finding says a bucket with personal data is public. Walk it through the lifecycle:

- **Identify**: Macie found sensitive data; Config shows when the bucket policy changed.
- **Detect**: Security Hub shows the Macie finding next to a control that flags public buckets.
- **Respond**: CloudTrail shows who called `PutBucketPolicy`. You block public access and fix the policy.
- **Protect**: you turn on S3 Block Public Access for the account and add a preventive organization policy.

Every step used a customer-side control. AWS secured the S3 service; the configuration was yours.

## Trade-offs the exam asks about

Questions often add a constraint: **most secure**, **least operational overhead** or **most cost-effective**. A managed service usually wins on overhead. Turning a service on for the whole organization from a delegated administrator usually beats configuring each account. Read the constraint before you read the options.

## Try it

1. Open the **AWS Security Hub** console in us-east-1 and read the overview page. Don't enable it yet.
2. Open **CloudTrail > Event history** and filter by **Event name** for an event such as `ConsoleLogin`.
3. Open **IAM > Dashboard** and read the security recommendations.

Nothing is created, so there is nothing to clean up.

## Exam tips

- Customer data, IAM and service configuration are always the customer's responsibility, even on fully managed services.
- On EC2 you patch the guest operating system; on Lambda and managed services AWS patches it.
- "Prevent" points to a protective control (IAM, SCPs, WAF); "detect" or "notify" points to CloudTrail, Config, GuardDuty or Security Hub.
- Run security services from a delegated administrator in a security tooling account, not from the management account.

## Key terms

- **Shared responsibility model**: AWS secures the cloud; you secure what you put in it.
- **Security Hub CSPM**: the posture management part of Security Hub that checks resources against standards.
- **AWS SRA**: AWS's reference guidance for placing security services across accounts.
- **Log archive account**: a dedicated account that stores logs centrally.
- **Delegated administrator**: a member account allowed to manage a service for the whole organization.
