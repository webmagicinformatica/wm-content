# AWS Backup: central backup plans, vaults and cross-Region copies

Many teams back up each service a different way: snapshots for EBS, automated backups for RDS, a script for file shares. Coverage is hard to check and restores are rarely tested. **AWS Backup** is a managed service that centralizes and automates backups across AWS services, with one policy, one place to look and one set of reports.

## What it protects

AWS Backup supports many resource types, including:

- **Compute and block storage**: Amazon EC2 instances, Amazon EBS volumes
- **Databases**: Amazon RDS, Amazon Aurora, Amazon DynamoDB, Amazon DocumentDB, Amazon Neptune
- **File systems**: Amazon EFS, Amazon FSx
- **Object storage**: Amazon S3
- **Hybrid**: AWS Storage Gateway volumes, VMware virtual machines

Check the current documentation for the full list and for which features (such as cold storage or cross-account copy) each resource type supports.

## Backup plans

A **backup plan** is the policy. It holds one or more **backup rules**, each with:

| Setting | Example |
|---|---|
| Schedule (frequency) | Daily at 02:00 UTC, hourly, weekly, monthly, or a cron expression |
| Backup window | Start within 1 hour, complete within 8 hours |
| Target vault | `prod-vault` |
| Retention | Keep for 35 days |
| Lifecycle | Move to cold storage after 30 days (supported resource types only; a minimum time in cold storage applies) |
| Copy | Copy to a vault in another Region or account, with its own retention |

**Resource assignments** choose what the plan protects: by tag (for example `backup = daily`), by resource ID, or by resource type. Assigning by tag means new resources are protected as soon as they are tagged.

Continuous backup with point-in-time restore is available for some resource types, such as RDS and S3.

## Backup vaults

A **backup vault** stores **recovery points** (the backups). Each vault is encrypted with an AWS KMS key.

- A **vault access policy** is a resource policy on the vault. Use it, for example, to deny `backup:DeleteRecoveryPoint` to everyone except a break-glass role.
- **AWS Backup Vault Lock** enforces write-once, read-many (WORM): recovery points can't be deleted before their retention ends, and retention can't be shortened.
  - **Governance mode**: users with specific IAM permissions can still remove the lock.
  - **Compliance mode**: after a grace period (cooling-off time) ends, nobody can remove the lock or change it, not even the root user. Test your settings during the grace period.

## Cross-Region and cross-account copies

Copies protect against larger failures:

- **Cross-Region copy**: survives the loss of a Region. The basis of a backup-and-restore disaster recovery strategy.
- **Cross-account copy**: survives a compromised or deleted account. Use AWS Organizations and send copies to a dedicated backup account that few people can access, ideally with Vault Lock.

## Testing and auditing

- **Restore testing**: scheduled restore jobs that restore recovery points and check they work, then clean up the restored resources.
- **AWS Backup Audit Manager**: frameworks of controls (for example, "resources are backed up at least daily", "minimum retention 35 days", "recovery points are copied cross-Region") and audit reports for compliance evidence.

## Organization-wide backup policies

With AWS Organizations, a management or delegated administrator account can attach **backup policies** to organizational units. Every account in them gets the same plans automatically.

## Worked example

A company with production accounts in one Region:

1. Tags production resources `backup = daily`.
2. A backup policy in AWS Organizations creates a plan in every production account: daily backups, kept 35 days, monthly backups kept 1 year.
3. Each rule copies backups to a vault in a dedicated backup account in a second Region.
4. That vault has Vault Lock in compliance mode.
5. Restore testing restores a sample of databases every week.
6. Backup Audit Manager reports monthly on coverage and retention.

## Try it

1. Open the **AWS Backup** console and choose **Backup plans > Create backup plan**.
2. Start from a template such as **Daily-35day-Retention** and name it `demo-plan`.
3. Under **Resource assignments**, assign resources by tag `backup = demo`. Note that nothing is backed up until a resource carries the tag.
4. Look at **Backup vaults** and the **Default** vault's access policy settings.
5. Clean up: delete the resource assignment, then the plan. If any backups were created, delete those recovery points too (they are charged for storage).

## Exam tips

- Associate-level questions about "centrally manage backups across services and accounts" point to AWS Backup with backup policies in AWS Organizations.
- "Backups must not be deleted by anyone, including administrators" points to Vault Lock in compliance mode.
- "Protect backups from a Regional outage or a compromised account" points to cross-Region and cross-account copies.
- Assigning resources by tag is the low-effort way to cover new resources automatically.
- Lifecycle to cold storage lowers cost for long retention; it applies only to supported resource types.

## Key terms

- **Backup plan**: rules for when to back up, where, and for how long.
- **Recovery point**: one backup of one resource.
- **Backup vault**: an encrypted container for recovery points.
- **Vault Lock**: write-once, read-many protection for a vault.
- **Backup policy**: an AWS Organizations policy that deploys backup plans to accounts.
