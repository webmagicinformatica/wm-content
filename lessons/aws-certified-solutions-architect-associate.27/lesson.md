# Review: secure and resilient architecture scenarios

Secure and resilient designs are the two largest domains of SAA-C03 (30% and 26% of scored content). Their questions repeat a small set of patterns. The skill is to underline the key words, match them to a pattern, and cross out each distractor for a specific reason.

## Patterns that repeat

**Secure access**

- Applications on AWS use **IAM roles** (instance profiles, task roles, execution roles), never long-lived access keys.
- Another account gets access through a **cross-account role** it can assume.
- **Service control policies (SCPs)** set the maximum permissions for every identity in an account, administrators and root included (not the management account).
- Workforce users sign in through **IAM Identity Center**; application end users through **Amazon Cognito**.

**Secure networks**

- Workloads in **private subnets**; only load balancers in public subnets.
- **VPC endpoints** (gateway for S3 and DynamoDB, interface for others) keep AWS service traffic off the internet.
- **Security group chaining**: the app tier allows traffic only from the web tier's security group, the database only from the app tier's.
- **AWS WAF** for web exploits and rate limiting; **AWS Shield** for DDoS protection.

**Data protection**

- **AWS KMS** for encryption at rest; **ACM** certificates for TLS in transit.
- **Secrets Manager** for database credentials, with rotation.
- **S3 Block Public Access**; **S3 Object Lock** for write-once retention; **AWS Backup** with Vault Lock for protected backups.

**Resilience**

- Every tier across at least two AZs: load balancer, Auto Scaling group, Multi-AZ database, NAT gateway per AZ.
- **SQS** to decouple tiers; **Route 53 failover** between Regions.
- **DR strategy** from RPO and RTO: backup and restore, pilot light, warm standby, multi-site.

## Five worked scenarios

**1. An application on EC2 must read an S3 bucket. MOST secure?**

- Key words: *MOST secure*, *application on EC2*.
- Answer: an IAM role with read access to that bucket, attached through an instance profile. Temporary credentials rotate automatically.
- Access keys in a configuration file: long-lived secrets that can leak.
- A public bucket: exposes the data to everyone.
- Keys stored in Secrets Manager: better than a file, but still long-lived keys where a role removes them entirely.

**2. Private instances must reach S3; traffic must not use the internet.**

- Key words: *private subnet*, *must not use the internet*.
- Answer: an S3 gateway endpoint in the private route tables (free).
- NAT gateway: reaches S3 over the internet path.
- Internet gateway with public IPs: makes instances reachable from outside.

**3. Audit logs kept seven years; nobody, even root, may delete them.**

- Key words: *cannot be deleted*, *even by root*.
- Answer: S3 Object Lock in **compliance mode** with a seven-year retention period.
- Versioning alone: versions can still be deleted by someone with permission.
- Governance mode: can be bypassed with a special permission.

**4. Orders are lost when the processing tier fails during spikes.**

- Key words: *must not lose orders*, *spikes*.
- Answer: an SQS queue between the web tier and the processors; scale processors on queue depth.
- Larger instances: still tightly coupled.
- SNS alone: pushes messages but does not store them for a consumer that is down.

**5. RPO of minutes, RTO under one hour, lowest cost.**

- Key words: *RTO under an hour*, *lowest cost*.
- Answer: pilot light. Aurora Global Database replicates to a second Region; servers start from templates during a disaster; Route 53 failover.
- Multi-site: meets the target at far higher cost.
- Backup and restore: usually takes hours.

## How to work a question

1. Read the last sentence first: what is being asked (MOST secure, LEAST operational overhead, MOST cost-effective)?
2. Underline every requirement in the scenario.
3. Cross out any answer that breaks a requirement.
4. Of the rest, choose the simplest managed option that meets all of them.

## Try it

1. Take any practice question you got wrong and write its key words in one line.
2. For each wrong option, write one sentence on which requirement it breaks.
3. Nothing is created in AWS, so there is nothing to clean up.

## Exam tips

- SAA-C03 rarely rewards access keys: if an AWS service needs permissions, the answer is a role.
- "Even the administrator" or "even root" points to SCPs (for accounts) or Object Lock compliance mode and Vault Lock (for data).
- "Without traversing the internet" points to VPC endpoints, not NAT gateways.
- "Decouple" or "must not lose messages" points to SQS.
- For DR, pick the cheapest strategy that meets both the RPO and the RTO.

## Key terms

- **Distractor**: a plausible wrong answer that breaks one requirement.
- **Key words**: the phrases in a question that decide the answer.
- **Instance profile**: the container that attaches an IAM role to an EC2 instance.
- **Compliance mode**: an Object Lock mode no user can bypass.
- **Service control policy**: an Organizations policy that limits permissions in member accounts.
