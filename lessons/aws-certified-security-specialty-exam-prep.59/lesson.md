# Picking the right AWS security service: the SCS-C03 service-matching drill

Many SCS-C03 questions are really one question in disguise: which service does this? The scenario is long, but somewhere in it is a clue word ("CVE", "personal data in S3", "who deleted", "single-tenant"), and that word points to one service. This drill trains you to spot the clue and match it fast, so you keep your time for the harder judgement questions.

## The most-confused groups

**GuardDuty, Inspector and Macie**

- **GuardDuty**: threat detection. It analyses CloudTrail events, VPC Flow Logs, DNS logs and runtime activity for *behaviour*: unusual API calls, crypto mining, credential use from odd places.
- **Inspector**: *vulnerabilities*. It scans EC2 instances, ECR container images and Lambda functions for known CVEs and network reachability.
- **Macie**: *sensitive data* in S3, such as personal data and credentials, plus bucket posture (public, unencrypted, shared).

**CloudTrail and Config**

- **CloudTrail**: *who did what, when*: API calls by principals.
- **Config**: *what a resource looks like* now and over time, and whether it complies with rules.

**Security Hub, Security Lake and Detective**

- **Security Hub** (its posture part is now called Security Hub CSPM; console names may differ): *posture and findings in one place*: standards such as CIS and AWS Foundational Security Best Practices, plus findings from other services.
- **Security Lake**: a *data lake of logs* in your own S3, normalised to OCSF, for analytics and SIEM tools.
- **Detective**: *investigation*: a behaviour graph to scope an incident and find its root cause.

**WAF, Shield and Network Firewall**

- **AWS WAF**: layer 7 *HTTP rules* on CloudFront, ALB, API Gateway and others: SQL injection, bad bots, rate limits, geo rules.
- **Shield**: *DDoS*. Standard is automatic for everyone; Advanced adds the Shield Response Team, health-based detection and cost protection.
- **Network Firewall**: *VPC traffic inspection*: stateful rules, intrusion prevention and domain filtering for traffic leaving a VPC.

**KMS and CloudHSM**

- **KMS**: managed keys integrated with AWS services, controlled by key policies. The default answer.
- **CloudHSM**: *single-tenant* HSMs in your VPC that you control, for exclusive control, FIPS 140-3 Level 3 or standard APIs such as PKCS#11.

**Secrets Manager and Parameter Store**

- **Secrets Manager**: *automatic rotation*, cross-Region replication, resource policies.
- **Parameter Store SecureString**: cheaper, simpler storage with no built-in rotation.

**SCP, RCP and permissions boundary**

- **SCP**: caps what *principals* in member accounts can do.
- **RCP**: caps what can be done to *resources* in your accounts, whoever calls.
- **Permissions boundary**: caps *one IAM user or role*, used to delegate safely.
- None of them grant anything.

## Keyword to service

| Clue in the question | Service |
|---|---|
| Unusual API calls, crypto mining, compromised instance | GuardDuty |
| CVE, unpatched package, container image scan | Inspector |
| PII or credit card numbers in S3 | Macie |
| Who deleted, which principal called | CloudTrail |
| Configuration history, non-compliant resource | Config |
| Compliance score, central findings | Security Hub CSPM |
| OCSF, logs for a SIEM, data lake | Security Lake |
| Root cause, relationships between entities | Detective |
| SQL injection, rate limit, bot | AWS WAF |
| DDoS cost protection, DDoS experts | Shield Advanced |
| Filter outbound domains from a VPC | Network Firewall or DNS Firewall |
| Exclusive control of HSMs | CloudHSM |
| Rotate a database password automatically | Secrets Manager |
| Resource shared outside the organization | IAM Access Analyzer |
| AWS's own SOC or PCI reports | AWS Artifact |
| Collect evidence for your own audit | Audit Manager |
| Admin access with no inbound ports | Session Manager |

## Ordering and matching questions

The exam guide lists **ordering** questions (place 3 to 5 steps in order) and **matching** questions (match 3 to 7 prompts to answers).

- **Ordering**: find the first and last steps first, then fill the middle. Use the natural order: preserve evidence before you change things; enable trusted access before you register a delegated administrator; create a key before you encrypt with it.
- **Matching**: answer the pairs you are sure of first, then match the rest by elimination. Read every option before you start, because two prompts may look alike on purpose.

## Tie-breakers

When two answers both work, the question's wording decides:

- **Least operational overhead**: a managed, built-in feature beats a custom Lambda function or a script on EC2.
- **Most cost-effective**: use what is already there; don't add Shield Advanced or CloudHSM unless the scenario requires what only they do.
- **Most secure**: preventive controls beat detective ones, and least privilege beats convenience.

## Ten rapid-fire scenarios

1. Find personal data in thousands of S3 buckets: **Macie** (clue: personal data, S3).
2. Alert when an instance talks to a known command-and-control server: **GuardDuty** (behaviour).
3. List container images with critical CVEs: **Inspector** (CVE).
4. Prove a security group was open last Tuesday: **Config** (configuration history).
5. Find who deleted a bucket: **CloudTrail** (who did it).
6. Block SQL injection against an ALB: **AWS WAF** (layer 7).
7. Rotate an RDS password every 30 days with no code: **Secrets Manager** (rotation).
8. Stop any account in the organization from disabling GuardDuty: **SCP** (principals in member accounts).
9. Only principals from your organization may read your buckets, whoever's policy says otherwise: **RCP** (resources).
10. Keys must sit in single-tenant hardware you control: **CloudHSM** (single-tenant).

## Exam tips

- Underline the clue word before you read the options.
- "Vulnerability" means Inspector; "threat" or "suspicious activity" means GuardDuty; "sensitive data" means Macie.
- An SCP never affects the management account, and no guardrail policy grants permissions.
- If two options both work, the tie-breaker in the question (overhead, cost, security) picks one.

## Key terms

- **Clue word**: the phrase in a scenario that points to one service.
- **Tie-breaker**: the requirement (overhead, cost, security) that separates two working answers.
- **Ordering question**: place 3 to 5 steps in the right order.
- **Matching question**: match 3 to 7 prompts to the right answers.
