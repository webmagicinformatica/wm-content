# Protecting data in Cloud Storage: access control, versioning, soft delete, lifecycle rules and signed URLs

A customer asks for a copy of their invoice. You don't want to make the bucket public, and the customer has no Google account. The same week, someone deletes a folder of reports by mistake, and the finance team asks why storage costs keep rising. All three problems have built-in answers in Cloud Storage.

## Access control: who can read and write

Cloud Storage has two ways to control access:

- **Uniform bucket-level access** uses **IAM only**. Permissions are set on the bucket (or higher, on the project or folder) and apply to every object in it. This is the recommended setting, because there is one place to look.
- **Fine-grained access** adds **ACLs** (access control lists) on individual objects. It exists for older designs and is harder to audit.

Common IAM roles:

| Role | Lets a principal |
|---|---|
| Storage Object Viewer | List and read objects |
| Storage Object Creator | Create objects, but not read or delete them |
| Storage Object Admin | Full control of objects |
| Storage Admin | Full control of buckets and objects |

**Public access prevention** stops a bucket's data from being made public, even by mistake. It can be set per bucket, and many organizations enforce it for every project with an organization policy.

### Making something public on purpose

For a public website or public downloads, grant **Storage Object Viewer** to the special principal `allUsers`. Do this only for buckets whose whole purpose is public content, and only where public access prevention is not enforced.

## Signed URLs: a visitor pass with an expiry time

A **signed URL** gives anyone who has the link time-limited access to one object, without a Google account. It is like a visitor pass with an expiry time printed on it: it opens one door for a short time.

- You create it with `gcloud storage sign-url`, choosing a duration.
- It is signed with a **service account's** credentials. Instead of downloading a key, you can sign through **impersonation**, which needs the Service Account Token Creator role on that service account.
- Anyone with the link can use it until it expires, so keep durations short.
- For uploads from a browser form, a **signed policy document** sets rules such as the allowed size and content type.

## Getting data back: versioning and soft delete

- **Object versioning** keeps the old version of an object when it is overwritten or deleted. These **noncurrent versions** stay until you delete them, often with a lifecycle rule, and they are billed as stored data.
- **Soft delete** is on by default with a **7-day** retention. Deleted objects, and deleted buckets, can be restored within that window. You can change the window, or turn it off for buckets of temporary data.

## Lifecycle rules: keeping costs under control

**Lifecycle rules** act on objects automatically. Each rule has an **action** and **conditions**:

- Actions: **SetStorageClass** (move to a colder class) or **Delete**.
- Conditions include **age**, **creation date**, **number of newer versions**, current **storage class** and **matches prefix**.

```json
{
  "rule": [
    {"action": {"type": "SetStorageClass", "storageClass": "NEARLINE"}, "condition": {"age": 30}},
    {"action": {"type": "SetStorageClass", "storageClass": "COLDLINE"}, "condition": {"age": 90}},
    {"action": {"type": "Delete"}, "condition": {"age": 365}}
  ]
}
```

Apply it with `gcloud storage buckets update gs://BUCKET --lifecycle-file=lifecycle.json`. Lifecycle actions run asynchronously, so a change may take some time to apply.

## Retention, holds and encryption

- A **retention policy** stops objects from being deleted or overwritten until they reach a set age. **Bucket lock** makes the policy permanent, which some regulations require. Locking can't be undone.
- **Object holds** (temporary or event-based) stop a single object from being deleted while the hold is in place.
- **Encryption**: all data is encrypted at rest with Google-managed keys by default. If you must control the key, use **CMEK** (customer-managed encryption keys) in **Cloud KMS**.

## What you pay for

Cloud Storage costs come from: data stored per GB-month (by class and location), operations (such as writes and reads), retrieval fees for colder classes, early-deletion charges, and network egress when data leaves Google Cloud or crosses regions. Versioning and soft delete keep extra data, which also counts. Check the current pricing page, and use the pricing calculator for an estimate.

## Worked example

A company stores monthly reports in `gs://example-docs-2731` with uniform bucket-level access and public access prevention. The reporting group gets Storage Object Viewer. Versioning is on, and a lifecycle rule moves reports to Nearline at 30 days, Coldline at 90 and deletes them at 365. When a customer needs one report, support creates a signed URL that lasts 15 minutes.

```bash
gcloud storage buckets update gs://example-docs-2731 --uniform-bucket-level-access
gcloud storage buckets add-iam-policy-binding gs://example-docs-2731 \
    --member=group:readers@example.com --role=roles/storage.objectViewer
gcloud storage buckets update gs://example-docs-2731 --versioning
gcloud storage sign-url gs://example-docs-2731/report.pdf --duration=15m \
    --impersonate-service-account=signer@my-project.iam.gserviceaccount.com
```

## Try it

1. Create a test bucket and turn on versioning with `gcloud storage buckets update gs://YOUR-BUCKET --versioning`.
2. Upload a file, change it locally, and upload it again with the same name.
3. List all versions with `gcloud storage ls --all-versions gs://YOUR-BUCKET`.
4. Save the lifecycle JSON above as `lifecycle.json` and apply it with `--lifecycle-file`. Check it under the bucket's **Lifecycle** tab in the console.
5. Clean up: `gcloud storage rm --recursive gs://YOUR-BUCKET`. Soft delete keeps the bucket restorable for its retention window.

## Exam tips

- Recommended access model: uniform bucket-level access with IAM, not ACLs.
- Temporary access for someone without a Google account means a signed URL.
- Moving objects to colder classes or deleting them by age means lifecycle rules.
- Data that must not be deleted for a fixed period means a retention policy, made permanent with bucket lock.
- Recovering from accidental deletion: versioning, or soft delete within its window.

## Key terms

- **Uniform bucket-level access**: IAM-only permissions for a bucket.
- **Public access prevention**: blocks public access to a bucket.
- **Signed URL**: a time-limited link to one object.
- **Object versioning**: keeps noncurrent versions.
- **Soft delete**: keeps deleted data restorable for a retention window.
- **Lifecycle rule**: an automatic SetStorageClass or Delete action.
- **Bucket lock**: makes a retention policy permanent.
