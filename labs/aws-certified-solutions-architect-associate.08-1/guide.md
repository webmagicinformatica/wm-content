# Lab: Version an S3 bucket, add a lifecycle rule and recover a deleted file

**Goal:** turn on versioning for an S3 bucket, keep two versions of a file, recover the file after deleting it, and add a lifecycle rule that tiers current versions, expires old versions and cleans up failed uploads.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region us-east-1. About 20 minutes. Cost: effectively nothing; you store two tiny files for a few minutes.

**Before you start:** sign in as your admin identity, switch the console to **US East (N. Virginia) us-east-1**, and open AWS CloudShell from the console toolbar.

## Part 1: Create a versioned bucket

1. Open the **Amazon S3** console and choose **Create bucket**.
2. **Bucket type:** `General purpose`. **Bucket name:** `saa-lab-<your initials>-<random digits>`, for example `saa-lab-ak-48213`. Names are global, so pick digits nobody else is likely to use.
3. Keep **Object Ownership** as **ACLs disabled** and **Block all public access** turned on.
4. Under **Bucket Versioning**, choose **Enable**. Keep default encryption (**SSE-S3**). Choose **Create bucket**.
5. In CloudShell, save the name for later commands and confirm versioning:

```bash
BUCKET=saa-lab-ak-48213   # your bucket name
aws s3api get-bucket-versioning --bucket "$BUCKET"
```

The output is `{"Status": "Enabled"}`.

## Part 2: Upload two versions of one file

6. Create a file and upload it, then change it and upload it again with the same name:

```bash
echo "Quarterly report: draft" > report.txt
aws s3 cp report.txt "s3://$BUCKET/report.txt"
echo "Quarterly report: final" > report.txt
aws s3 cp report.txt "s3://$BUCKET/report.txt"
```

Each command prints an `upload:` line.

7. List the versions:

```bash
aws s3api list-object-versions --bucket "$BUCKET" --prefix report.txt \
  --query "Versions[].{Id: VersionId, Latest: IsLatest, Size: Size}"
```

You see two entries: the newer one with `"Latest": true` and the older one with `"Latest": false`. In the console, open the bucket and turn on **Show versions** to see the same two versions of `report.txt`.

## Part 3: Delete the file and bring it back

8. In the console, turn **Show versions** off. Select `report.txt`, choose **Delete**, type `delete` and choose **Delete objects**. The bucket now looks empty.
9. Turn **Show versions** on. `report.txt` has three rows: a **Delete marker** on top and the two versions below it.
10. Check the same in CloudShell:

```bash
aws s3api list-object-versions --bucket "$BUCKET" --prefix report.txt \
  --query "{Versions: Versions[].VersionId, DeleteMarkers: DeleteMarkers[].VersionId}"
```

The output shows two version IDs and one delete marker ID.

11. With **Show versions** on, select only the row whose type is **Delete marker**, choose **Delete**, type `permanently delete` and confirm.
12. Turn **Show versions** off: `report.txt` is back. Check its content:

```bash
aws s3 cp "s3://$BUCKET/report.txt" -
```

It prints `Quarterly report: final`.

CLI alternative for steps 8 and 11:

```bash
aws s3 rm "s3://$BUCKET/report.txt"
MARKER=$(aws s3api list-object-versions --bucket "$BUCKET" --prefix report.txt \
  --query "DeleteMarkers[?IsLatest].VersionId" --output text)
aws s3api delete-object --bucket "$BUCKET" --key report.txt --version-id "$MARKER"
```

## Part 4: Add a lifecycle rule

13. Open the bucket's **Management** tab and choose **Create lifecycle rule**.
14. **Lifecycle rule name:** `saa-lab-rule`. **Choose a rule scope:** **Apply to all objects in the bucket**, and tick the acknowledgement box.
15. Under **Lifecycle rule actions**, tick:
    - **Move current versions of objects between storage classes**
    - **Permanently delete noncurrent versions of objects**
    - **Delete expired object delete markers or incomplete multipart uploads**
16. For the transition: **Choose storage class transitions:** `Standard-IA`, **Days after object creation:** `30`. If the console warns about transition costs for small objects, tick the acknowledgement.
17. For noncurrent versions: **Days after objects become noncurrent:** `60`. Leave **Number of newer versions to retain** empty.
18. Tick **Delete incomplete multipart uploads** and set **Number of days** to `7`.
19. Review the timeline the console draws, then choose **Create rule**.

CLI alternative for steps 13 to 19 (it replaces any existing lifecycle configuration):

```bash
cat > lifecycle.json <<'JSON'
{
  "Rules": [{
    "ID": "saa-lab-rule",
    "Status": "Enabled",
    "Filter": {},
    "Transitions": [{"Days": 30, "StorageClass": "STANDARD_IA"}],
    "NoncurrentVersionExpiration": {"NoncurrentDays": 60},
    "AbortIncompleteMultipartUpload": {"DaysAfterInitiation": 7}
  }]
}
JSON
aws s3api put-bucket-lifecycle-configuration --bucket "$BUCKET" --lifecycle-configuration file://lifecycle.json
```

## Part 5: Check the rule

20. Read the configuration back:

```bash
aws s3api get-bucket-lifecycle-configuration --bucket "$BUCKET"
```

The rule `saa-lab-rule` is `Enabled` and lists three actions: a `Transitions` entry with `"Days": 30` and `"StorageClass": "STANDARD_IA"`, `NoncurrentVersionExpiration` with `"NoncurrentDays": 60`, and `AbortIncompleteMultipartUpload` with `"DaysAfterInitiation": 7`. (If you used the console, a delete marker clean-up setting may also appear, depending on what you ticked.)

## Check your work

- In step 10, `list-object-versions` showed two versions and a delete marker.
- After removing the delete marker, `report.txt` is back with the content `Quarterly report: final`.
- `get-bucket-lifecycle-configuration` lists the transition to Standard-IA after 30 days, noncurrent version expiry after 60 days and the abort of incomplete multipart uploads after 7 days.

## Clean up

No later lab uses this bucket. A versioned bucket can only be deleted when every version and delete marker is gone.

1. In the S3 console, select the bucket and choose **Empty**. Type `permanently delete` and choose **Empty**. This removes all versions and delete markers.
2. Select the bucket again, choose **Delete**, type the bucket name and choose **Delete bucket**.
3. In CloudShell, remove the local files: `rm -f report.txt lifecycle.json`.

CLI alternative for steps 1 and 2 (this bucket holds only a few versions):

```bash
aws s3api delete-objects --bucket "$BUCKET" --delete "$(aws s3api list-object-versions --bucket "$BUCKET" \
  --query '{Objects: [Versions, DeleteMarkers][].{Key: Key, VersionId: VersionId}}' --output json)"
aws s3api delete-bucket --bucket "$BUCKET"
```

`aws s3 ls | grep saa-lab` then shows no lab bucket.
