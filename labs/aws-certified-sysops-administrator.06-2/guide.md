# Lab: S3 versioning and Cross-Region Replication

**Goal:** see versioning protect an object from an overwrite and a delete, then replicate a bucket to another Region and check the replication status.

**Where and cost:** your own AWS account, buckets in us-east-1 and us-west-2, in AWS CloudShell and the S3 console. About 20 minutes. A few tiny objects and their replication cost well under one US cent. Empty and delete both buckets at the end.

**Before you start:** sign in as your admin identity, check the console Region is **US East (N. Virginia)**, and open **AWS CloudShell**.

## 1. Create two versioned buckets

```bash
SUFFIX=$RANDOM$RANDOM
SRC=lab-src-$SUFFIX
DST=lab-dst-$SUFFIX
aws s3 mb s3://$SRC --region us-east-1
aws s3 mb s3://$DST --region us-west-2
aws s3api put-bucket-versioning --bucket $SRC --versioning-configuration Status=Enabled
aws s3api put-bucket-versioning --bucket $DST --versioning-configuration Status=Enabled
echo $SRC $DST
```

Keep the CloudShell tab open: `SRC` and `DST` are used below.

## 2. Overwrite an object and list its versions

```bash
echo "first draft" > notes.txt
aws s3 cp notes.txt s3://$SRC/notes.txt
echo "second draft" > notes.txt
aws s3 cp notes.txt s3://$SRC/notes.txt
aws s3api list-object-versions --bucket $SRC --prefix notes.txt \
  --query 'Versions[].[VersionId,IsLatest,LastModified]' --output table
```

Two versions are listed; only the newest has `IsLatest` true. The first draft is still there.

## 3. Delete it and bring it back

```bash
aws s3 rm s3://$SRC/notes.txt
aws s3 ls s3://$SRC/
aws s3api list-object-versions --bucket $SRC --prefix notes.txt \
  --query 'DeleteMarkers[].[VersionId,IsLatest]' --output text
```

The object no longer appears in a normal listing, because a **delete marker** is now the current version. Remove the marker to restore it:

```bash
MARKER=$(aws s3api list-object-versions --bucket $SRC --prefix notes.txt \
  --query 'DeleteMarkers[0].VersionId' --output text)
aws s3api delete-object --bucket $SRC --key notes.txt --version-id $MARKER
aws s3 cp s3://$SRC/notes.txt -
```

It prints `second draft`. You can see the same thing in the console with **Show versions** turned on.

## 4. Add a replication rule

1. In the **S3 console**, open the source bucket (`lab-src-...`) and the **Management** tab.
2. Under **Replication rules**, choose **Create replication rule**.
3. **Replication rule name:** `to-us-west-2`. **Status:** Enabled.
4. **Source bucket:** Apply to all objects in the bucket.
5. **Destination:** Choose a bucket in this account, and browse to `lab-dst-...`.
6. **IAM role:** Create new role.
7. Leave the other options off (no RTC, no delete marker replication), and choose **Save**.
8. When asked whether to replicate existing objects, choose **No, do not replicate existing objects**. (That would start an S3 Batch Replication job.)

## 5. Upload a new object and check it replicates

```bash
echo "replicate me" > report.txt
aws s3 cp report.txt s3://$SRC/report.txt
sleep 30
aws s3api head-object --bucket $SRC --key report.txt --query ReplicationStatus
aws s3api head-object --bucket $DST --key report.txt --query ReplicationStatus
```

The source shows `PENDING`, then `COMPLETED` (run the first command again if needed); the destination copy shows `REPLICA`. `notes.txt` doesn't appear in the destination, because only objects uploaded after the rule replicate.

## Check your work

- `notes.txt` came back after you removed its delete marker.
- `report.txt` shows replication status **COMPLETED** on the source and **REPLICA** in `lab-dst-...`.

## Clean up

1. **S3 console:** delete the replication rule from the source bucket's **Management** tab.
2. Empty both buckets, all versions included: select each bucket, choose **Empty**, type `permanently delete`, and confirm. Then **Delete** each bucket.
3. **IAM > Roles:** delete the role the console created (its name starts with `s3crr_role_for_lab-src`).
4. In CloudShell: `rm notes.txt report.txt`.
