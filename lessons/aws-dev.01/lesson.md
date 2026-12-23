# The AWS CLI and SDKs: credentials, profiles, Regions and the credential provider chain

Your script works on your laptop, then fails in a pipeline with `NoCredentialsError`. Or it works, but writes to the wrong account. Both problems come from the same place: which credentials and which Region a call picks up. Once you know the order the AWS CLI and SDKs look in, you can predict it every time.

## How a call is signed

Every AWS API call is an HTTPS request signed with **Signature Version 4 (SigV4)**. The signature is made from:

- an **access key ID** (who you are),
- a **secret access key** (never sent, only used to sign),
- a **session token**, when the credentials are temporary (from AWS STS, IAM Identity Center or a role).

The service checks the signature, then checks IAM permissions. No valid signature, no call. The CLI and SDKs sign for you; your job is to give them good credentials.

## The AWS CLI: profiles, Regions and output

`aws configure` writes two files in your home folder:

| File | Holds |
|---|---|
| `~/.aws/credentials` | access keys per profile |
| `~/.aws/config` | Region, output format, SSO and role settings per profile |

A **named profile** keeps several identities apart:

```bash
aws configure --profile dev           # asks for keys, Region and output
aws s3 ls --profile dev               # use it for one command
export AWS_PROFILE=dev                # or for the whole shell session
aws ec2 describe-instances --region eu-west-1 --output table \
  --query 'Reservations[].Instances[].InstanceId'
```

`--query` takes a **JMESPath** expression to pick fields, `--output` chooses `json`, `yaml`, `text` or `table`, and EC2 commands accept `--dry-run` to check permissions without making a change.

For people, long-lived access keys are the weakest option. With **IAM Identity Center**, run `aws configure sso` once, then `aws sso login` each day. The CLI and SDKs get short-lived credentials that refresh from your sign-in.

## The credential provider chain

The SDKs (and the CLI) look for credentials in a fixed order and use the **first** set they find. In Python's boto3 the order is roughly:

1. Credentials passed **explicitly in code** to the client or session (avoid this).
2. **Environment variables**: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` and `AWS_SESSION_TOKEN`.
3. The **shared files**, for the profile in `AWS_PROFILE` or `default`, including SSO and assume-role profiles.
4. **Container credentials** (an Amazon ECS task role).
5. **Instance metadata** (an Amazon EC2 instance profile).

Other SDKs use the same idea with small differences in order; check your SDK's documentation. The trap: a forgotten `AWS_ACCESS_KEY_ID` in your shell wins over the profile you thought you were using.

## On AWS compute, ship no keys

Code that runs on AWS should never carry access keys. The platform hands it temporary credentials from a role:

- **AWS Lambda**: the function's **execution role**, injected as environment variables.
- **Amazon ECS**: the **task role**, served by the container credentials endpoint.
- **Amazon EC2**: the **instance profile**, served by the instance metadata service (use IMDSv2).

The SDK finds these through the chain with no code changes, and they rotate automatically.

## Regions, endpoints and clients

A client talks to one Region's endpoint. The Region comes from code (`region_name=`), then the environment (`AWS_REGION` for AWS CLI v2 and most SDKs; boto3 reads only `AWS_DEFAULT_REGION`), then the profile's `region`. Lambda sets `AWS_REGION` for you. A wrong Region often looks like a missing resource: the table exists, just not where you are asking.

In boto3, a **client** maps one-to-one to API operations (`dynamodb.get_item`); a **resource** is a higher-level, object-style layer for some services. In Lambda, create clients **outside the handler**, so warm invocations reuse them and their connections.

## Worked example

```python
import boto3

session = boto3.Session(profile_name="dev", region_name="us-east-1")
sts = session.client("sts")
print(sts.get_caller_identity()["Arn"])
```

If this prints `arn:aws:sts::111122223333:assumed-role/...` you are using temporary role credentials; if it prints `arn:aws:iam::111122223333:user/...` you are using an IAM user's keys.

## Common errors

| Error | Usual cause |
|---|---|
| `NoCredentialsError` / "Unable to locate credentials" | nothing in the chain: no profile, no role |
| `ExpiredToken` | temporary credentials or SSO session expired: sign in again |
| `InvalidClientTokenId` | the access key ID is wrong or deleted |
| `ResourceNotFoundException` for something that exists | wrong Region or wrong account |

## Try it

1. Open AWS CloudShell and run `aws sts get-caller-identity`.
2. Run `aws configure list` to see the Region and where it came from. Then run `export AWS_DEFAULT_REGION=eu-west-1` and `python3 -c "import boto3; print(boto3.session.Session().region_name)"`: boto3 now prints eu-west-1.
3. Clean up: `export AWS_DEFAULT_REGION=us-east-1`.

## Exam tips

- Applications on AWS get credentials from **roles** (execution role, task role, instance profile), never from keys in code or environment files.
- Environment variables beat the shared credentials file in the provider chain.
- `ExpiredToken` means temporary credentials need refreshing; `AccessDenied` means the identity is valid but lacks permission.
- For developers' own access, short-lived credentials from IAM Identity Center are preferred over long-lived IAM user keys.

## Key terms

- **SigV4**: the signing process for AWS API requests.
- **Named profile**: a set of credentials and settings selected with `--profile` or `AWS_PROFILE`.
- **Credential provider chain**: the ordered list of places an SDK looks for credentials.
- **Execution role**: the IAM role a Lambda function assumes when it runs.
