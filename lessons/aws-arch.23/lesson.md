# Chaos engineering and ransomware protection: AWS Fault Injection Service, Object Lock and snapshot lock

A team's architecture diagram shows instances in three Availability Zones, so they believe the service survives the loss of a zone. Then one zone has a real problem, and the service goes down for forty minutes: a health check was misconfigured and a cache lived in a single zone. In the same month, an attacker with stolen administrator credentials tries to delete every backup before encrypting the data. Resilience has to be **proven**, and backups have to be **untouchable**.

## Chaos engineering

Chaos engineering means running controlled experiments to learn how a system behaves under failure, before a real failure teaches you. The method:

1. **Define the steady state**: a measurable sign of normal behaviour, such as checkout success rate and p99 latency.
2. **Form a hypothesis**: "If we stop half the web instances in one zone, the steady state holds."
3. **Limit the blast radius**: start small, in a test environment or with a small share of production.
4. **Set stop conditions**: if the steady state breaks, the experiment stops automatically.
5. **Run, observe and learn**: fix what you find, then run it again.

## AWS Fault Injection Service

**AWS Fault Injection Service (AWS FIS)** runs these experiments as a managed service. An **experiment template** contains:

- **Actions**: what to do, for example stop or terminate EC2 instances, inject CPU or memory stress through Systems Manager, disrupt network connectivity in a subnet, fail over an Aurora cluster, or affect ECS tasks and EKS pods.
- **Targets**: which resources, chosen by tags, filters such as an Availability Zone, and a selection mode such as a percentage.
- **Stop conditions**: Amazon CloudWatch alarms that stop the experiment if they go into alarm.
- **An IAM role** that allows FIS to act on the targets.

The **scenario library** includes ready-made, multi-action scenarios, such as **AZ Availability: Power Interruption**, which simulates the effects of a zone losing power across several services, and a cross-Region connectivity scenario.

```json
{
  "targets": {
    "web": {
      "resourceType": "aws:ec2:instance",
      "resourceTags": { "app": "web" },
      "filters": [{ "path": "Placement.AvailabilityZone", "values": ["eu-west-1a"] }],
      "selectionMode": "PERCENT(50)"
    }
  },
  "actions": {
    "stop": {
      "actionId": "aws:ec2:stop-instances",
      "parameters": { "startInstancesAfterDuration": "PT10M" },
      "targets": { "Instances": "web" }
    }
  },
  "stopConditions": [{ "source": "aws:cloudwatch:alarm",
    "value": "arn:aws:cloudwatch:eu-west-1:111122223333:alarm:checkout-errors" }],
  "roleArn": "arn:aws:iam::111122223333:role/fis-experiment-role",
  "description": "Stop half the web instances in one zone for ten minutes"
}
```

## Measuring recovery

Each experiment should produce two numbers:

- **Time to detect**: from the fault starting to the first alarm or Route 53 health check failure.
- **Time to recover**: from the fault to the steady state returning.

Compare them with your targets. If detection takes longer than recovery should, fix the alarms first.

## Ransomware protection: immutable copies

Ransomware attackers often try to delete or encrypt backups first. The defence is **immutability**: copies that nobody, not even an administrator with full permissions, can delete or change before a set date.

| Control | Protects | Modes |
|---|---|---|
| **Amazon S3 Object Lock** | Object versions in S3 (versioning required) | Governance, compliance, legal hold |
| **Amazon EBS snapshot lock** | EBS snapshots | Governance, compliance |
| **AWS Backup Vault Lock** | Recovery points in a backup vault | Governance, compliance |
| **AWS Backup logically air-gapped vault** | Recovery points, locked and isolated | Always compliance-locked |

The modes matter:

- **Governance mode** blocks most users, but principals with a specific permission can bypass or remove the lock. Use it for testing and for protection against mistakes.
- **Compliance mode** cannot be shortened or removed by anyone, including the root user, until the retention ends. Vault Lock gives a grace period first, and EBS snapshot lock can have an optional cooling-off period, during which you can still change your mind; after it, the lock is permanent.
- **Legal hold** (S3) has no end date; it stays until someone with permission removes it.

A **logically air-gapped vault** stores recovery points locked in compliance mode, and can be shared with other accounts through AWS RAM so that a clean account can restore even if your own account is compromised. Check the current documentation for encryption and approval options.

## A separate backup account

- Copy backups to a **dedicated backup account** in its own organizational unit, with its own credentials and few administrators.
- Use **service control policies** to deny deleting vaults and changing locks, even for administrators in that account.
- Run **restore tests** regularly, for example with AWS Backup restore testing, because an untested backup is a hope, not a plan.

## Worked example

An online shop runs the template above in a staging environment. The checkout error alarm stays quiet, and the Auto Scaling group replaces capacity in the other zones; time to detect is two minutes, time to recover six. The team then runs the AZ power interruption scenario and finds a single-zone cache, which they fix. For ransomware, nightly backups are copied to a logically air-gapped vault in a backup account, S3 audit logs use Object Lock in compliance mode, and a monthly restore test proves the copies work.

## Try it

1. In AWS CloudShell, create a test bucket with Object Lock: `aws s3api create-bucket --bucket <unique-name> --object-lock-enabled-for-bucket` (outside us-east-1, add `--create-bucket-configuration LocationConstraint=<region>`).
2. Create a file with `echo test > test.txt`, then upload it with **governance** retention until tomorrow: `aws s3api put-object --bucket <unique-name> --key test.txt --body test.txt --object-lock-mode GOVERNANCE --object-lock-retain-until-date <tomorrow>T00:00:00Z`, and note the `VersionId` in the output. Never use compliance mode for a test.
3. Try to delete that version: `aws s3api delete-object --bucket <unique-name> --key test.txt --version-id <version-id>`. It is denied.
4. Clean up: repeat the delete with `--bypass-governance-retention`, then `aws s3api delete-bucket --bucket <unique-name>`.

## Exam tips

- "Prove the application survives an AZ failure" points to **AWS FIS**, with CloudWatch alarm stop conditions.
- "Nobody, including root, can delete backups for seven years" points to **compliance mode** (Vault Lock or Object Lock).
- Governance mode can be bypassed with permission; compliance mode cannot.
- Ransomware recovery points to **immutable copies in a separate account**, plus restore tests.

## Key terms

- **Steady state:** the measurable normal behaviour an experiment protects.
- **Stop condition:** a CloudWatch alarm that ends an FIS experiment.
- **WORM:** write once, read many: data that can't be changed after writing.
- **Logically air-gapped vault:** an AWS Backup vault, compliance-locked and shareable for isolated recovery.
