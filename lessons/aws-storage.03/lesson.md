# Amazon S3 versioning, lifecycle rules and replication

A script overwrites a thousand reports with empty files. Without protection, they are gone. **Versioning** keeps every old version, **lifecycle rules** move ageing data to cheaper classes and delete it when it is no longer needed, and **replication** copies objects to another bucket, in the same or another Region.

## Versioning

- A bucket is **unversioned** (the default), **versioning-enabled** or **versioning-suspended**. Once enabled, it can be suspended but never returned to unversioned.
- Every upload to an existing key creates a new **version** with its own version ID. Older versions become **noncurrent** and stay restorable.
- A `DELETE` without a version ID adds a **delete marker**; the object disappears from normal listings but its versions remain. **Deleting the delete marker** restores the object.
- A `DELETE` with a specific version ID removes that version permanently.
- Every version is stored and billed, so pair versioning with lifecycle rules.
- **MFA Delete** and **S3 Object Lock** add protection against deleting versions.

## Lifecycle rules

A lifecycle configuration holds rules that apply to a whole bucket or to objects filtered by prefix, tag or size. Actions:

| Action | Example |
|---|---|
| Transition current versions | To Standard-IA after 30 days, to Glacier Deep Archive after 90 days |
| Expire current versions | Delete (or add a delete marker, if versioned) after 7 years |
| Transition or expire noncurrent versions | Delete noncurrent versions 60 days after they become noncurrent |
| Remove expired delete markers | Clean up markers with no versions behind them |
| Abort incomplete multipart uploads | Remove parts of failed uploads after 7 days |

A typical rule set for reports:

- S3 Standard for the first 30 days, while people read them.
- S3 Standard-IA from day 30 (objects must be at least 30 days old to move to an IA class).
- S3 Glacier Deep Archive from day 90.
- Expire after seven years.

Mind the minimum storage durations of each class and the per-object transition charges: moving millions of tiny objects can cost more than it saves.

## Finding savings

- **S3 Storage Lens**: dashboards of storage usage and activity across all buckets and accounts, with recommendations, such as buckets with no lifecycle rule to abort incomplete uploads.
- **Storage class analysis**: watches how objects in a bucket (or prefix) are read and suggests when to transition them to Standard-IA.

## S3 Replication

Replication copies objects **asynchronously** from a source bucket to one or more destination buckets.

- **Versioning must be enabled on both buckets.**
- S3 uses an **IAM role** you give it to read the source and write the destination.
- Only objects written **after** the rule is created are replicated. Use **S3 Batch Replication** for existing objects, and to retry objects that failed.
- You can replicate to another account, change the storage class of replicas (for example to Glacier Deep Archive for a backup copy) and change replica ownership to the destination account.
- Delete markers can optionally be replicated; deletes of specific versions are not, which protects against malicious deletion.
- Objects encrypted with SSE-KMS need the rule to allow them and a KMS key for the destination.
- Replication is not chained: objects replicated from A to B are not replicated on from B to C.

| | Cross-Region Replication (CRR) | Same-Region Replication (SRR) |
|---|---|---|
| Destination | Another Region | The same Region |
| Uses | Disaster recovery, lower latency for distant users, compliance rules on distance | Aggregating logs, copying production data to a test account, a copy in a separate account |

**S3 Replication Time Control (RTC)** is designed to replicate 99.99% of objects within 15 minutes, backed by a service level agreement, and adds replication metrics and notifications. Use it when a requirement states a recovery point for replicated data.

## Worked example

A company's `reports` bucket has versioning on and the rule set above. Noncurrent versions expire after 60 days and incomplete multipart uploads are aborted after 7 days. A CRR rule with RTC copies every new report to a bucket in another Region owned by a separate backup account, storing replicas in Standard-IA. When the bad script ran, the team removed the new versions and the reports were back within minutes.

## Try it

1. Create a bucket and turn on **Bucket Versioning** under **Properties**.
2. Upload `note.txt`, change it locally, and upload it again. Turn on **Show versions**: you see two versions.
3. Delete `note.txt`, then with **Show versions** on, delete the **Delete marker**. The file is back.
4. Under **Management**, create a lifecycle rule that aborts incomplete multipart uploads after 7 days.
5. Clean up: choose **Empty** on the bucket, then delete it.

## Exam tips

- "Protect against accidental deletion or overwrite" points to versioning (plus MFA Delete or Object Lock for stronger protection).
- "Reduce storage cost as objects age" points to lifecycle transitions; "delete after N years" to expiration.
- Replication questions often test that versioning is required on both buckets and that existing objects need Batch Replication.
- "Replicate within a guaranteed time" points to Replication Time Control.
- "Copy to another Region for disaster recovery" points to CRR; "aggregate logs in one Region" to SRR.

## Key terms

- **Version ID**: the identifier of one version of an object.
- **Delete marker**: a placeholder that hides an object without deleting its versions.
- **Noncurrent version**: any version that is not the latest.
- **Lifecycle rule**: an automatic transition or expiration based on age.
- **Batch Replication**: a job that replicates existing objects.
