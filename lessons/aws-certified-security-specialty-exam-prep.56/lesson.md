# Lifecycle, retention and backup: S3 Lifecycle, EFS and FSx policies, AWS Backup and ransomware protection

Ransomware reaches a company's AWS account through a stolen admin key. The attacker encrypts the data and then goes looking for the backups, because deleting them is what makes the ransom worth paying. Whether the company recovers depends on decisions made months earlier: how long data is kept, where backups live and who can delete them.

## Lifecycle: keep what you need, for as long as you need it

**S3 Lifecycle rules** act on objects automatically:

- **Transition** objects to cheaper storage classes (for example S3 Standard-IA or S3 Glacier storage classes) after a number of days.
- **Expire** current objects, or **noncurrent versions** in a versioned bucket, after a number of days.
- **Abort incomplete multipart uploads**, which otherwise keep using storage.

Lifecycle rules respect **Object Lock**: a locked version is not deleted until its retention ends. Use Lifecycle to control cost and how long data lives, and Object Lock to guarantee a minimum retention.

**Amazon EFS lifecycle policies** move files that haven't been read for a while to the Infrequent Access or Archive storage classes, and can move them back to Standard when they are read again. EFS backups are handled by AWS Backup.

**Amazon FSx for Lustre** persistent file systems support automatic daily backups with a retention period you set, plus backups you start yourself, and AWS Backup can manage them too. Scratch file systems are for temporary data and don't support backups.

## AWS Backup

AWS Backup gives you one place to back up many services: EBS, EC2, RDS and Aurora, DynamoDB, EFS, FSx, S3 and more.

- A **backup plan** holds rules: how often, in which window, when to move to cold storage, how long to keep each recovery point, and **copy actions** to another Region or another account.
- **Resource assignments** pick resources by tag or ARN, so new resources tagged `backup=daily` are protected automatically.
- A **backup vault** stores recovery points, encrypted with a KMS key, with a **vault access policy** that can deny deletes.
- In AWS Organizations, **backup policies** apply plans across accounts, and cross-account copies need the accounts to be in the same organization.
- **Restore testing** restores recovery points on a schedule to prove they work.

**AWS Backup Vault Lock** makes a vault's recovery points WORM:

| | Governance mode | Compliance mode |
|---|---|---|
| Who can remove the lock | Users with the right IAM permissions | Nobody, after the grace time ends |
| Use | Test settings; protect from mistakes | Ransomware and regulation |

Compliance mode has a **grace time** (at least 72 hours) after you set it, during which you can still remove the lock. After that, no one, including the root user and AWS, can delete recovery points before their retention ends or change the lock.

A **logically air-gapped vault** is a vault type that is always locked in compliance mode and can be shared with other accounts through AWS RAM, so you can restore from a different account even if the original one is compromised.

## Other tools

- **Amazon Data Lifecycle Manager (DLM)** creates, copies and deletes EBS snapshots and EBS-backed AMIs on a schedule, using tags to choose volumes or instances. It can copy snapshots to another Region and share them with other accounts.
- **AWS DataSync** moves data between on-premises storage, other clouds and AWS storage services. Data is encrypted in transit with TLS, and DataSync verifies data integrity. It uses IAM roles to write to the destination, whose own encryption settings apply.

## Ransomware defence checklist

1. Backups in a **separate account** (a backup or log archive account), copied automatically.
2. **Vault Lock in compliance mode** or a logically air-gapped vault.
3. **Least privilege on delete**: few principals may delete recovery points or change backup plans; an SCP can deny `backup:DeleteRecoveryPoint` and `backup:DeleteBackupVault` outside a break-glass role.
4. A customer managed KMS key whose policy the attacker's account can't change, or the vault's own encryption.
5. **Restore tests**, because an untested backup is a guess.

## Worked example

A company's production account backs up RDS, EBS and EFS with a plan selected by the tag `backup=daily`, keeping recovery points for 35 days. A copy action sends each recovery point to a vault in a separate backup account, locked in compliance mode with a minimum retention of 30 days. An SCP stops anyone outside a break-glass role from deleting recovery points. When an attacker with production admin rights deletes local backups, the copies in the backup account remain, and the team restores from there.

## Try it

A backup vault and plan with no resources assigned, and one empty bucket, cost nothing. In AWS CloudShell, us-east-1:

1. Add a lifecycle rule to a new bucket:
```bash
B=lifecycle-demo-<your-initials>-$RANDOM
aws s3 mb s3://$B --region us-east-1
aws s3api put-bucket-lifecycle-configuration --bucket $B --lifecycle-configuration \
  '{"Rules":[{"ID":"tidy","Status":"Enabled","Filter":{"Prefix":""},"NoncurrentVersionExpiration":{"NoncurrentDays":30},"AbortIncompleteMultipartUpload":{"DaysAfterInitiation":7}}]}'
aws s3api get-bucket-lifecycle-configuration --bucket $B
```
2. Create a vault and a daily backup plan:
```bash
aws backup create-backup-vault --backup-vault-name demo-vault
PLAN_ID=$(aws backup create-backup-plan --query BackupPlanId --output text --backup-plan \
  '{"BackupPlanName":"demo-plan","Rules":[{"RuleName":"daily","TargetBackupVaultName":"demo-vault","ScheduleExpression":"cron(0 5 * * ? *)","Lifecycle":{"DeleteAfterDays":35}}]}')
```
3. Add Vault Lock in **governance mode** (no `--changeable-for-days`, so it stays removable):
```bash
aws backup put-backup-vault-lock-configuration --backup-vault-name demo-vault \
  --min-retention-days 7 --max-retention-days 365
aws backup describe-backup-vault --backup-vault-name demo-vault --query '[Locked,MinRetentionDays]'
```
4. Clean up:
```bash
aws backup delete-backup-vault-lock-configuration --backup-vault-name demo-vault
aws backup delete-backup-plan --backup-plan-id "$PLAN_ID"
aws backup delete-backup-vault --backup-vault-name demo-vault
aws s3 rb s3://$B
```

## Exam tips

- "Backups must survive a compromised account" means copies to a separate account plus Vault Lock in compliance mode (or a logically air-gapped vault).
- Vault Lock compliance mode can be removed only during its grace time; after that, nobody can.
- EBS snapshots and AMIs on a schedule with the least effort: Amazon Data Lifecycle Manager, or AWS Backup when you want one tool for many services.
- Lifecycle rules can't delete object versions that Object Lock still protects.
- DataSync for secure, verified transfers; it encrypts in transit with TLS.

## Key terms

- **Recovery point**: one backup stored in a vault.
- **Copy action**: a backup plan step that copies recovery points to another Region or account.
- **Vault Lock**: WORM protection for a backup vault.
- **Grace time**: the period before a compliance-mode Vault Lock becomes permanent.
