# Lab: S3 multipart upload and lifecycle rules

**Goal:** upload a large file with multipart upload, see the sign of it in the object's ETag, and add a lifecycle rule that cleans up incomplete uploads and moves old data to cheaper storage.

**Where and cost:** your own AWS account, us-east-1, in AWS CloudShell and the S3 console. About 20 minutes. Storing 200 MB for an hour and a few requests cost well under one US cent. Empty and delete the bucket at the end.

**Before you start:** sign in as your admin identity, check the Region is **US East (N. Virginia)**, and open **AWS CloudShell** from the console toolbar.

## 1. Create a bucket

Bucket names are global, so add something unique:

```bash
BUCKET=lab-multipart-$RANDOM$RANDOM
echo $BUCKET
aws s3 mb s3://$BUCKET --region us-east-1
```

Keep the CloudShell tab open: the `BUCKET` variable is used below.

## 2. Make a 200 MB file and upload it

```bash
dd if=/dev/urandom of=big.bin bs=1M count=200
aws s3 cp big.bin s3://$BUCKET/uploads/big.bin
```

The AWS CLI switches to multipart upload automatically for files over its threshold (8 MB by default) and sends parts in parallel.

## 3. Read the ETag

```bash
aws s3api head-object --bucket $BUCKET --key uploads/big.bin --query '[ContentLength,ETag]' --output text
```

The ETag ends in `-N`, where N is the number of parts (with the CLI's default 8 MB parts, `-25` for 200 MB). An object uploaded in one PUT has a plain ETag with no dash.

## 4. Check for incomplete uploads

```bash
aws s3api list-multipart-uploads --bucket $BUCKET
```

There are none, because the upload finished. An upload that was interrupted and never completed or aborted would be listed here, and its parts would keep costing storage until something removes them.

## 5. Add a lifecycle rule

1. Open the **S3 console**, choose your bucket, and open the **Management** tab.
2. Choose **Create lifecycle rule**. **Rule name:** `lab-tidy`. **Rule scope:** Apply to all objects in the bucket, and tick the acknowledgement.
3. Under **Lifecycle rule actions**, tick:
   - **Transition current versions of objects between storage classes**
   - **Expire current versions of objects**
   - **Delete expired object delete markers or incomplete multipart uploads**
4. **Transition:** **Standard-IA**, **Days after object creation** `30`.
5. **Expire current versions:** **Days after object creation** `365`.
6. **Incomplete multipart uploads:** tick **Delete incomplete multipart uploads**, **Number of days** `1`.
7. Choose **Create rule**.

Read the timeline the console shows at the bottom: day 0 upload, day 30 to Standard-IA, day 365 expire. Rules run once a day, so nothing changes immediately.

## 6. Find the bucket in S3 Storage Lens

1. In the S3 console, open **Storage Lens > Dashboards** and choose **default-account-dashboard**.
2. The free dashboard updates about once a day, so a new bucket may not show until tomorrow. Look at the **Buckets** view and the recommendations, such as buckets without a rule for incomplete multipart uploads.

## Check your work

- `head-object` shows an ETag ending in a part count such as `-25`.
- The bucket's **Management** tab shows `lab-tidy` with three actions: transition to Standard-IA, expire, and delete incomplete multipart uploads.

## Clean up

```bash
aws s3 rm s3://$BUCKET --recursive
aws s3 rb s3://$BUCKET
rm big.bin
```

If you closed CloudShell, empty and delete the bucket in the S3 console instead (**Empty**, then **Delete**).
