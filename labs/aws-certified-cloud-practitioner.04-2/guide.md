# Lab: Keep credentials out of code with Secrets Manager and Parameter Store

**Goal:** store a plain setting and an encrypted value in AWS Systems Manager Parameter Store, store a database-style credential in AWS Secrets Manager, read each one back the way an application would, see who read them in AWS CloudTrail, and know when to use which service.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. Standard parameters in Parameter Store are free, and `SecureString` uses the free AWS managed key `aws/ssm`. Secrets Manager charges US$0.40 per secret per month, prorated by the hour, plus US$0.05 per 10,000 API calls; on an account with Free Tier credits, those credits pay for it. If you delete the secret at the end, as this lab does, the cost is a fraction of a cent.

**Before you start:** sign in as your admin identity, check the Region is `us-east-1`, and open **AWS CloudShell**.

## 1. Store two parameters

A plain setting, stored as text:

```bash
aws ssm put-parameter --name /clf-lab/app/log-level --type String --value INFO
```

An encrypted value, stored as `SecureString` with the AWS managed key:

```bash
aws ssm put-parameter --name /clf-lab/app/api-token --type SecureString --value 'not-a-real-token-123'
```

Each command returns a `Version` of `1` and a `Tier` of `Standard`.

## 2. Read the parameters back

```bash
aws ssm get-parameter --name /clf-lab/app/api-token --query Parameter.Value --output text
```

You see a long encrypted string, not the token: without decryption Parameter Store returns the ciphertext. Now decrypt:

```bash
aws ssm get-parameter --name /clf-lab/app/api-token --with-decryption --query Parameter.Value --output text
```

You see `not-a-real-token-123`. Reading it needed both `ssm:GetParameter` and permission to use the KMS key; your admin identity has both.

Read every parameter under the path at once, the way an application loads its settings at startup:

```bash
aws ssm get-parameters-by-path --path /clf-lab/app --with-decryption \
  --query 'Parameters[].[Name,Type,Value]' --output table
```

## 3. Change a value and see the history

```bash
aws ssm put-parameter --name /clf-lab/app/log-level --type String --value DEBUG --overwrite
aws ssm get-parameter-history --name /clf-lab/app/log-level --query 'Parameters[].[Version,Value]' --output table
```

You see version 1 `INFO` and version 2 `DEBUG`. Parameter Store keeps the history, so you can see what changed and when.

## 4. Store a credential in Secrets Manager

```bash
aws secretsmanager create-secret --name clf-lab/db-credentials \
  --description "Practice secret for the CLF lab" \
  --secret-string '{"username":"appuser","password":"Pr4ctice-only-not-real"}'
```

The output shows the secret's `ARN`, `Name` and a `VersionId`.

Read it back the way an application would:

```bash
aws secretsmanager get-secret-value --secret-id clf-lab/db-credentials \
  --query SecretString --output text
```

You see the JSON with the user name and password.

## 5. Look at rotation in the console

1. Open **AWS Secrets Manager** in the console and choose `clf-lab/db-credentials`.
2. Choose the **Rotation** tab and read **Rotation configuration**. Don't turn it on. For Amazon RDS and some other databases, Secrets Manager can rotate the password on a schedule with a managed Lambda function, so that the application always reads the current password and nobody keeps an old one.
3. Choose **Overview** and choose **Retrieve secret value**: the console shows the same key/value pairs.

This is the main difference between the two services:

| Need | Use |
|---|---|
| Settings, feature flags, simple encrypted values; free for standard parameters | Systems Manager Parameter Store |
| Database and API credentials that should rotate automatically, cross-Region replication of secrets | AWS Secrets Manager |

## 6. See who read the secret

1. Open **CloudTrail**, then **Event history**.
2. Set the filter to **Event name** and type `GetSecretValue`. Events can take up to 5 minutes to appear.
3. Open the event: it shows your user name, the time and the source IP address, but not the secret value. Every read of a secret is recorded.

## Check your work

- `get-parameter` without `--with-decryption` returns ciphertext, and with it returns your token.
- `get-parameter-history` shows two versions of the log level.
- CloudTrail shows a `GetSecretValue` event for `clf-lab/db-credentials`.

## Clean up

Delete the secret now, without the usual 7 to 30-day recovery window, so it stops being charged:

```bash
aws secretsmanager delete-secret --secret-id clf-lab/db-credentials --force-delete-without-recovery
aws ssm delete-parameters --names /clf-lab/app/log-level /clf-lab/app/api-token
```

The second command lists both names under `DeletedParameters`.

In real work you'd keep the default recovery window, so that a secret deleted by mistake can be restored.

## Troubleshooting

- **`ParameterAlreadyExists`**: the parameter is left from an earlier try; add `--overwrite`, or delete it first.
- **`ResourceExistsException` or "scheduled for deletion" when creating the secret**: a secret with that name was deleted with a recovery window. Restore it with `aws secretsmanager restore-secret --secret-id clf-lab/db-credentials`, or use another name such as `clf-lab/db-credentials-2`.
- **No CloudTrail event yet**: wait a few minutes and refresh; check the Region is `us-east-1`.
