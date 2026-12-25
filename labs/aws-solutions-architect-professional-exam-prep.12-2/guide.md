# Lab: Ransomware-resistant backups: AWS Backup Vault Lock and a cross-Region copy

## Goal

Back up an EBS volume into a vault protected by **AWS Backup Vault Lock**, prove that the recovery point cannot be deleted early, copy it to a vault in a second Region, and restore from the copy. Then remove the lock, which you can only do because this lab uses **governance mode**.

## Where and cost

- Your own AWS account: AWS CloudShell and the AWS Backup console in us-east-1 and us-west-2.
- About 40 minutes.
- Cost: a few cents. A 1 GiB gp3 volume and a restored copy for under an hour, and snapshots of an empty volume (snapshots are billed by the data actually stored, which is almost nothing). A cross-Region copy is billed for data transfer of the same tiny amount.

## Before you start

- Watch the lessons "AWS Backup: backup plans, vaults, cross-Region and cross-account copies and Vault Lock" and "Chaos engineering and ransomware protection: AWS Fault Injection Service, Object Lock and snapshot lock".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Use one CloudShell tab for the whole lab.

## Step 1: A volume and a role for AWS Backup

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
VOL=$(aws ec2 create-volume --availability-zone us-east-1a --size 1 --volume-type gp3 \
  --tag-specifications 'ResourceType=volume,Tags=[{Key=Name,Value=sap-backup-src}]' --query VolumeId --output text)
aws iam create-role --role-name sap-backup-role --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"backup.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
for P in AWSBackupServiceRolePolicyForBackup AWSBackupServiceRolePolicyForRestores; do
  aws iam attach-role-policy --role-name sap-backup-role --policy-arn arn:aws:iam::aws:policy/service-role/$P
done
ROLE=arn:aws:iam::$ACCOUNT:role/sap-backup-role
aws ec2 wait volume-available --volume-ids $VOL; echo $VOL
```

## Step 2: Two vaults, the primary one locked

```bash
aws backup create-backup-vault --backup-vault-name sap-locked --query BackupVaultArn --output text
aws backup create-backup-vault --region us-west-2 --backup-vault-name sap-dr --query BackupVaultArn --output text
aws backup put-backup-vault-lock-configuration --backup-vault-name sap-locked \
  --min-retention-days 1 --max-retention-days 30
aws backup describe-backup-vault --backup-vault-name sap-locked \
  --query '[Locked,MinRetentionDays,MaxRetentionDays,LockDate]' --output text
```

The last command prints `True 1 30 None`. With no `--changeable-for-days`, the lock is in **governance mode**: a user with the right IAM permission can still remove it. With `--changeable-for-days`, it becomes **compliance mode** after that grace period, and then nobody, not even the root user or AWS, can remove the lock or delete recovery points before their retention ends. Use compliance mode only when you mean it.

## Step 3: Back up into the locked vault

```bash
JOB=$(aws backup start-backup-job --backup-vault-name sap-locked \
  --resource-arn arn:aws:ec2:us-east-1:$ACCOUNT:volume/$VOL --iam-role-arn $ROLE \
  --lifecycle DeleteAfterDays=1 --query BackupJobId --output text)
while S=$(aws backup describe-backup-job --backup-job-id $JOB --query State --output text); [[ $S =~ ^(CREATED|PENDING|RUNNING)$ ]]; do sleep 15; echo $S; done; echo $S
RP=$(aws backup describe-backup-job --backup-job-id $JOB --query RecoveryPointArn --output text); echo $RP
```

Each loop stops when the job reaches a final state and prints it: it should be `COMPLETED`. If it prints `FAILED`, `ABORTED` or `EXPIRED`, read the reason with the same `describe-...` command (field `StatusMessage`) and see Troubleshooting. The job completes in a few minutes; the recovery point is an EBS snapshot ARN. The retention (`DeleteAfterDays=1`) must lie inside the lock's minimum and maximum, or the job is rejected.

## Step 4: Try to delete it

```bash
aws backup delete-recovery-point --backup-vault-name sap-locked --recovery-point-arn $RP
```

It fails with an `InvalidRequestException` (or an access error) saying the recovery point cannot be deleted because of the vault's lock and minimum retention. An attacker with stolen admin credentials hits the same wall. In the console, **AWS Backup > Backup vaults > sap-locked** shows **Vault lock: Governance mode**.

## Step 5: Copy to the second Region and restore there

```bash
COPY=$(aws backup start-copy-job --recovery-point-arn $RP --source-backup-vault-name sap-locked \
  --destination-backup-vault-arn arn:aws:backup:us-west-2:$ACCOUNT:backup-vault:sap-dr \
  --iam-role-arn $ROLE --lifecycle DeleteAfterDays=1 --query CopyJobId --output text)
while S=$(aws backup describe-copy-job --copy-job-id $COPY --query CopyJob.State --output text); [[ $S =~ ^(CREATED|RUNNING)$ ]]; do sleep 15; echo $S; done; echo $S
DRRP=$(aws backup describe-copy-job --copy-job-id $COPY --query CopyJob.DestinationRecoveryPointArn --output text); echo $DRRP
```

Now restore a volume from the us-west-2 copy. The restore metadata is the volume's saved settings; you only change the Availability Zone:

```bash
META=$(aws backup get-recovery-point-restore-metadata --region us-west-2 --backup-vault-name sap-dr \
  --recovery-point-arn $DRRP --query RestoreMetadata --output json \
  | jq -c '.availabilityZone="us-west-2a"')
echo $META
RJOB=$(aws backup start-restore-job --region us-west-2 --recovery-point-arn $DRRP --iam-role-arn $ROLE \
  --metadata "$META" --resource-type EBS --query RestoreJobId --output text)
while S=$(aws backup describe-restore-job --region us-west-2 --restore-job-id $RJOB --query Status --output text); [[ $S =~ ^(PENDING|RUNNING)$ ]]; do sleep 15; echo $S; done; echo $S
aws backup describe-restore-job --region us-west-2 --restore-job-id $RJOB --query CreatedResourceArn --output text
```

The output is the ARN of a new volume in us-west-2. A copy in another Region (or, better, another account with its own locked vault) is what keeps backups safe when a whole Region or a whole account is compromised. Restoring is the only proof a backup works; **AWS Backup restore testing** automates exactly this on a schedule.

## Check your work

- `sap-locked` shows a governance-mode lock with 1 to 30 days.
- Deleting the recovery point early was refused.
- A copy in `sap-dr` (us-west-2) restored into a new volume.

## Clean up

In the same CloudShell tab. Removing a governance-mode lock is allowed, which is why this lab can clean up today:

```bash
NEWVOL=$(aws backup describe-restore-job --region us-west-2 --restore-job-id $RJOB --query CreatedResourceArn --output text | awk -F/ '{print $2}')
aws ec2 delete-volume --region us-west-2 --volume-id $NEWVOL
aws ec2 delete-volume --volume-id $VOL
aws backup delete-backup-vault-lock-configuration --backup-vault-name sap-locked
aws backup delete-recovery-point --backup-vault-name sap-locked --recovery-point-arn $RP
aws backup delete-recovery-point --region us-west-2 --backup-vault-name sap-dr --recovery-point-arn $DRRP
sleep 30
aws backup delete-backup-vault --backup-vault-name sap-locked
aws backup delete-backup-vault --region us-west-2 --backup-vault-name sap-dr
for P in AWSBackupServiceRolePolicyForBackup AWSBackupServiceRolePolicyForRestores; do
  aws iam detach-role-policy --role-name sap-backup-role --policy-arn arn:aws:iam::aws:policy/service-role/$P
done
aws iam delete-role --role-name sap-backup-role
```

If a vault deletion says the vault is not empty, the recovery point deletion is still in progress: wait a minute and try again. If you cannot finish today, the recovery points expire by themselves after one day.

## Troubleshooting

- **`start-backup-job` fails with a retention error:** `DeleteAfterDays` must be between the lock's minimum and maximum.
- **The backup job fails with `Access denied`:** the role was not ready; wait a minute and start the job again.
- **The restore fails on metadata:** open **AWS Backup > Backup vaults > sap-dr** in us-west-2, choose the recovery point and **Restore** in the console, choosing Availability Zone `us-west-2a`.
- **`jq` errors:** run the lab in CloudShell, which includes `jq`.
