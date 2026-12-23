# Secrets and certificates: Secrets Manager rotation, Parameter Store and AWS Private CA

A developer pastes a database password into a configuration file "just for now". Two years later it is still there, copied into five repositories, and nobody dares change it because nobody knows what will break. Secrets that never rotate and certificates that expire without warning are two of the most common causes of security incidents and outages. AWS gives you managed places for both.

## AWS Secrets Manager

Secrets Manager stores secrets such as database credentials, API keys and OAuth tokens.

- **Encryption**: every secret is encrypted with a KMS key, either the AWS managed key `aws/secretsmanager` or a customer managed key.
- **Access**: IAM policies, plus an optional **resource policy** on the secret.
- **Versions**: each value is a version with **staging labels**: `AWSCURRENT` (in use), `AWSPENDING` (being rotated in) and `AWSPREVIOUS` (the last one).
- **Deletion**: a deleted secret waits in a **recovery window of 7 to 30 days** (default 30) before it is removed, and you can restore it during that time.

### Rotation

Rotation changes the secret on a schedule and updates the database or service that uses it.

- **Managed rotation**: for some services, the service itself rotates the secret, for example an Amazon RDS master user password managed in Secrets Manager. No Lambda function to maintain.
- **Rotation by Lambda function**: Secrets Manager calls a Lambda function, which works through four steps: create the new secret, set it in the database, test it, and finish by moving `AWSCURRENT`. AWS provides function templates for common databases.

Two **rotation strategies**:

| Strategy | How it works | Trade-off |
|---|---|---|
| Single user | Changes the password of one user | A short window where connections with the old password fail |
| Alternating users | Keeps two users and switches between them; a separate admin secret is used to change passwords | No downtime, more setup |

Applications should fetch the secret at run time (and cache it with a short lifetime), never copy it into code.

### Replication and cross-account use

- **Replicate a secret** to other Regions for multi-Region applications and disaster recovery. Replicas stay in sync with the primary, and each is encrypted with a KMS key in its own Region.
- **Cross-account access** needs three things: a resource policy on the secret that allows the other account, a **customer managed KMS key** whose key policy allows that account to decrypt (the AWS managed key can't be used across accounts), and an IAM policy in the other account.

## Parameter Store SecureString

AWS Systems Manager Parameter Store keeps configuration values. A **SecureString** parameter is encrypted with a KMS key.

| | Secrets Manager | Parameter Store SecureString |
|---|---|---|
| Built-in rotation | Yes | No (you would build it) |
| Cross-Region replication | Yes | No |
| Resource policy | Yes | Advanced tier only, to share through AWS RAM |
| Cost | Per secret per month plus API calls | Standard parameters have no storage charge; check pricing for advanced parameters and throughput |

Choose Parameter Store for configuration and simple secrets that don't need rotation. Parameter Store can also reference a Secrets Manager secret (`/aws/reference/secretsmanager/<secret-name>`), so an application can read both through one API. Choose Secrets Manager when the requirement says rotation, replication or cross-account sharing.

## AWS Private CA

**AWS Private Certificate Authority** runs your own private CAs for certificates that only your organisation trusts: internal services, mutual TLS (mTLS), devices and IoT.

- Build a hierarchy: a **root CA**, kept for signing subordinate CAs only, and **subordinate CAs** that issue certificates.
- **General-purpose mode** issues certificates with any validity. **Short-lived certificate mode** issues certificates valid for up to 7 days, at a lower price, which suits workloads that renew often and reduces the need for revocation.
- Through **AWS Certificate Manager (ACM)** you can request private certificates from your Private CA, and ACM renews them for you when they are used with integrated services.
- Share a CA with other accounts through AWS RAM.

A Private CA has a monthly charge while it exists plus a charge per certificate; check the current pricing page before creating one.

## Watching certificate expiry

- ACM sends **"ACM Certificate Approaching Expiration"** events to Amazon EventBridge, starting 45 days before expiry by default. Route them to SNS or a ticket.
- The AWS Config managed rule `acm-certificate-expiration-check` flags certificates close to expiry.
- Certificates imported into ACM are not renewed by ACM; you must re-import them.

## Worked example

An application in us-east-1 and eu-west-1 uses an RDS database.

1. The database password is a Secrets Manager secret encrypted with a customer managed key, rotated every 30 days by the alternating users strategy, so connections never fail during rotation.
2. The secret is replicated to eu-west-1 for disaster recovery.
3. Feature flags and non-secret settings live in Parameter Store.
4. Internal services use mTLS with certificates from a subordinate CA in AWS Private CA, issued through ACM.
5. An EventBridge rule sends expiry events to the on-call team's SNS topic.

## Try it

One secret for a few minutes costs a very small prorated amount (check the Secrets Manager pricing page); standard parameters are free. In AWS CloudShell, us-east-1:

1. Create a secret, update it and look at its versions:
```bash
aws secretsmanager create-secret --name demo/db --secret-string '{"username":"app","password":"first-Pass-1"}'
aws secretsmanager put-secret-value --secret-id demo/db --secret-string '{"username":"app","password":"second-Pass-2"}'
aws secretsmanager describe-secret --secret-id demo/db --query VersionIdsToStages
aws secretsmanager get-secret-value --secret-id demo/db --query SecretString --output text
```
You should see two versions, one labelled `AWSCURRENT` and one `AWSPREVIOUS`, and the second password.
2. Compare with a SecureString parameter:
```bash
aws ssm put-parameter --name /demo/db-password --type SecureString --value 'second-Pass-2'
aws ssm get-parameter --name /demo/db-password --with-decryption --query Parameter.Value --output text
```
3. Clean up:
```bash
aws secretsmanager delete-secret --secret-id demo/db --force-delete-without-recovery
aws ssm delete-parameter --name /demo/db-password
```

## Exam tips

- "Rotate automatically" or "replicate to another Region" means Secrets Manager, not Parameter Store.
- Cross-account secret access fails if the secret uses the AWS managed key; use a customer managed key.
- Alternating users rotation avoids downtime during rotation.
- ACM renews ACM-issued certificates but not imported ones; watch expiry with EventBridge or AWS Config.
- Short-lived certificate mode in Private CA suits certificates valid for up to 7 days.

## Key terms

- **Staging label**: marks a secret version as `AWSCURRENT`, `AWSPENDING` or `AWSPREVIOUS`.
- **Recovery window**: the 7 to 30 day wait before a deleted secret is removed.
- **SecureString**: a KMS-encrypted Parameter Store parameter.
- **Subordinate CA**: a CA, signed by the root, that issues certificates.
