# Snapshots and restores: EBS, RDS point-in-time recovery and DynamoDB, against RTO and RPO

Backups are only judged on one day: the day you restore. Two numbers decide whether that day goes well. Every backup and restore choice on AWS is a trade between those numbers and cost.

## RTO and RPO

- **Recovery point objective (RPO)**: how much data, measured in time, you can afford to lose. Backups every 24 hours mean up to 24 hours of lost data; continuous backups mean minutes or less.
- **Recovery time objective (RTO)**: how long you can be down while you restore. It depends on how fast the restore runs, plus everything after it: pointing the application at the new resource, warming it up, testing.

More frequent backups lower RPO. Faster restore methods and rehearsed runbooks lower RTO. Both cost more.

## Amazon EBS snapshots

- Snapshots are **point-in-time** and **incremental**: after the first, only changed blocks are stored, but each snapshot can restore the full volume on its own.
- They are stored in Amazon S3 (managed by AWS, not visible in your buckets) and are Regional; **copy** them to another Region or account for disaster recovery, re-encrypting with another KMS key if needed.
- For a consistent snapshot of a busy volume, pause writes or use **multi-volume crash-consistent** snapshots; for applications, use application-consistent options (for example, Windows VSS through Systems Manager or AWS Backup).
- **Amazon Data Lifecycle Manager (DLM)** creates, copies and deletes EBS snapshots and EBS-backed AMIs on a schedule, selected by tags.
- **Recycle Bin** keeps deleted snapshots and AMIs for a retention period you set in a rule, so an accidental delete can be undone.
- **Snapshot archive** tier costs less for snapshots kept long-term but rarely restored (minimum 90 days, restore takes hours).
- A restored volume loads blocks lazily on first read; use **Fast Snapshot Restore** or initialise it when RTO matters.

## Amazon RDS

- **Automated backups**: a daily snapshot plus transaction logs, kept for **1 to 35 days**. They enable **point-in-time restore (PITR)** to any second within the retention period, usually up to about five minutes ago (the latest restorable time).
- **Manual snapshots**: kept until you delete them, even after the instance is deleted. Use them before risky changes and for long-term retention.
- **Every restore creates a new DB instance** with a **new endpoint**. You choose its class, subnet group, security groups and parameter group.
- **Copying** snapshots to another Region supports disaster recovery; **cross-Region automated backup replication** does this continuously for PITR in another Region.
- **Sharing** a snapshot with another account: unencrypted snapshots can be shared directly. Encrypted snapshots can be shared only if encrypted with a **customer managed KMS key**, and you must also **share the key** with the other account. Snapshots encrypted with the default `aws/rds` key can't be shared; copy them with a customer managed key first.

## Amazon Aurora

- Continuous backups to S3 with PITR within the retention period, like RDS.
- **Backtrack** (Aurora MySQL-compatible): rewinds the **same cluster** in place to an earlier time within a window of up to 72 hours, in minutes, without restoring a new cluster. Good for undoing a bad change fast.
- **Cloning**: creates a new cluster that shares storage copy-on-write, in minutes, for testing or analysing a copy of production.

## Amazon DynamoDB

- **Point-in-time recovery (PITR)**: turn it on per table; restore to any second in the recovery period (up to 35 days, configurable).
- **On-demand backups**: full backups kept until deleted, with no effect on table performance.
- **Restores create a new table**. Settings such as auto scaling policies, IAM policies, CloudWatch alarms, tags, stream settings and TTL must be set again on the new table.

## After the restore

A restore gives you a new resource, so RTO includes switching to it:

- Update the application's **configuration** or a **Route 53 record** (a CNAME pointing at the database endpoint makes this one change).
- Or rename: delete or rename the old RDS instance, then rename the restored instance to the original identifier so the endpoint name stays the same.
- Re-apply anything the restore didn't copy: alarms, tags, auto scaling.
- Test the application before declaring recovery.

## Choosing a method

| Requirement | Method |
|---|---|
| RPO of minutes for RDS | automated backups with PITR |
| Undo a bad change in Aurora MySQL quickly | backtrack |
| Snapshots of tagged EBS volumes every 12 hours | Data Lifecycle Manager or AWS Backup |
| Undo an accidental snapshot delete | Recycle Bin |
| Recover in another Region | copy snapshots or replicate automated backups cross-Region |
| DynamoDB to any second in the last week | PITR |

## Try it

1. In **EC2 > Lifecycle Manager**, create a policy for volumes tagged `snapshot=yes`, every 12 hours, keep 7.
2. In **RDS**, choose an instance's **Actions > Restore to point in time** and read the options (cancel unless you want a new instance).
3. In **DynamoDB**, open a table's **Backups** tab and turn on point-in-time recovery.

## Exam tips

- RDS restores and DynamoDB restores always create a new resource with a new endpoint or name.
- Share an encrypted RDS snapshot: customer managed KMS key, shared with the account.
- Aurora backtrack rewinds in place; PITR creates a new cluster.
- Accidentally deleted snapshot: Recycle Bin, if a rule was in place.

## Key terms

- **RPO**: acceptable data loss, as time.
- **RTO**: acceptable downtime.
- **PITR**: restoring to a chosen second within a retention window.
- **Latest restorable time**: the newest point RDS can restore to.
