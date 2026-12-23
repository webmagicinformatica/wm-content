# AWS Backup: backup plans, vaults, cross-Region and cross-account copies and Vault Lock

Every AWS service has its own backup feature: EBS snapshots, RDS automated backups, DynamoDB point-in-time recovery. Managing them one by one across dozens of accounts is how backups get missed. **AWS Backup** puts them under one policy: what to back up, how often, how long to keep it, where to copy it, and who can delete it.

## What it covers

AWS Backup supports most stateful services, including:

- Amazon EC2 instances and Amazon EBS volumes
- Amazon RDS, Amazon Aurora, Amazon DocumentDB and Amazon Neptune
- Amazon DynamoDB
- Amazon EFS and the Amazon FSx family
- Amazon S3
- AWS Storage Gateway volumes, Amazon Redshift, VMware workloads, SAP HANA on EC2 and CloudFormation stacks

Some services support **continuous backup** for point-in-time restore (RDS, Aurora, S3), as well as snapshots. Check the current supported-services table for features by resource type.

## Backup plans

A **backup plan** is a set of **rules**. Each rule has:

- **Schedule**: a frequency or cron expression, for example daily at 05:00 UTC.
- **Backup window**: when the job may start and how long it may take to complete.
- **Lifecycle**: move recovery points to **cold storage** after a number of days (for supported resources; minimum 90 days there), and **expire** them after the retention period.
- **Copy**: optionally copy each recovery point to a **vault in another Region or another account**, with its own retention.
- **Target vault**: where recovery points are stored.

**Resource assignments** pick what the plan protects, by **tags** (for example `backup=daily`), resource IDs, or resource types. Tag-based assignment means a new resource is protected as soon as someone tags it. AWS Backup uses an IAM role (the default service role, or your own) to create backups.

## Backup vaults

A **backup vault** is a container for recovery points.

- Encrypted with an **AWS KMS key** (for services that AWS Backup encrypts independently).
- A **vault access policy** controls who can, for example, delete recovery points or copy into the vault. Denying `backup:DeleteRecoveryPoint` to everyone except a break-glass role is common.
- Monitor jobs with the AWS Backup console, **EventBridge** events and **SNS** notifications for failed backup, copy and restore jobs.

## Across Regions and accounts

- **Cross-Region copy** protects against a Regional outage.
- **Cross-account copy** protects against a compromised or deleted account. It needs **AWS Organizations** and the destination vault's access policy must allow the source account.
- **Backup policies** in AWS Organizations apply plans to every account in an organizational unit centrally, and a **delegated administrator** account can manage them.
- Encrypted copies to another account need a key the destination can use: use a customer managed KMS key shared with the destination, or let AWS Backup re-encrypt with the destination vault's key where supported.

## AWS Backup Vault Lock and air-gapped vaults

**Vault Lock** enforces write-once, read-many (WORM) protection on a vault, with minimum and maximum retention:

- **Governance mode**: users with the right IAM permissions can still change or remove the lock. Good for testing a policy.
- **Compliance mode**: after a **grace time** (at least 72 hours) the lock becomes **immutable**. Nobody, including the root user and AWS, can delete recovery points before their retention ends or remove the lock.

A **logically air-gapped vault** is locked in compliance mode, kept separate from your account's own resources, and can be **shared through AWS RAM** with a recovery account, so you can restore even if the source account is compromised.

## Restore testing and audit

- **Restore testing** runs scheduled restores of selected recovery points, lets you validate the result (for example with a Lambda function), and deletes the restored resource after a set time. It proves backups actually restore.
- **AWS Backup Audit Manager** evaluates your backups against **frameworks** of controls (for example, "resources are backed up at least daily", "recovery points are encrypted", "backups are copied cross-Region") and produces **reports**.

## Restoring

Restores create a **new resource** from a recovery point: a new EBS volume, a new RDS instance, a new DynamoDB table. You choose settings such as instance class, subnet and encryption key, then point the application at the new resource.

## Troubleshooting failed jobs

- **IAM role** missing permissions for a resource type, or for the KMS key that encrypts it.
- The resource type isn't **opted in** under **Settings > Service opt-in** for the Region.
- The **backup window** is too short, so jobs expire before they start.
- A copy fails because the destination vault policy or KMS key policy doesn't allow it.

## Try it

1. Open **AWS Backup > Settings** and check which resource types are opted in.
2. Create a backup plan from the **Daily-35day-Retention** template and assign resources with a tag.
3. Open **Jobs** after the window to see the backup job, and **Backup vaults** to see the recovery point.

## Exam tips

- One central policy for many services and accounts: AWS Backup plans plus Organizations backup policies.
- Protect new resources automatically: tag-based resource assignment.
- Survive a Regional outage or a compromised account: cross-Region and cross-account copies.
- Immutable backups nobody can delete early: Vault Lock in compliance mode.
- Prove restores work: restore testing. Prove compliance: Backup Audit Manager.

## Key terms

- **Backup plan**: rules for when, how long and where to back up.
- **Recovery point**: one backup of one resource.
- **Backup vault**: an encrypted container of recovery points.
- **Vault Lock**: WORM protection for a vault.
