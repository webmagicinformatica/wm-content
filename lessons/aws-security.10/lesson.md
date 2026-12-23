# AWS security services at a glance: GuardDuty, Inspector, Macie, Detective and Security Hub

Your account has dozens of servers, a few container images, some Lambda functions and many storage buckets. One night a server starts talking to an address known for crypto-mining. Would you notice? Would you know whether your software has a known vulnerability, or whether a bucket holds personal data it shouldn't? AWS has a managed service for each of these jobs, and their names are easy to mix up.

## Think of a building's security

- **Amazon GuardDuty** is the burglar alarm.
- **Amazon Inspector** is the building inspector.
- **Amazon Macie** finds the valuables left lying around.
- **Amazon Detective** works out how the burglar got in.
- **AWS Security Hub** is the security office screen that shows everything in one place.

## Amazon GuardDuty: threat detection

**Amazon GuardDuty** continuously watches for malicious or unexpected activity. It analyses AWS CloudTrail management events, VPC Flow Logs and DNS logs, and can add optional protection plans (for example for Amazon S3 data events or Amazon EKS). It uses threat intelligence (lists of known bad IP addresses and domains) and machine learning to spot unusual behaviour.

Typical findings: an EC2 instance communicating with a known crypto-mining server, API calls from a known malicious IP address, or credentials being used from an unusual location. You turn it on with a few clicks, and there is no agent to install for the basic data sources. The first time you enable it in an account and Region, you get a 30-day free trial.

## Amazon Inspector: vulnerability scanning

**Amazon Inspector** automatically scans **Amazon EC2 instances**, **container images in Amazon ECR** and **AWS Lambda functions** for software vulnerabilities, known as **CVEs** (Common Vulnerabilities and Exposures), and for unintended **network reachability**, such as a port open to the internet. It rescans when new vulnerabilities are published or your software changes.

## Amazon Macie: sensitive data in Amazon S3

**Amazon Macie** discovers and helps protect sensitive data, such as personal data, financial data or credentials, stored in **Amazon S3**. It also reports on bucket security, such as buckets that are public or unencrypted.

## Amazon Detective: investigate root cause

**Amazon Detective** helps you investigate a finding. It links events from your logs into a **behaviour graph**, so you can see which user, role, IP address and resources were involved, and how the activity unfolded over time.

## AWS Security Hub: one view

**AWS Security Hub** collects findings from GuardDuty, Inspector, Macie and other services and partner tools into one place. Its posture checks against standards such as **AWS Foundational Security Best Practices** and the **CIS AWS Foundations Benchmark**, with a security score, now run in **AWS Security Hub CSPM**, the original Security Hub renamed in December 2025. Exam questions call both simply AWS Security Hub.

## Network controls are different

**Security groups** and **network ACLs** are not detection services: they allow or deny traffic inside a VPC. Inspector can tell you when an instance is reachable in a way you didn't intend, but the fix is to tighten the security group.

## How they fit together

| Job | Service |
|---|---|
| Detect threats and suspicious activity | Amazon GuardDuty |
| Find software vulnerabilities and exposure | Amazon Inspector |
| Find sensitive data in S3 | Amazon Macie |
| Investigate the root cause | Amazon Detective |
| See all findings and posture in one place | AWS Security Hub |

## Worked example

1. **GuardDuty** raises a finding: an EC2 instance is talking to a known crypto-mining address.
2. The finding appears in **Security Hub** alongside an **Inspector** finding showing the same instance runs a web server with a critical CVE.
3. The team opens **Detective** to see the timeline: the instance was compromised through that vulnerability.
4. They patch, replace the instance, and run **Macie** on the buckets the instance's role could reach to check whether personal data was there.

## Try it

1. In the AWS Management Console open **Amazon GuardDuty** and read the overview page. If you enable it, the 30-day free trial applies the first time you turn it on in an account and Region.
2. Open **Findings** and choose **Generate sample findings** to see example findings without any real threat.
3. Clean up: if you enabled GuardDuty only to explore, go to **Settings** and choose **Disable GuardDuty** (or suspend it) so you are not charged after the trial.

## Exam tips

- Suspicious activity, compromised instances or malicious IPs: **Amazon GuardDuty**.
- Software vulnerabilities (CVEs) on EC2, ECR images or Lambda: **Amazon Inspector**.
- Personal or sensitive data in S3: **Amazon Macie**.
- Root cause analysis of a finding: **Amazon Detective**; a single view of findings and compliance checks: **AWS Security Hub**.

## Key terms

- **Finding**: a record of a potential security issue raised by a service.
- **Threat intelligence**: lists of known malicious IP addresses and domains.
- **CVE**: a publicly listed software vulnerability with an identifier.
- **Behaviour graph**: Detective's linked view of entities and their activity.
- **Security posture**: how well your accounts meet security best practices.
