# Versioning and replication: S3 versioning, replication and FSx backups

The most common data loss isn't a disaster. It's someone overwriting a file, a script deleting the wrong prefix, or ransomware encrypting a share. Versioning lets you undo those mistakes; replication keeps a copy somewhere else; locks stop anyone, including attackers, from changing what must not change.

## S3 Versioning

A bucket is **unversioned** (the default), **versioning-enabled** or **versioning-suspended**. Once enabled, it can be suspended but never returned to unversioned.

With versioning enabled:

- Every **overwrite** keeps the old object as a **noncurrent version**, each with its own version ID.
- A **delete** without a version ID doesn't remove data. It adds a **delete marker**, which becomes the current version, so the object seems to disappear.
- To **restore** a deleted object, **delete the delete marker**. The previous version becomes current again.
- To restore an older version, copy it over the current one, or delete the newer versions.
- Deleting a **specific version ID** removes that version permanently.

**MFA Delete** adds a second check: changing the versioning state or permanently deleting a version needs the root user's MFA code. It can only be turned on by the root user, through the CLI or API.

### Controlling the cost

Noncurrent versions are billed like any object. Add lifecycle rules:

- **NoncurrentVersionTransition**: move old versions to a cheaper class after some days.
- **NoncurrentVersionExpiration**: delete old versions after some days, optionally keeping the newest few.
- **Expired object delete markers**: clean up markers with no versions behind them.

## S3 Replication

Replication copies objects asynchronously to another bucket.

- **Cross-Region Replication (CRR)**: disaster recovery, lower latency elsewhere, compliance copies.
- **Same-Region Replication (SRR)**: aggregate logs, copy between production and test accounts, keep a copy under different ownership.

Requirements and behaviour:

- **Versioning on both** source and destination buckets.
- An **IAM role** that S3 assumes to read from the source and write to the destination (the console can create it).
- Destination in **another account**: its bucket policy must allow the role, and you can change replica ownership to the destination account.
- Only **new objects** after the rule is created replicate. For existing objects, use **S3 Batch Replication**, which also retries failed replications.
- **Delete markers** replicate only if you turn it on in the rule. Deletes of a **specific version** never replicate, which protects the copy from malicious deletes.
- Objects encrypted with **SSE-KMS** replicate only if you opt in and give the role permission on the keys.
- **Replication Time Control (RTC)** replicates 99.99% of objects within **15 minutes**, backed by an SLA, and adds **replication metrics** and events for objects that miss the threshold.
- Check an object's **replication status**: `PENDING`, `COMPLETED` or `FAILED` on the source, `REPLICA` on the destination.

## S3 Object Lock

Object Lock stores objects **write-once, read-many (WORM)**. It needs versioning, and is set per object version or as a bucket default:

- **Governance mode**: users with `s3:BypassGovernanceRetention` can override.
- **Compliance mode**: nobody, including the root user, can delete or overwrite the version until the retention date.
- **Legal hold**: protection with no end date, until removed.

Use it for regulatory records and to protect backups from ransomware.

## File storage protection

- **Amazon FSx**: automatic **daily backups** with a retention you choose, plus user-initiated backups that stay until deleted; all can be managed by AWS Backup. FSx for NetApp ONTAP and OpenZFS also offer **snapshots** users can restore from themselves, and ONTAP has **SnapMirror** replication. FSx for Windows File Server exposes shadow copies to Windows users.
- **Amazon EFS**: **replication** keeps a read-only copy in another Region or the same Region, usually within minutes. In a disaster you fail over by deleting the replication configuration, which makes the destination writable. AWS Backup handles EFS backups.

## Choosing

| Need | Feature |
|---|---|
| Undo an overwrite or delete in S3 | Versioning |
| Copy to another Region with a 15-minute guarantee | CRR with Replication Time Control |
| Replicate objects that already exist | S3 Batch Replication |
| Records nobody may change for 7 years | Object Lock in compliance mode |
| File share copy in another Region | EFS replication, or FSx backups copied with AWS Backup |

## Try it

1. Create a bucket, turn on **Versioning**, upload a file twice, and turn on **Show versions**.
2. Delete the file, see the delete marker, then delete the marker to bring the file back.
3. Clean up: delete all versions and the bucket.

## Exam tips

- Deleted object in a versioned bucket: remove the delete marker.
- Replication needs versioning on both buckets and a role; existing objects need Batch Replication.
- Version-specific deletes don't replicate.
- WORM storage: Object Lock; compliance mode can't be overridden.
- Old versions cost money: noncurrent version lifecycle rules.

## Key terms

- **Delete marker**: a placeholder version that hides an object.
- **Noncurrent version**: an older version of an object.
- **Replication Time Control**: a 15-minute replication guarantee.
- **Object Lock**: WORM protection for object versions.
