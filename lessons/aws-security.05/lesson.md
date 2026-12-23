# AWS Secrets Manager and Parameter Store: keeping credentials out of code

A developer pastes the database password into a config file to get a build working. Months later that file is in a public repository and the password has never changed. Credentials and configuration belong in a managed store that encrypts them, controls who can read them and, ideally, changes them on a schedule. On AWS that means **AWS Secrets Manager** or **AWS Systems Manager Parameter Store**.

## Where secrets don't belong

- **Source code**: a deleted line stays in the Git history for anyone who clones the repository.
- **Machine images (AMIs)**: images are copied, shared with other accounts and launched by people who should not see the secret.
- **Plain-text environment variables**: anyone who can read the function or task configuration can read the value.
- **Anywhere hard-coded**: a secret that is hard to change never rotates, so a leak stays useful to an attacker.

## AWS Secrets Manager

- **Encrypted with AWS KMS**: each secret is encrypted with an AWS managed key or a customer managed key; IAM policies (and an optional resource policy on the secret) decide who can read it.
- **Automatic rotation**: on a schedule you set, a Lambda rotation function creates new credentials, sets them on the database or service and updates the secret.
- **Built-in rotation** for Amazon RDS, Amazon Aurora, Amazon Redshift and Amazon DocumentDB: AWS supplies the rotation logic, so you only choose the schedule.
- **Cross-Region replication**: replica secrets in other Regions support disaster recovery and multi-Region applications.
- **Cost**: a monthly charge per secret plus a charge per API call. Check the current pricing page.

## Systems Manager Parameter Store

| Type | Holds | Encrypted |
|---|---|---|
| `String` | One plain value, such as a URL | No |
| `StringList` | Comma-separated values | No |
| `SecureString` | A sensitive value, such as an API key | Yes, with a KMS key |

- Names form a hierarchy, such as `/app/prod/database-url`, so one IAM policy can cover `/app/prod/*`.
- The **standard tier is free** to store; an advanced tier allows larger values and parameter policies for a charge.
- **No built-in rotation**: if a `SecureString` must change regularly, you build and schedule that process yourself.

## Reading a secret at run time

The application holds no keys of its own. It uses the SDK with the credentials of the IAM role it runs as (an instance profile, an ECS task role or a Lambda execution role):

```python
import json, boto3

client = boto3.client("secretsmanager")
resp = client.get_secret_value(SecretId="prod/orders/db")
secret = json.loads(resp["SecretString"])
```

The role needs `secretsmanager:GetSecretValue` on that one secret, and `kms:Decrypt` on its key if it uses a customer managed key. For Parameter Store, use `ssm:GetParameter` with decryption for `SecureString` values.

**Cache** what you read instead of calling on every request: it saves time and API charges. AWS provides caching libraries for several languages and an extension for Lambda (see the current documentation). After a rotation, a cached password stops working, so fetch the secret again when a login fails. Amazon ECS can also inject secrets from either store into a container when the task starts.

## Choosing between them

| Need | Choose |
|---|---|
| Credentials that must rotate automatically | Secrets Manager |
| Secrets replicated to another Region | Secrets Manager |
| Configuration values, URLs, feature flags | Parameter Store (`String`) |
| A sensitive value that rarely changes, at no storage cost | Parameter Store (`SecureString`) |

Many applications use both: Parameter Store for settings and Secrets Manager for credentials.

## Worked example

An orders service runs as containers on Amazon ECS. Its task role may read the secret `prod/orders/db` and the parameters under `/orders/prod/`. At start-up the service reads the database password from Secrets Manager and the payment provider's URL from Parameter Store. Secrets Manager rotates the password every 30 days with the built-in rotation function for Amazon RDS. The service caches the credentials and fetches them again if a connection fails. No password appears in code, images or the task definition.

## Try it

1. In the Systems Manager console in `us-east-1`, open **Parameter Store > Create parameter**. Name: `/lab/app/greeting`, Tier: Standard, Type: String, Value: `hello`.
2. In AWS CloudShell, read it back: `aws ssm get-parameter --name /lab/app/greeting --query Parameter.Value --output text`. You should see `hello`.
3. Create a second parameter `/lab/app/api-key` of type SecureString with a made-up value, then read it with `--with-decryption`.
4. Clean up: `aws ssm delete-parameters --names /lab/app/greeting /lab/app/api-key`.

## Exam tips

- "Rotate database credentials automatically" points to Secrets Manager.
- "Store configuration at the lowest cost" points to Parameter Store standard parameters.
- Applications should read secrets at run time using an IAM role, never from code, AMIs or user data.
- Secrets needed in a second Region for disaster recovery point to Secrets Manager replication.

## Key terms

- **Secret**: a credential or other sensitive value stored in Secrets Manager.
- **Rotation**: replacing a secret's value on a schedule, done by a Lambda function.
- **SecureString**: a Parameter Store parameter encrypted with a KMS key.
- **Parameter hierarchy**: path-style names that group parameters for access control.
- **Task role / execution role**: the IAM role whose credentials the code uses to read secrets.
