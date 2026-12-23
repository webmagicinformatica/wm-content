# Choosing AWS security services: GuardDuty, Macie, Inspector, Security Hub and Detective

A security team has four worries: customer data in the wrong S3 bucket, servers running unpatched software, someone using stolen keys, and a security group that changed overnight. AWS has a separate service for each, and the names do not always make the choice obvious. This page explains what each service does and gives a quick-match table for scenario questions.

## Detecting threats, sensitive data and vulnerabilities

**Amazon GuardDuty** is managed threat detection. It analyses AWS CloudTrail events, VPC Flow Logs and DNS query logs, and optional protection plans extend it to S3 data events, Amazon EKS, runtime monitoring, malware scanning and more. Findings include API calls from known malicious addresses, unusual credential use and instances communicating with command-and-control servers. These services detect and report; they do not block anything themselves. Teams often automate responses with Amazon EventBridge rules. You enable GuardDuty per account and Region (or across an organization, usually from a delegated administrator account); no agents or log collection are needed for its core sources.

**Amazon Macie** discovers sensitive data, such as personally identifiable information (PII) and financial data, inside Amazon S3, using machine learning and pattern matching. It also reports bucket-level risks, such as buckets that are public or unencrypted.

**Amazon Inspector** scans for software vulnerabilities (known CVEs) and unintended network exposure in EC2 instances, container images in Amazon ECR and AWS Lambda functions. It rescans automatically when new vulnerabilities are published.

## Bringing findings together and investigating

**AWS Security Hub** collects findings from GuardDuty, Inspector, Macie and partner tools in one place, across accounts and Regions. It also runs automated checks against security standards such as AWS Foundational Security Best Practices and the CIS AWS Foundations Benchmark. Since December 2025 AWS offers two services: **AWS Security Hub CSPM** (the former Security Hub) runs the standards checks and aggregates findings, and the new **AWS Security Hub** correlates findings from Security Hub CSPM, GuardDuty, Inspector and Macie to prioritise risks.

**Amazon Detective** helps you investigate a finding. It builds a behaviour graph from CloudTrail, VPC Flow Logs, GuardDuty findings and other sources, so you can see what a role, user or instance did before and after an alert and find the root cause.

## Recording, compliance and evidence

| Service | Records or provides | Answers |
|---|---|---|
| **AWS Config** | Resource configuration over time, evaluated by Config rules | What changed? Is this resource compliant? |
| **AWS CloudTrail** | API calls: who, what, when, from where | Who made this change? |
| **AWS Artifact** | AWS's own compliance reports (such as SOC and ISO) and agreements | What evidence can I give my auditor about AWS? |

Config and CloudTrail are complementary: Config shows that a security group's inbound rules changed; CloudTrail shows which principal called `AuthorizeSecurityGroupIngress`.

## Quick-match table

| Requirement key words | Service |
|---|---|
| PII, sensitive data, credit card numbers in S3 | Amazon Macie |
| Unpatched software, CVEs, vulnerability scanning of instances, images or functions | Amazon Inspector |
| Threat detection, compromised credentials, malicious IPs, crypto mining | Amazon GuardDuty |
| Single view of findings, compliance score against a standard | AWS Security Hub (standards checks: Security Hub CSPM) |
| Investigate root cause of a finding | Amazon Detective |
| Who made an API call | AWS CloudTrail |
| Configuration history, resource compliance rules | AWS Config |
| AWS compliance reports for auditors | AWS Artifact |

## Worked example

GuardDuty raises a finding: an access key is being used from an unusual location. The finding appears in Security Hub, which the security team monitors for all accounts. An analyst opens it in Detective and sees which IAM user owns the key and which resources it accessed over the past day. CloudTrail provides the exact API calls for the incident report, and AWS Config shows that a security group was opened during the same period. The team deactivates and rotates the key and reverts the security group.

## Try it

1. In the GuardDuty console in `us-east-1`, choose **Get started** and look at the options. GuardDuty offers a free trial period for new accounts; check the current pricing page before enabling it.
2. If you enable it, open **Settings > Sample findings > Generate sample findings** and browse the example findings.
3. Clean up: open **Settings** and choose **Suspend** or **Disable GuardDuty** so it stops analysing (and billing).

## Exam tips

- Associate-level security questions often hinge on one phrase: "PII in S3" (Macie), "vulnerabilities" (Inspector), "threats" or "compromised" (GuardDuty).
- "Who deleted the bucket" points to CloudTrail; "was the bucket encrypted last month" points to AWS Config.
- "Central view of security findings across accounts" points to Security Hub.
- "Compliance reports about AWS itself" points to AWS Artifact.

## Key terms

- **Finding**: a security issue reported by a detection service.
- **PII**: personally identifiable information, such as names and identity numbers.
- **CVE**: a publicly listed software vulnerability.
- **Config rule**: a check that evaluates whether resources match a desired setting.
- **Behaviour graph**: Detective's linked view of activity used for investigations.
