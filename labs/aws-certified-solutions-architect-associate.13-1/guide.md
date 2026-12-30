# Lab: Move data between buckets with AWS DataSync, then sync only the changes

**Goal:** use **AWS DataSync** to copy a folder of files from one S3 bucket to another with a **task**: source and destination **locations**, a filter, and data verification. Then change a few files and run the task again, so that DataSync copies only what changed. The same pattern moves data from on-premises NFS or SMB file servers (through a DataSync agent) and from other clouds into AWS.

**Where and cost:** your own AWS account, in AWS CloudShell and the DataSync console, Region us-east-1. About 25 minutes. DataSync charges US$0.0125 per GB copied in Basic mode, plus S3 requests on both buckets; a few KB of files cost far under a cent on your credits. Delete the buckets at the end.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell** from the top bar. Use one CloudShell tab for the whole lab.

## Part 1: Two buckets and some files

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
SRC=saa-lab-ds-src-$ACCOUNT_ID
DST=saa-lab-ds-dst-$ACCOUNT_ID
aws s3 mb s3://$SRC && aws s3 mb s3://$DST
mkdir -p ds-data/reports ds-data/tmp
for i in 1 2 3 4 5; do echo "report $i, version 1" > ds-data/reports/r$i.csv; done
echo "scratch" > ds-data/tmp/scratch.log
aws s3 sync ds-data s3://$SRC/data/ --quiet
aws s3 ls s3://$SRC --recursive | wc -l
```

Output: `6` objects: five reports and one scratch file you'll exclude.

## Part 2: A role for DataSync, and two locations

DataSync reaches each bucket through a role you give it:

```bash
cat > ds-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "datasync.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
cat > ds-access.json <<EOF
{"Version": "2012-10-17", "Statement": [
  {"Effect": "Allow", "Action": ["s3:GetBucketLocation", "s3:ListBucket", "s3:ListBucketMultipartUploads"],
   "Resource": ["arn:aws:s3:::$SRC", "arn:aws:s3:::$DST"]},
  {"Effect": "Allow", "Action": ["s3:AbortMultipartUpload", "s3:DeleteObject", "s3:GetObject", "s3:GetObjectTagging",
     "s3:ListMultipartUploadParts", "s3:PutObject", "s3:PutObjectTagging"],
   "Resource": ["arn:aws:s3:::$SRC/*", "arn:aws:s3:::$DST/*"]}
]}
EOF
ROLE_ARN=$(aws iam create-role --role-name saa-lab-datasync --assume-role-policy-document file://ds-trust.json \
  --query Role.Arn --output text)
aws iam put-role-policy --role-name saa-lab-datasync --policy-name buckets --policy-document file://ds-access.json
sleep 10
SRC_LOC=$(aws datasync create-location-s3 --s3-bucket-arn arn:aws:s3:::$SRC --subdirectory /data \
  --s3-config BucketAccessRoleArn=$ROLE_ARN --query LocationArn --output text)
DST_LOC=$(aws datasync create-location-s3 --s3-bucket-arn arn:aws:s3:::$DST --subdirectory /archive \
  --s3-config BucketAccessRoleArn=$ROLE_ARN --query LocationArn --output text)
echo "$SRC_LOC $DST_LOC"
```

A **location** is one end of a transfer: an S3 bucket and folder here. It could also be an NFS or SMB share, HDFS, Amazon EFS, an FSx file system, or another cloud's object storage.

## Part 3: A task with a filter, and its first run

```bash
TASK=$(aws datasync create-task --name saa-lab-reports --source-location-arn $SRC_LOC \
  --destination-location-arn $DST_LOC \
  --excludes FilterType=SIMPLE_PATTERN,Value=/tmp \
  --options VerifyMode=ONLY_FILES_TRANSFERRED,OverwriteMode=ALWAYS,TransferMode=CHANGED \
  --query TaskArn --output text)
run() {
  EXEC=$(aws datasync start-task-execution --task-arn $TASK --query TaskExecutionArn --output text)
  until s=$(aws datasync describe-task-execution --task-execution-arn $EXEC --query Status --output text); \
    [ "$s" = SUCCESS ] || [ "$s" = ERROR ]; do echo $s; sleep 15; done
  aws datasync describe-task-execution --task-execution-arn $EXEC \
    --query '[Status, FilesTransferred, BytesTransferred, FilesVerified]' --output text
}
run
aws s3 ls s3://$DST --recursive
```

The status goes through `LAUNCHING`, `PREPARING`, `TRANSFERRING` and `VERIFYING`, then `SUCCESS` with the counts. In Basic mode the file counters include folders, so you see a number such as `7`: the five reports plus the folders `/` and `/reports`. The destination lists `archive/reports/r1.csv` to `r5.csv` (plus empty folder objects ending in `/`, which is how DataSync writes folders to S3), and no `tmp/` folder: the **exclude filter** skipped it.

The options you set:

- **`TransferMode=CHANGED`** compares source and destination and copies only new or changed files.
- **`VerifyMode=ONLY_FILES_TRANSFERRED`** checks each copied file with a checksum.
- **`OverwriteMode=ALWAYS`** replaces changed files in the destination.

## Part 4: Change a few files and run again

```bash
echo "report 2, version 2" > ds-data/reports/r2.csv
echo "report 6, version 1" > ds-data/reports/r6.csv
aws s3 sync ds-data s3://$SRC/data/ --quiet
run
aws s3 cp s3://$DST/archive/reports/r2.csv -
```

Output: `SUCCESS` with a much smaller count than the first run (the two files plus a folder or two): only the changed `r2.csv` and the new `r6.csv` were copied, and `r2.csv` in the destination now says `version 2`. This is how a migration usually runs: one big initial copy while the old system is still in use, then short incremental runs, and a final run during a brief cut-over window. A task can also run on a **schedule**.

In the console, open **AWS DataSync**, **Tasks**, `saa-lab-reports`: the **History** tab shows both executions, with files and bytes transferred and the throughput. The **Configuration** tab shows the locations, the filter and the options.

| Service | Use it to |
|---|---|
| AWS DataSync | copy and sync files online, one-off or scheduled, from file servers, object storage or AWS storage |
| AWS Transfer Family | give partners SFTP, FTPS or FTP access straight into S3 or EFS |
| AWS Snowball Edge | move very large data sets offline when the network is too slow (existing customers only; no longer offered to new customers) |
| AWS Storage Gateway | keep using local file, volume or tape protocols with storage in AWS |

## Check your work

- The first run transferred and verified the 5 reports (the count also includes folders) and skipped `tmp/`.
- The second run transferred only the 2 changed or new files (plus folders), and `r2.csv` in the destination is version 2.

## Clean up

```bash
aws datasync delete-task --task-arn $TASK
aws datasync delete-location --location-arn $SRC_LOC
aws datasync delete-location --location-arn $DST_LOC
aws s3 rb s3://$SRC --force
aws s3 rb s3://$DST --force
aws iam delete-role-policy --role-name saa-lab-datasync --policy-name buckets
aws iam delete-role --role-name saa-lab-datasync
rm -rf ds-data ds-trust.json ds-access.json
```

## Troubleshooting

- **`create-location-s3` fails with an error about assuming the role**: the role is a few seconds old; wait 10 seconds and run it again.
- **The execution ends with `ERROR`**: read the reason with `aws datasync describe-task-execution --task-execution-arn $EXEC --query Result`; a missing S3 permission in `ds-access.json` is the usual cause.
- **`tmp/scratch.log` appears in the destination**: the filter didn't match; the exclude path is relative to the source location (`/tmp`), not the bucket.
- **The second run copies all files again**: check the task options with `aws datasync describe-task --task-arn $TASK --query Options.TransferMode`; it should be `CHANGED`.
