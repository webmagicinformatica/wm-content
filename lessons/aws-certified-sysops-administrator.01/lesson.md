# The SOA-C03 exam: five domains, 65 questions, 130 minutes

Your manager asks you to "get the SysOps certification" and you go looking for it, only to find that the name has changed. Since 30 September 2025 the exam is **AWS Certified CloudOps Engineer - Associate**, exam code **SOA-C03**. It replaced AWS Certified SysOps Administrator - Associate (SOA-C02). The code still starts with SOA, and the job it checks is still the same: running workloads on AWS day to day.

## Who the exam is for

AWS writes the exam for **CloudOps engineers**: people who deploy, manage and operate workloads on AWS. The recommended background is about one year of hands-on experience with deployment, management, troubleshooting, networking and security on AWS, plus at least a year in an operations role such as a system administrator.

The exam expects you to:

- support and maintain workloads following the AWS Well-Architected Framework
- work in the AWS Management Console and the AWS CLI
- monitor, log and troubleshoot systems
- apply networking concepts such as DNS, TCP, IP and firewalls
- implement high availability, performance and capacity requirements
- run backup, business continuity and disaster recovery procedures
- identify, classify and remediate incidents, and implement security controls for compliance

## Format and scoring

| Item | SOA-C03 |
|---|---|
| Questions | 65: 50 scored, 15 unscored (not marked) |
| Question types | Multiple choice (one right of four) and multiple response (two or more right of five or more) |
| Exam labs | None |
| Time | 130 minutes |
| Score | Scaled 100 to 1,000, pass mark 720 |
| Scoring model | Compensatory: you pass on the total, not per domain |
| Fee | US$150 at the time of writing |
| Delivery | Pearson VUE test centre or online proctored |
| Validity | 3 years |

Two points matter for strategy. First, an unanswered question counts as wrong and there is no penalty for guessing, so never leave a question blank. Second, because scoring is compensatory, a weaker domain can be balanced by stronger ones, but the heavy domains carry more questions.

The old SOA-C02 once had hands-on exam labs; AWS removed them in 2023, and SOA-C03 has none. You still need hands-on practice, because the questions describe real operational situations and ask what you would configure or check.

## The five domains

| Domain | Weight |
|---|---|
| 1. Monitoring, Logging, Analysis, Remediation, and Performance Optimization | 22% |
| 2. Reliability and Business Continuity | 22% |
| 3. Deployment, Provisioning, and Automation | 22% |
| 4. Security and Compliance | 16% |
| 5. Networking and Content Delivery | 18% |

Three domains share 66% of the exam. Domain 1 is the broadest: Amazon CloudWatch, Amazon EventBridge, AWS Systems Manager, and performance tuning of compute, storage and databases.

## What changed from SOA-C02

- The old Cost and Performance Optimization domain (12%) is gone. Its tasks moved into Domain 1.
- Reliability and deployment grew from 16% and 18% to 22% each.
- New content: the CloudWatch agent on Amazon ECS and Amazon EKS clusters, the AWS CDK next to CloudFormation, enforcing Region and service restrictions, and CloudWatch network monitoring services.
- S3 static website hosting was removed.
- Guide updates in 2026 added newer services as examples: AWS DevOps Agent and Kiro for investigating and remediating issues, AWS Security Agent for security findings, Amazon S3 Files for shared storage, and Amazon Bedrock in the in-scope list.

## What is out of scope

The guide says the candidate is not expected to design distributed architectures, design CI/CD pipelines or hybrid networks, develop software, define security and governance requirements, plan capacity, analyse costs or TCO, or manage billing. Questions stay on the operator's side: configure, monitor, automate, troubleshoot.

## What the questions look like

Most questions open with a short operations scenario: an alarm never fires, a deployment fails, a database must be restored within an hour, or a private subnet cannot reach the internet. Then comes the requirement that decides the answer, such as "with the least operational overhead", "at the lowest cost" or "without changing the application". The wrong options are real AWS features that would work in a different situation, so read the requirement as carefully as the scenario.

## How to use this material

Each section follows one area of the exam guide and ends with a 10-question quiz. Most sections have a guided lab in your own AWS account, with a cost note and clean-up steps. Two full practice exams follow the domain weights. Read the official exam guide alongside, because AWS updates it, and check the certification page for the current fee and languages before you book.

## Exam tips

- 65 questions in 130 minutes is two minutes each: flag long ones and come back.
- Multiple response questions tell you how many answers to pick; you need all of them right.
- Answer every question: blanks score zero and guesses cost nothing.
- Domains 1, 2 and 3 are two-thirds of the exam; plan your study time to match.

## Key terms

- **SOA-C03**: the exam code of AWS Certified CloudOps Engineer - Associate.
- **Scaled score**: a score from 100 to 1,000 that evens out small differences between exam forms; 720 passes.
- **Compensatory scoring**: only the overall score decides pass or fail.
- **Unscored questions**: 15 trial questions that look like the rest and don't count.
