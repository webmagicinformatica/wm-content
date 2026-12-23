# Being ready before it happens: responder access, forensic accounts, blast radius and Shield Advanced

A fire crew doesn't look for its hoses after the alarm rings. On AWS the same is true: if responders have no access, if there is nowhere safe to put evidence, or if the logs were never turned on, no amount of skill during the incident makes up for it. This is the **Prepare** phase, and the exam treats it as a design task.

## Responder access, provisioned and tested in advance

Create the access before you need it, in every account, usually from one template (CloudFormation StackSets) or as IAM Identity Center permission sets.

- **Investigator** (read-only): can read configurations, logs and findings, for example with the AWS managed `SecurityAudit` or `ViewOnlyAccess` policies, plus read access to the log archive. Most of an investigation needs nothing more.
- **Containment / break-glass**: can change security groups, deactivate access keys, revoke role sessions, snapshot volumes and stop instances. It is used rarely, requires MFA, and raises an alarm every time it is assumed.

Test both roles on a schedule. A role that fails because of a new SCP is a problem to find on a quiet Tuesday, not during an incident. Also plan for the case where your identity provider is down: break-glass access must not depend on it.

## A forensics account

Keep evidence and analysis away from the account under attack.

- A dedicated **forensics account** in the security organizational unit (OU), with only the incident team having access.
- An **isolated VPC** with no internet gateway, reaching AWS services through VPC endpoints, and an AMI with your analysis tools ready to launch.
- An **evidence S3 bucket** with versioning, **S3 Object Lock** (compliance mode for evidence nobody may delete early), SSE-KMS encryption with a customer managed key, and a bucket policy that allows only the forensics roles.
- A KMS key policy that lets workload accounts share encrypted snapshots with this account. Snapshots encrypted with the default AWS managed key can't be shared, so plan for customer managed keys.

## Minimising the blast radius

The blast radius is how much an attacker can reach from one foothold. You make it smaller ahead of time:

- **many accounts**: one workload per account, with separate security tooling and log archive accounts;
- **least privilege**: narrow roles, permissions boundaries and SCPs that deny risky actions;
- **network segmentation**: private and isolated subnets, tight security groups, no flat network between workloads.

## Tools deployed everywhere, before the incident

You can't collect logs for the past. Turn these on in every account and Region you use:

- an **organization trail** in CloudTrail, delivered to the log archive account;
- **VPC Flow Logs** and Route 53 Resolver query logs where they matter;
- **GuardDuty**, **Security Hub** and **Amazon Detective**, managed by a delegated administrator. Detective builds its graph from data collected after you turn it on, and GuardDuty findings are one of its main sources, so enable GuardDuty as well.

## Shield Advanced as preparation

AWS Shield Standard protects every customer against common network and transport layer DDoS attacks at no extra cost. **Shield Advanced** is a paid service (a monthly fee with a one-year commitment; check the current pricing page) that adds protection you configure in advance:

- **Protected resources**: CloudFront distributions, Route 53 hosted zones, Global Accelerator accelerators, Application Load Balancers and Elastic IP addresses.
- **Health-based detection**: you associate a Route 53 health check with a protected resource, so Shield detects attacks faster and with fewer false alarms.
- **Shield Response Team (SRT)**: AWS DDoS experts. You authorise them ahead of time with an IAM role (using the `AWSShieldDRTAccessPolicy` managed policy) and, optionally, access to the S3 buckets with your AWS WAF logs. Engaging the SRT requires a Business or Enterprise support plan.
- **Proactive engagement**: the SRT contacts you when a health check turns unhealthy during an event.
- **Cost protection** for scaling charges caused by a DDoS attack.

## Worked example: the evidence bucket

The incident team creates the evidence bucket in the forensics account. The simplest way is to turn Object Lock on when the bucket is created, which also turns on versioning (you can add it to an existing bucket later, but only once versioning is on):

```bash
aws s3api create-bucket \
  --bucket scs-evidence-111122223333 \
  --object-lock-enabled-for-bucket

aws s3api put-object-lock-configuration \
  --bucket scs-evidence-111122223333 \
  --object-lock-configuration '{"ObjectLockEnabled":"Enabled","Rule":{"DefaultRetention":{"Mode":"COMPLIANCE","Days":365}}}'
```

Every new object version is now locked for a year, and in compliance mode not even the root user can shorten that. Then they grant the SRT access in advance:

```bash
aws shield associate-drt-role \
  --role-arn arn:aws:iam::111122223333:role/ShieldSRTAccess
```

## Try it

This uses governance mode with one day, so you can clean up. S3 storage for one small file costs almost nothing.

1. In CloudShell (us-east-1), create a bucket: `aws s3api create-bucket --bucket scs-evidence-<your-initials>-demo --object-lock-enabled-for-bucket`.
2. Set a default retention: `aws s3api put-object-lock-configuration --bucket scs-evidence-<your-initials>-demo --object-lock-configuration '{"ObjectLockEnabled":"Enabled","Rule":{"DefaultRetention":{"Mode":"GOVERNANCE","Days":1}}}'`.
3. Upload a file: `echo case-001 > note.txt && aws s3 cp note.txt s3://scs-evidence-<your-initials>-demo/`.
4. List versions with `aws s3api list-object-versions --bucket scs-evidence-<your-initials>-demo` and try to delete that version with `aws s3api delete-object --bucket scs-evidence-<your-initials>-demo --key note.txt --version-id <id>`. It is refused.
5. Clean up: run the same delete with `--bypass-governance-retention` added, then `aws s3api delete-bucket --bucket scs-evidence-<your-initials>-demo`.

## Exam tips

- "Responders need access quickly during an incident" points to **pre-provisioned, tested roles**, not creating access when the incident starts.
- "Evidence must not be changed or deleted" points to **S3 Object Lock in compliance mode** in a **separate forensics account**.
- "Faster DDoS detection and SRT help" points to **Shield Advanced** with **health-based detection** and an **SRT access role**, set up in advance.
- Logs can't be switched on after the fact. If a question shows missing data, the fix is in preparation.
- Encrypted snapshots shared across accounts need a **customer managed KMS key**.

## Key terms

- **Break-glass role**: emergency access with strong controls and alarms on use.
- **Forensics account**: an isolated account for evidence and analysis.
- **Blast radius**: everything an attacker can reach from one compromised point.
- **Health-based detection**: Shield Advanced using Route 53 health checks to judge an attack's impact.
- **Shield Response Team (SRT)**: AWS DDoS experts who can act in your account with the access you grant.
