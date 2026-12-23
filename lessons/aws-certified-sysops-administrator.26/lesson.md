# Secrets Manager or Parameter Store: storing and rotating secrets

A database password sits in a configuration file in a Git repository. It has not changed in three years because nobody knows which applications would break. Two AWS services can hold that password instead, encrypted with AWS KMS and read at run time: AWS Secrets Manager and Systems Manager Parameter Store. They overlap, and the exam expects you to pick the right one.

## AWS Secrets Manager

**Secrets Manager** stores secrets such as database credentials, API keys and tokens, always encrypted with a KMS key (the AWS managed key `aws/secretsmanager` or your own).

- **Automatic rotation**: Secrets Manager calls a rotation function on a schedule you set. For Amazon RDS, Aurora and some other databases, AWS provides ready-made rotation, and RDS can manage the master user password in Secrets Manager for you.
- **Versions and staging labels**: during rotation the new value is labelled `AWSPENDING`; when it is tested it becomes `AWSCURRENT`, and the old one becomes `AWSPREVIOUS`. Applications that always ask for `AWSCURRENT` get the new password without a deployment.
- **Replication** copies a secret to other Regions for multi-Region applications and disaster recovery.
- **Resource policies** allow other accounts to read a secret. Cross-account access also needs a customer managed KMS key whose key policy allows that account.

Secrets Manager charges per secret per month and per API calls; check the current pricing page.

## Parameter Store

**Parameter Store**, part of AWS Systems Manager, stores configuration values in a hierarchy such as `/prod/app/db/password`.

- **Types**: `String`, `StringList` and `SecureString`. A SecureString is encrypted with a KMS key.
- **Tiers**: the standard tier has no extra charge; the advanced tier allows larger values and parameter policies such as expiry notifications, for a charge.
- **No built-in rotation**: you can build it with Lambda and EventBridge, but nothing rotates by itself.
- Parameter Store can also read a Secrets Manager secret through the path `/aws/reference/secretsmanager/<secret-name>`.

## Choosing one

| Need | Choose |
|---|---|
| Automatic rotation of database credentials | Secrets Manager |
| Cross-Region replication of a secret | Secrets Manager |
| Plain configuration values and feature flags | Parameter Store (String) |
| A few static secrets at the lowest cost | Parameter Store (SecureString) |

On the exam, the word **rotation** almost always points to Secrets Manager.

## Reading secrets from your workloads

- **EC2 and Lambda**: call `GetSecretValue` or `GetParameter` with the SDK, using the instance profile or execution role. Lambda can use the AWS Parameters and Secrets Lambda Extension to cache values.
- **Amazon ECS**: in the task definition, the `secrets` section maps an environment variable to a secret or parameter ARN. The task execution role needs permission to read it.
- **AWS CloudFormation**: dynamic references resolve values at deploy time, so they never appear in the template:

```yaml
MasterUserPassword: '{{resolve:secretsmanager:prod/app/db:SecretString:password}}'
```

From the CLI:

```bash
aws secretsmanager get-secret-value --secret-id prod/app/db --query SecretString --output text
aws ssm get-parameter --name /prod/app/db/password --with-decryption --query Parameter.Value --output text
```

## Auditing access

Every `GetSecretValue` and `GetParameter` call is recorded in AWS CloudTrail, with the caller and time, and every decryption appears as a KMS `Decrypt` event. Use this to find who reads a secret, and alert on unexpected callers.

## When rotation fails

A rotation function runs four steps: create the new secret, set it in the database, test it, and finish by moving the labels. Most failures are about reachability or permissions:

- The rotation Lambda function runs in the database's VPC but has **no network path to the Secrets Manager endpoint**. Add a NAT gateway route or, better, an interface VPC endpoint for Secrets Manager.
- The function cannot reach the database: the database's **security group** does not allow the function's security group.
- The function's role is missing permissions, or the KMS key policy does not allow it to decrypt.
- The rotated user does not have rights to change its own password in the database.

Check the function's logs in CloudWatch Logs, and the secret's rotation status in the console.

## Worked example

A web tier on Amazon ECS uses an Aurora database. You let RDS manage the master password in Secrets Manager, create an application user secret with rotation every 30 days, and reference it in the ECS task definition. The application reads the secret at start-up and on connection errors, so a rotation never needs a deployment.

## Try it

1. In CloudShell, create a secret: `aws secretsmanager create-secret --name lab/app --secret-string '{"username":"app","password":"Example-Passw0rd"}'`.
2. Read it back with `aws secretsmanager get-secret-value --secret-id lab/app`.
3. Create a SecureString: `aws ssm put-parameter --name /lab/app/token --type SecureString --value example-token`.
4. Clean up: `aws secretsmanager delete-secret --secret-id lab/app --force-delete-without-recovery` and `aws ssm delete-parameter --name /lab/app/token`.

## Exam tips

- Rotation required means Secrets Manager; Parameter Store has no built-in rotation.
- Rotation failures are usually networking: the Lambda function needs a path to the database and to the Secrets Manager endpoint.
- CloudFormation dynamic references keep secrets out of templates.
- ECS reads secrets through the task definition's `secrets` section and the task execution role.
- CloudTrail logs every secret read.

## Key terms

- **Rotation**: changing a secret on a schedule, automatically.
- **Staging label**: a marker such as `AWSCURRENT` that points to one version of a secret.
- **SecureString**: a Parameter Store value encrypted with KMS.
- **Dynamic reference**: a CloudFormation placeholder resolved from Secrets Manager or Parameter Store at deploy time.
- **Interface endpoint**: a private connection from a VPC to an AWS service.
