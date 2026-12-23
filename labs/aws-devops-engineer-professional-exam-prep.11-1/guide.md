# Lab: Back up a DynamoDB table with AWS Backup and copy it to a second Region

**Goal:** Protect a DynamoDB table with an AWS Backup plan that copies every recovery point to a vault in a second Region, then prove the copy works by restoring the table in that Region.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, US East (N. Virginia) `us-east-1` and US West (Oregon) `us-west-2`. About 30 minutes. Cents for a tiny backup, a cross-Region copy and a restore. Check the current AWS Backup pricing page.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**.
- Open **AWS Backup > Settings**. Under **Advanced features for Amazon DynamoDB backups**, check that the features are enabled; cross-Region copies of DynamoDB backups need them. Choose **Enable** if not.

## Step 1: Create the table and five items

In **CloudShell**:

```bash
aws dynamodb create-table --region us-east-1 --table-name dop-dr-items \
  --attribute-definitions AttributeName=id,AttributeType=S --key-schema AttributeName=id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST
aws dynamodb wait table-exists --region us-east-1 --table-name dop-dr-items
for i in 1 2 3 4 5; do
  aws dynamodb put-item --region us-east-1 --table-name dop-dr-items --item "{\"id\":{\"S\":\"item-$i\"},\"note\":{\"S\":\"backup test $i\"}}"
done
aws dynamodb scan --region us-east-1 --table-name dop-dr-items --select COUNT --query Count
```

The last command prints `5`.

## Step 2: Create the two vaults

```bash
aws backup create-backup-vault --region us-east-1 --backup-vault-name dop-vault-east
aws backup create-backup-vault --region us-west-2 --backup-vault-name dop-vault-west
```

In the console the same is **AWS Backup > Vaults > Create new vault**, once in each Region. Both use the default AWS managed key for encryption.

## Step 3: Create the backup plan

1. In us-east-1, open **AWS Backup > Backup plans > Create backup plan**, **Build a new plan**, Backup plan name `dop-plan`.
2. Backup rule: name `daily`, Backup vault `dop-vault-east`, Backup frequency **Daily**, Retention period `7` days.
3. **Copy to destination**: Region **US West (Oregon)**, vault `dop-vault-west`, retention `7` days.
4. **Create plan**.
5. On the plan page, **Assign resources**: name `dop-table`, IAM role **Default role**, **Include specific resource types**, type **DynamoDB**, Table name `dop-dr-items`. **Assign resources**.

Choosing **Default role** creates `AWSBackupDefaultServiceRole` if it does not exist. The assignment selects the table by its ARN.

## Step 4: Take a backup now and copy it

You do not want to wait for the daily window, so start a job by hand:

1. **Protected resources > Create on-demand backup**. Resource type **DynamoDB**, Table `dop-dr-items`, **Create backup now**, Retention `7` days, vault `dop-vault-east`, IAM role **Default role**. **Create on-demand backup**.
2. Open **Jobs > Backup jobs** and wait until the job shows **Completed**, usually a few minutes.
3. Open **Vaults > dop-vault-east**, select the new recovery point, choose **Actions > Copy**. Destination Region **US West (Oregon)**, vault `dop-vault-west`, retention `7` days, IAM role **Default role**. **Copy**.
4. Watch **Jobs > Copy jobs** until the job is **Completed**.

CLI fallback for the copy:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
RP=$(aws backup list-recovery-points-by-backup-vault --region us-east-1 --backup-vault-name dop-vault-east --query 'RecoveryPoints[0].RecoveryPointArn' --output text)
aws backup start-copy-job --region us-east-1 --source-backup-vault-name dop-vault-east --recovery-point-arn "$RP" \
  --destination-backup-vault-arn arn:aws:backup:us-west-2:$ACCOUNT:backup-vault:dop-vault-west \
  --iam-role-arn arn:aws:iam::$ACCOUNT:role/service-role/AWSBackupDefaultServiceRole --lifecycle DeleteAfterDays=7
```

## Step 5: Restore in us-west-2

1. Switch the console Region to **US West (Oregon)**.
2. Open **AWS Backup > Vaults > dop-vault-west**, select the copied recovery point, **Actions > Restore**.
3. New table name `dop-dr-items-restored`, keep the other defaults, Restore role **Default role**. **Restore backup**.
4. When **Jobs > Restore jobs** shows **Completed**, check the data:

```bash
aws dynamodb scan --region us-west-2 --table-name dop-dr-items-restored --select COUNT --query Count
aws dynamodb get-item --region us-west-2 --table-name dop-dr-items-restored --key '{"id":{"S":"item-3"}}'
```

The first command prints `5` and the second returns `backup test 3`.

## Step 6: Note the RPO

Write down the answers in your notes:

- **RPO of this plan:** up to 24 hours. A daily backup means a failure just before the next backup loses almost a day of writes.
- **How to shorten it:** run backups more often (for example every hour); turn on DynamoDB point-in-time recovery, which lets you restore the table to any second inside its recovery window (up to 35 days); or, for the lowest RPO across Regions, use a DynamoDB global table, which replicates continuously.
- **RTO:** the restore you just ran is part of your recovery time, so note how long it took.

## Check your work

- `dop-vault-east` and `dop-vault-west` each hold a recovery point for `dop-dr-items`.
- `dop-dr-items-restored` in us-west-2 holds the five items.

## Clean up

1. Delete the tables:

```bash
aws dynamodb delete-table --region us-west-2 --table-name dop-dr-items-restored
aws dynamodb delete-table --region us-east-1 --table-name dop-dr-items
```

2. In **AWS Backup > Vaults**, open each vault in its Region, select every recovery point (including any the plan's daily rule created, if it ran) and choose **Actions > Delete**.
3. Delete both vaults (**Delete vault**); a vault must be empty first.
4. In us-east-1, open `dop-plan`, delete the resource assignment `dop-table`, then **Delete** the plan.
5. Keep `AWSBackupDefaultServiceRole`; it is harmless and AWS Backup reuses it.
