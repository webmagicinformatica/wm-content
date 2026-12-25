# Lab: Recover deleted and overwritten files with Amazon S3 versioning and a lifecycle rule

## Goal

Practise a basic backup and recovery pattern: turn on versioning for an S3 bucket, overwrite and delete a file, get both earlier states back, and add a lifecycle rule so old versions don't pile up. You'll see how versioning lowers the data you can lose (your RPO) for mistakes such as a wrong upload or deletion.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in AWS CloudShell and the S3 console in your browser.
- **Time:** about 20 minutes.
- **Cost:** nothing in practice. A few tiny files are well inside the free allowance for S3, and the clean-up removes them.

## Before you start

Sign in to the AWS Management Console and choose a region near you in the Region menu, for example **Asia Pacific (Mumbai)**. Open **CloudShell** (the terminal icon in the top bar) and wait for the prompt.

## 1. Create a bucket and turn on versioning

1. Bucket names are global across all AWS accounts, so add your initials and a random number. Replace `<initials>`, including the angle brackets, with your initials in lowercase (bucket names allow only lowercase letters, numbers and hyphens):

```bash
B=cloudfund-dr-<initials>-$RANDOM
echo $B
aws s3 mb s3://$B
```

It prints `make_bucket: cloudfund-dr-...`. Keep this CloudShell tab open: `$B` exists only in this session. If CloudShell restarts, set it again with `B=<the name it printed>`.

2. Turn on versioning and check it:

```bash
aws s3api put-bucket-versioning --bucket $B --versioning-configuration Status=Enabled
aws s3api get-bucket-versioning --bucket $B
```

The second command prints `"Status": "Enabled"`. From now on, S3 keeps every version of every object instead of replacing it.

## 2. Make mistakes

3. Upload a file, then overwrite it with a wrong version:

```bash
echo "price list v1: 100" > prices.txt
aws s3 cp prices.txt s3://$B/prices.txt
echo "price list WRONG: 0" > prices.txt
aws s3 cp prices.txt s3://$B/prices.txt
aws s3 cp s3://$B/prices.txt -
```

The last command prints the file from S3: `price list WRONG: 0`.

4. List the versions:

```bash
aws s3api list-object-versions --bucket $B --prefix prices.txt --query 'Versions[].{Id:VersionId,Latest:IsLatest,Time:LastModified}' --output table
```

Two versions: the wrong one with `Latest` `True`, and the original with `False`.

5. Now delete the file:

```bash
aws s3 rm s3://$B/prices.txt
aws s3 ls s3://$B/
```

The bucket looks empty. With versioning on, a delete doesn't remove any data: it adds a **delete marker** that hides the object.

## 3. Recover

6. See the delete marker and remove it:

```bash
aws s3api list-object-versions --bucket $B --prefix prices.txt --query 'DeleteMarkers[].{Id:VersionId,Latest:IsLatest}' --output table
MARKER=$(aws s3api list-object-versions --bucket $B --prefix prices.txt --query 'DeleteMarkers[0].VersionId' --output text)
aws s3api delete-object --bucket $B --key prices.txt --version-id $MARKER
aws s3 cp s3://$B/prices.txt -
```

Deleting the marker brings the latest version back: `price list WRONG: 0`.

7. Restore the good version by copying it on top, which makes it the newest version:

```bash
GOOD=$(aws s3api list-object-versions --bucket $B --prefix prices.txt --query 'Versions[?IsLatest==`false`].VersionId | [0]' --output text)
aws s3api copy-object --bucket $B --key prices.txt --copy-source "$B/prices.txt?versionId=$GOOD"
aws s3 cp s3://$B/prices.txt -
```

It prints `price list v1: 100`. The wrong version still exists as an older version, so nothing is lost either way.

8. Look at the same thing in the console: open **S3**, select your bucket, and turn on **Show versions** above the object list. You see three versions of `prices.txt`.

## 4. Keep old versions in check

9. Versions are stored and billed like any object. Add a lifecycle rule that deletes non-current versions after a day:

```bash
cat > lifecycle.json <<'JSON'
{
  "Rules": [
    {
      "ID": "expire-old-versions",
      "Status": "Enabled",
      "Filter": {},
      "NoncurrentVersionExpiration": { "NoncurrentDays": 1 }
    }
  ]
}
JSON
aws s3api put-bucket-lifecycle-configuration --bucket $B --lifecycle-configuration file://lifecycle.json
aws s3api get-bucket-lifecycle-configuration --bucket $B
```

The rule prints back. In the console, the bucket's **Management** tab lists it under **Lifecycle rules**. Real teams keep old versions for weeks, and copy important buckets to a second region with replication for disaster recovery.

## Check your work

- `get-bucket-versioning` shows `Enabled`.
- `prices.txt` was deleted and came back, and now reads `price list v1: 100`.
- The bucket has a lifecycle rule `expire-old-versions`.

## Clean up

A versioned bucket can be deleted only when every version is gone. In the S3 console:

1. Select the bucket > **Empty**, type `permanently delete`, and confirm. This removes all versions and delete markers.
2. Select the bucket > **Delete**, type the bucket name, and confirm.

In CloudShell, run `rm prices.txt lifecycle.json`.

## Troubleshooting

- **`make_bucket failed ... BucketAlreadyExists`.** Someone else has that name. Run step 1 again for a new random number.
- **`$B` is empty, or commands say `Invalid bucket name ""`.** CloudShell restarted. Set `B=` to your bucket's name again.
- **Step 7 prints `None`.** Run step 4's list again: you need a version with `Latest` `False`. If you uploaded only once, upload the wrong version again (step 3) and repeat.
