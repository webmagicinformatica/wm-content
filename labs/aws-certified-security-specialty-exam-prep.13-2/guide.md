# Lab: Make objects undeletable with S3 Object Lock in governance mode

**Goal:** create an S3 bucket with Object Lock, protect new objects with a one-day governance-mode retention, see a delete refused, override it the way an authorised admin would, and place a legal hold.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region US East (N. Virginia) us-east-1. About 20 minutes. Two tiny objects cost a fraction of a cent in storage and requests; check the S3 pricing page if you keep them longer.

**Before you start:**

- Sign in as your admin identity. An admin with the AWS managed `AdministratorAccess` policy has `s3:BypassGovernanceRetention`, which this lab uses.
- Region: **US East (N. Virginia)**. Open **AWS CloudShell**.
- **Use governance mode only.** Never choose compliance mode in a lab: nobody, including the root user, can delete those object versions until the retention ends.

## Step 1: Create a bucket with Object Lock

1. Open **S3 > Buckets > Create bucket**.
2. **Bucket type**: General purpose. **Bucket name**: `scs-lab-lock-<your-initials>-<4 random digits>` (names are global, so add digits). **AWS Region**: US East (N. Virginia) us-east-1.
3. **Object Ownership**: ACLs disabled (recommended). **Block Public Access**: leave all four settings on.
4. **Bucket Versioning**: Enable. (Object Lock requires it, and turns it on if you forget.)
5. Expand **Advanced settings**. Under **Object Lock**, choose **Enable** and tick the box that acknowledges that enabling Object Lock permanently allows objects in this bucket to be locked.
6. Choose **Create bucket**.

CLI fallback:

```bash
B=scs-lab-lock-<your-initials>-1234
aws s3api create-bucket --bucket $B --object-lock-enabled-for-bucket
```

## Step 2: Set a default retention

1. Open the bucket, then the **Properties** tab. Scroll to **Object Lock** and choose **Edit**.
2. **Default retention**: Enable. **Default retention mode**: **Governance**. **Default retention period**: `1` **Days**.
3. Choose **Save changes**.

Check it in CloudShell (set `B` to your bucket name first):

```bash
B=scs-lab-lock-<your-initials>-1234
aws s3api get-object-lock-configuration --bucket $B
```

You should see `"ObjectLockEnabled": "Enabled"` and a rule with `"Mode": "GOVERNANCE"` and `"Days": 1`.

CLI fallback for setting it:

```bash
aws s3api put-object-lock-configuration --bucket $B --object-lock-configuration \
  '{"ObjectLockEnabled":"Enabled","Rule":{"DefaultRetention":{"Mode":"GOVERNANCE","Days":1}}}'
```

## Step 3: Upload a file and try to delete its version

1. Upload a file and keep its version ID:

```bash
echo "audit record 1" > report1.txt
V1=$(aws s3api put-object --bucket $B --key report1.txt --body report1.txt --query VersionId --output text)
echo $V1
aws s3api get-object-retention --bucket $B --key report1.txt --version-id $V1
```

You should see a version ID, then `"Mode": "GOVERNANCE"` and a `RetainUntilDate` one day from now. (If `put-object` complains that a Content-MD5 or checksum header is required, add `--checksum-algorithm SHA256`.)

2. Try to delete that version:

```bash
aws s3api delete-object --bucket $B --key report1.txt --version-id $V1
```

It fails with `AccessDenied`: the version is locked.

3. For contrast, delete without a version ID:

```bash
aws s3api delete-object --bucket $B --key report1.txt
```

This "works", but it only adds a **delete marker**. In the console, open the bucket's **Objects** tab and turn on **Show versions**: the original version is still there, under the delete marker. Locked data is never removed this way.

## Step 4: Bypass governance retention

1. As an admin with `s3:BypassGovernanceRetention`, delete the locked version with the bypass flag:

```bash
aws s3api delete-object --bucket $B --key report1.txt --version-id $V1 --bypass-governance-retention
```

It succeeds and returns the deleted `VersionId`.

2. Why compliance mode would not allow this: in compliance mode, retention can't be removed or shortened by any user, including the root user, and there is no bypass permission. You would have to wait until `RetainUntilDate`. Governance mode protects against mistakes and most users, while still letting a few trusted admins override it.

## Step 5: Add a legal hold

1. Upload a second object and place a legal hold on it:

```bash
echo "audit record 2" > report2.txt
aws s3api put-object --bucket $B --key report2.txt --body report2.txt
aws s3api put-object-legal-hold --bucket $B --key report2.txt --legal-hold Status=ON
aws s3api get-object-legal-hold --bucket $B --key report2.txt
```

You should see `{"LegalHold": {"Status": "ON"}}`.

2. In the console, open `report2.txt` and look at the **Object Lock legal hold** panel on the **Properties** tab: it shows **On**. A legal hold has no end date. It stays until someone with `s3:PutObjectLegalHold` turns it off, and it applies alongside any retention period.

## Check your work

- Deleting the locked version of `report1.txt` was refused with `AccessDenied`.
- Deleting it with `--bypass-governance-retention` worked.
- `get-object-legal-hold` on `report2.txt` shows `Status` `ON`.

## Clean up

Remove the legal hold, delete every object version and delete marker with the bypass flag, then delete the bucket:

```bash
aws s3api put-object-legal-hold --bucket $B --key report2.txt --legal-hold Status=OFF

aws s3api list-object-versions --bucket $B \
  --query '[Versions[].[Key,VersionId], DeleteMarkers[].[Key,VersionId]][]' --output text |
  while read k v; do
    [ -n "$v" ] && [ "$v" != "None" ] && \
    aws s3api delete-object --bucket $B --key "$k" --version-id "$v" --bypass-governance-retention
  done

aws s3api list-object-versions --bucket $B
aws s3 rb s3://$B
rm -f report1.txt report2.txt
```

The second `list-object-versions` should print no versions or delete markers before `rb` runs. If `rb` says the bucket is not empty, run the loop again. Never use compliance mode in a lab: you cannot delete those objects until the retention ends.
