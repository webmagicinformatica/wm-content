# Environment configuration: Parameter Store, Secrets Manager, AWS AppConfig and Lambda aliases

A team builds a separate package for dev, test and prod, because the database address is in the code. One day prod gets the test build, and orders go to the wrong database. The fix is an old rule: **build once, configure per environment**. The same artifact runs everywhere; only its configuration changes.

## AWS Systems Manager Parameter Store

Parameter Store keeps configuration values by name:

- types **String**, **StringList** and **SecureString** (encrypted with an AWS KMS key);
- **hierarchical names** such as `/myapp/prod/db-url` and `/myapp/dev/db-url`, so code reads `/myapp/$STAGE/` with `GetParametersByPath`;
- every change creates a new **version**, and **labels** can point at a version;
- **standard** tier (free, smaller values) and **advanced** tier (larger values, parameter policies such as expiry).

```python
ssm = boto3.client("ssm")
params = ssm.get_parameters_by_path(Path=f"/myapp/{stage}/", WithDecryption=True)
```

The caller needs `ssm:GetParameter*` permissions, and `kms:Decrypt` for SecureString values.

## AWS Secrets Manager

Use Secrets Manager for credentials that should **rotate**: it stores the secret encrypted with KMS, rotates it on a schedule with a Lambda function (built-in for Amazon RDS and some other databases), and keeps versions so applications can switch smoothly. It costs a small monthly fee per secret; Parameter Store standard parameters are free.

Both can be referenced in AWS CloudFormation without exposing values in templates: `{{resolve:ssm:/myapp/prod/db-url}}` and `{{resolve:secretsmanager:prod/db:SecretString:password}}`.

## AWS AppConfig

**AWS AppConfig** (a capability of Systems Manager) deploys configuration the way you deploy code:

- **feature flags** and free-form configuration (JSON, YAML, text);
- **validators** (a JSON schema or a Lambda function) reject bad configuration before it goes out;
- **deployment strategies** roll out gradually, for example linear 20% every few minutes, with a bake time;
- if a **CloudWatch alarm** goes off during the rollout, AppConfig **rolls back** automatically.

Applications fetch configuration through the AppConfig data API, or in Lambda with the **AppConfig Lambda extension**, which caches it locally.

## Lambda versions, aliases and variables

- **Environment variables** belong to a function version; a published version's variables are fixed.
- **Aliases** (`dev`, `prod`) point to versions, so each environment invokes its own alias.
- The **AWS Parameters and Secrets Lambda Extension** fetches Parameter Store and Secrets Manager values and **caches** them in the execution environment, reducing calls and latency.
- Environment variables can be encrypted with a customer managed KMS key, but secrets are better fetched at runtime.

## Other per-environment settings

- **API Gateway stage variables** let one API definition call a different Lambda alias or backend per stage (`${stageVariables.alias}`).
- **AWS Amplify** apps have environment variables per branch.

## Cache configuration

Reading a parameter on every request costs time and can hit API throttling. Read once at cold start, cache in memory, and refresh every few minutes, or use an extension that caches for you.

## Worked example

One build of an orders function is deployed to dev and prod. The code reads its stage from the alias it was invoked through (the last part of `context.invoked_function_arn`) and loads `/myapp/$STAGE/` from Parameter Store at cold start. The database password lives in Secrets Manager with rotation on. A new checkout flow sits behind an AppConfig feature flag, rolled out to 20% of requests at a time; an error-rate alarm fires, and AppConfig rolls the flag back without a deployment.

## Try it

1. Create `/demo/dev/greeting` and `/demo/prod/greeting` as String parameters.
2. In CloudShell, read them with `aws ssm get-parameters-by-path --path /demo/dev/` and then the prod path.
3. Create a SecureString `/demo/dev/api-key` and read it with `--with-decryption`.
4. Clean up: `aws ssm delete-parameters --names /demo/dev/greeting /demo/prod/greeting /demo/dev/api-key`.

## Exam tips

- Rotation required: **Secrets Manager**. Plain or encrypted config, no rotation, low cost: **Parameter Store**.
- Gradual configuration rollout with automatic rollback on an alarm: **AppConfig**.
- Same code, different settings per environment: aliases, stage variables, or hierarchical parameters per stage.
- Throttled by Parameter Store calls: **cache** (for example the Parameters and Secrets extension), or raise the parameter throughput setting if you really need more calls.

## Key terms

- **SecureString**: a Parameter Store value encrypted with KMS.
- **Feature flag**: configuration that turns a feature on or off without a deployment.
- **Deployment strategy**: how fast AppConfig rolls configuration out, and bake time.
- **Stage variable**: a per-stage value in API Gateway.
