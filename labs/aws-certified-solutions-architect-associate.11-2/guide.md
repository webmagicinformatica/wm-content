# Lab: Protect a DynamoDB table with AWS Backup and restore it

**Goal:** set up **AWS Backup** the way an organisation would: a backup **vault**, a **backup plan** with a schedule and a retention rule, and a **tag-based selection** so that every resource tagged `backup=daily` is included. Then take an on-demand backup, "lose" data, and **restore** the table from its recovery point to a new table.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS Backup console, Region us-east-1. About 30 minutes. Backups of a table holding a few items are charged per GB-month, a tiny fraction of a cent, and the restore is charged per GB restored, also a fraction of a cent. DynamoDB on-demand requests for a few items are covered by your Free Tier credits. Delete the recovery points at the end.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell** from the top bar. Use one CloudShell tab for the whole lab.

## Part 1: A table with data and a tag

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
TABLE_ARN=$(aws dynamodb create-table --table-name saa-lab-inventory --billing-mode PAY_PER_REQUEST \
  --attribute-definitions AttributeName=sku,AttributeType=S --key-schema AttributeName=sku,KeyType=HASH \
  --tags Key=backup,Value=daily --query TableDescription.TableArn --output text)
aws dynamodb wait table-exists --table-name saa-lab-inventory
for s in A-100:12 B-200:5 C-300:40; do
  aws dynamodb put-item --table-name saa-lab-inventory \
    --item "{\"sku\":{\"S\":\"${s%%:*}\"},\"stock\":{\"N\":\"${s##*:}\"}}"
done
aws dynamodb scan --table-name saa-lab-inventory --select COUNT --query Count
```

Output: `3`. The tag `backup=daily` is what the backup plan will look for.

## Part 2: A role, a vault and a plan

```bash
cat > backup-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "backup.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
ROLE_ARN=$(aws iam create-role --role-name saa-lab-backup --assume-role-policy-document file://backup-trust.json \
  --query Role.Arn --output text)
for p in AWSBackupServiceRolePolicyForBackup AWSBackupServiceRolePolicyForRestores; do
  aws iam attach-role-policy --role-name saa-lab-backup --policy-arn arn:aws:iam::aws:policy/service-role/$p
done
aws backup create-backup-vault --backup-vault-name saa-lab-vault --query BackupVaultArn --output text
cat > plan.json <<'EOF'
{"BackupPlanName": "saa-lab-daily",
 "Rules": [{
   "RuleName": "daily-0500-utc",
   "TargetBackupVaultName": "saa-lab-vault",
   "ScheduleExpression": "cron(0 5 * * ? *)",
   "StartWindowMinutes": 60,
   "CompletionWindowMinutes": 180,
   "Lifecycle": {"DeleteAfterDays": 7}
 }]}
EOF
PLAN=$(aws backup create-backup-plan --backup-plan file://plan.json --query BackupPlanId --output text)
aws backup create-backup-selection --backup-plan-id $PLAN --backup-selection \
  "{\"SelectionName\": \"tagged-daily\", \"IamRoleArn\": \"$ROLE_ARN\",
    \"ListOfTags\": [{\"ConditionType\": \"STRINGEQUALS\", \"ConditionKey\": \"backup\", \"ConditionValue\": \"daily\"}]}" \
  --query SelectionId --output text
```

What you built:

- The **vault** holds recovery points and has its own access policy and encryption key. **Vault Lock** can make a vault write-once (no one, not even root, can delete recovery points early), which is how you protect backups from ransomware or a compromised admin.
- The **plan** runs every day at 05:00 UTC and keeps each backup for 7 days. A rule can also **copy** each backup to a vault in another Region or account, for disaster recovery.
- The **selection** says *what* to back up: every resource with the tag `backup=daily`, of any supported service. New resources with the tag are protected automatically.

## Part 3: Take an on-demand backup

You don't want to wait until 05:00, so start a backup now with the same role and vault:

```bash
JOB=$(aws backup start-backup-job --backup-vault-name saa-lab-vault --resource-arn $TABLE_ARN \
  --iam-role-arn $ROLE_ARN --query BackupJobId --output text)
until s=$(aws backup describe-backup-job --backup-job-id $JOB --query State --output text); \
  [ "$s" = COMPLETED ] || [ "$s" = FAILED ] || [ "$s" = ABORTED ] || [ "$s" = EXPIRED ]; do echo $s; sleep 20; done; echo $s
RP=$(aws backup describe-backup-job --backup-job-id $JOB --query RecoveryPointArn --output text)
echo $RP
```

The state goes `CREATED`, `RUNNING`, then `COMPLETED`, usually within a few minutes. `RP` is the **recovery point** ARN.

## Part 4: Lose data, then restore

Simulate an accident: delete an item, and change another.

```bash
aws dynamodb delete-item --table-name saa-lab-inventory --key '{"sku": {"S": "B-200"}}'
aws dynamodb update-item --table-name saa-lab-inventory --key '{"sku": {"S": "A-100"}}' \
  --update-expression "SET stock = :z" --expression-attribute-values '{":z": {"N": "0"}}'
aws dynamodb scan --table-name saa-lab-inventory --select COUNT --query Count
```

Output: `2`. Restore the recovery point to a **new** table. AWS Backup never overwrites the original; you compare, then switch or copy back:

```bash
aws backup get-recovery-point-restore-metadata --backup-vault-name saa-lab-vault --recovery-point-arn $RP \
  --query RestoreMetadata --output json > meta.json
python3 -c "import json; m=json.load(open('meta.json')); m['targetTableName']='saa-lab-inventory-restored'; json.dump(m, open('meta.json','w'))"
RJOB=$(aws backup start-restore-job --recovery-point-arn $RP --iam-role-arn $ROLE_ARN \
  --metadata file://meta.json --query RestoreJobId --output text)
until s=$(aws backup describe-restore-job --restore-job-id $RJOB --query Status --output text); \
  [ "$s" = COMPLETED ] || [ "$s" = FAILED ] || [ "$s" = ABORTED ]; do echo $s; sleep 20; done; echo $s
aws dynamodb wait table-exists --table-name saa-lab-inventory-restored
aws dynamodb scan --table-name saa-lab-inventory-restored --query 'Items[].[sku.S, stock.N]' --output text
```

The restore takes a few minutes. The restored table has all **three** items, with `A-100` at `12`: the data as it was at backup time.

Compare with DynamoDB's own **point-in-time recovery** (PITR, in lab 9.1): PITR restores to any second in the last 35 days, but only for DynamoDB. AWS Backup gives you one place, one schedule and one retention policy for DynamoDB, RDS, EBS, EFS, S3 and more, across accounts and Regions.

## Part 5: Look at it in the console

Open **AWS Backup**:

- **Backup plans**, `saa-lab-daily`: the rule, its schedule and lifecycle, and the resource assignment by tag.
- **Protected resources**: `saa-lab-inventory` is listed.
- **Jobs**: the backup job and the restore job, both **Completed**.
- **Backup vaults**, `saa-lab-vault`: the recovery point and its creation time. It has no expiry date: the plan's 7-day rule applies to the backups the plan takes, and you started this one on demand without a lifecycle.

## Check your work

- The backup job completed and created a recovery point in `saa-lab-vault`.
- The restored table `saa-lab-inventory-restored` has three items, with `A-100` at 12.
- The plan selects resources by the tag `backup=daily`.

## Clean up

```bash
aws dynamodb delete-table --table-name saa-lab-inventory-restored --query TableDescription.TableStatus --output text
aws dynamodb delete-table --table-name saa-lab-inventory --query TableDescription.TableStatus --output text
for rp in $(aws backup list-recovery-points-by-backup-vault --backup-vault-name saa-lab-vault \
  --query 'RecoveryPoints[].RecoveryPointArn' --output text); do
  aws backup delete-recovery-point --backup-vault-name saa-lab-vault --recovery-point-arn $rp
done
SEL=$(aws backup list-backup-selections --backup-plan-id $PLAN --query 'BackupSelectionsList[0].SelectionId' --output text)
aws backup delete-backup-selection --backup-plan-id $PLAN --selection-id $SEL
aws backup delete-backup-plan --backup-plan-id $PLAN --query BackupPlanId --output text
sleep 10
aws backup delete-backup-vault --backup-vault-name saa-lab-vault
for p in AWSBackupServiceRolePolicyForBackup AWSBackupServiceRolePolicyForRestores; do
  aws iam detach-role-policy --role-name saa-lab-backup --policy-arn arn:aws:iam::aws:policy/service-role/$p
done
aws iam delete-role --role-name saa-lab-backup
rm -f backup-trust.json plan.json meta.json
```

A vault can only be deleted when it's empty, so the recovery points go first. If the plan ran its scheduled backup before you cleaned up, the loop deletes that recovery point too.

## Troubleshooting

- **The backup job fails with an IAM error**: the role is a few seconds old; start the backup job again.
- **`start-restore-job` fails with a metadata error**: check `meta.json` contains `"targetTableName": "saa-lab-inventory-restored"`, and that no table with that name exists yet.
- **`delete-backup-vault` fails with `InvalidRequestException` about recovery points**: a deletion is still in progress; wait 30 seconds and run it again.
- **`delete-recovery-point` says the recovery point is still being created**: a scheduled backup may be running; wait for it to finish and run the loop again.
