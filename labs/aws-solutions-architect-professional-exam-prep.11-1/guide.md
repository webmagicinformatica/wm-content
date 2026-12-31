# Lab: Move data with AWS DataSync: filters, verification and an incremental re-run

## Goal

Copy a folder of files from one S3 bucket to another with **AWS DataSync**, the way a migration wave moves file shares and object stores: an include filter, integrity verification, task logs, and a second run that copies only what changed.

## Where and cost

- Your own AWS account: the AWS DataSync console and AWS CloudShell in us-east-1.
- About 30 minutes.
- Cost: under US$0.01. DataSync in Basic mode charges per GB copied (about US$0.0125 per GB in us-east-1 at the time of writing; check the DataSync pricing page), and you copy a few hundred KB. Add a few S3 requests. No DataSync agent is needed between S3 buckets.

## Before you start

- Watch the lessons "Planning a large migration: discovery, portfolio assessment, the 7 Rs and migration waves" and "Moving data: AWS DataSync, AWS Transfer Family, AWS Snow Family and AWS Storage Gateway".
- Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: Create a source with files to move and files to leave

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
SRC=sap-ds-source-$ACCOUNT; DST=sap-ds-target-$ACCOUNT
aws s3 mb s3://$SRC; aws s3 mb s3://$DST
mkdir -p share/reports share/tmp
for i in $(seq 1 20); do head -c 10000 /dev/urandom > share/reports/report-$i.bin; done
for i in 1 2 3; do echo "scratch $i" > share/tmp/scratch-$i.txt; done
aws s3 cp share s3://$SRC/share/ --recursive --only-show-errors
aws s3 ls s3://$SRC/share/ --recursive | wc -l
```

The count is `23`: 20 reports to migrate and 3 scratch files to leave behind.

## Step 2: Create the task in the console

1. Open **AWS DataSync > Tasks > Create task**.
2. **Configure source location**: **Create a new location**. Location type **Amazon S3**. S3 bucket: `sap-ds-source-...`. Folder: `/share/`. IAM role: **Autogenerate**. Choose **Next**.
3. **Configure destination location**: **Create a new location**, **Amazon S3**, bucket `sap-ds-target-...`, storage class **Standard**, folder `/migrated/`, IAM role **Autogenerate**. Choose **Next**.
4. **Configure settings**:
   - Task mode: **Basic**. Name: `sap-share-wave1`.
   - **Data transfer configuration**: transfer only data that has changed (the default). Add an **include** pattern `/reports/*`.
   - **Verification**: verify only the data transferred.
   - **Task logging**: log level **Log basic information about transfers**, CloudWatch log group **Autogenerate**.
   - Leave **Schedule** off. Choose **Next**, then **Create task**.

Console labels change from time to time; if yours differ, follow **Creating a task** in the DataSync User Guide.

## Step 3: Run wave 1

1. On the task page choose **Start > Start with defaults**.
2. Open the execution (**History** tab). It moves through **Launching**, **Preparing**, **Transferring**, **Verifying** and **Success** in a few minutes.
3. Read the execution's summary: **20** files transferred, and data verified.

In CloudShell:

```bash
aws s3 ls s3://$DST/migrated/ --recursive | wc -l
aws s3 ls s3://$DST/migrated/ --recursive | grep -c tmp
```

The first count is `20` (DataSync may also list a folder object, which makes it `21`); the second is `0`: the scratch files were filtered out.

## Step 4: Change the source and run again

Simulate users still working during the migration: change two reports and add one.

```bash
head -c 10000 /dev/urandom > share/reports/report-1.bin
head -c 10000 /dev/urandom > share/reports/report-2.bin
head -c 10000 /dev/urandom > share/reports/report-21.bin
aws s3 cp share/reports s3://$SRC/share/reports/ --recursive --only-show-errors --exclude "*" \
  --include "report-1.bin" --include "report-2.bin" --include "report-21.bin"
```

Start the task again (**Start > Start with defaults**). When it succeeds, the summary shows only **3** files transferred: DataSync compares source and destination and copies only new and changed data. This is how a migration wave works in practice: a bulk copy days ahead, incremental runs to catch up, then a short final run during the cut-over window.

## Step 5: Read the task log

Open the task's CloudWatch log group (**Task logging** on the task page links to it, its name starts with `/aws/datasync`). The latest log stream lists the transferred and verified files. Logs at this level are what you keep as migration evidence.

## Check your work

- Wave 1 copied 20 reports and none of the scratch files, and verification passed.
- The second run copied exactly 3 files.
- You found the transfers in the task log.

For moving data across Regions or accounts, DataSync can also use an S3 location in another Region or account; for continuous replication of new objects, S3 Replication is often the better tool, and for large offline moves with no network, AWS Data Transfer Terminal or a partner device (AWS Snowball Edge is no longer offered to new customers, though exam questions may still mention it).

## Clean up

1. **DataSync > Tasks**: delete `sap-share-wave1`. **DataSync > Locations**: delete both S3 locations.
2. In CloudShell:

```bash
aws s3 rb s3://$SRC --force; aws s3 rb s3://$DST --force; rm -rf share
```

3. **IAM > Roles**: delete the two roles DataSync generated (names start with `AWSDataSyncS3BucketAccess-sap-ds-`).
4. **CloudWatch > Log groups**: delete the task's `/aws/datasync` log group.

## Troubleshooting

- **The execution fails in Preparing with an access error:** the autogenerated role was not ready; start the task again after a minute.
- **The scratch files were copied too:** the include pattern is relative to the source folder; it must be `/reports/*`, not `/share/reports/*`.
- **The second run copied all 21 files:** you changed the task's settings or destination folder between runs; incremental copying compares with what is already in the destination.
