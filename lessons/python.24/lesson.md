# AWS from Python with boto3: sessions, clients, paginators and errors

A nightly job writes a report and should upload it to Amazon S3, then list what is already there and give a colleague a temporary download link. You could chain AWS CLI commands in a shell script, but as soon as you need loops, error handling and logic, Python with **boto3** is the cleaner tool. The same few ideas (credentials, sessions, clients, paginators and errors) work for every AWS service.

## boto3 and botocore

**boto3** is the AWS SDK for Python. It is built on **botocore**, the lower-level library that signs requests, retries them and knows every service's API from data files. Add it with `uv add boto3` (or `pip install boto3`).

A **client** maps one-to-one onto a service's API operations. The S3 API has an operation called `ListObjectsV2`, so the client has a method `list_objects_v2`; `PutObject` becomes `put_object`. If you can find an operation in the AWS API reference, you can call it from boto3 with the same parameter names.

## Credentials: the provider chain

Never put access keys in code. boto3 finds credentials itself by trying a list of sources in order, like a set of keys tried at a door until one fits:

1. Credentials passed explicitly to a client or session (avoid this for real keys).
2. **Environment variables** such as `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` and `AWS_SESSION_TOKEN`, or `AWS_PROFILE` to pick a profile.
3. The **shared config and credentials files** (`~/.aws/config`, `~/.aws/credentials`), including **profiles**, IAM Identity Center (SSO) logins and roles to assume.
4. The **role of the compute** the code runs on: a container task role, or an EC2 instance profile through the instance metadata service. AWS Lambda functions get their role's credentials through environment variables.

On your laptop you sign in with a profile (for example `aws sso login --profile dev`); in AWS the same code picks up the role automatically. The code never changes, only where it runs.

## Sessions, regions and profiles

A **Session** holds the configuration: credentials, profile and region. `boto3.client("s3")` uses a default session; create your own when you need a specific profile or region:

```python
session = boto3.Session(profile_name="dev", region_name="eu-west-1")
s3 = session.client("s3")
```

Region and profile can also come from `AWS_DEFAULT_REGION` and `AWS_PROFILE`, which keeps them out of the code.

## Retries and timeouts

botocore retries temporary errors for you. Tune it with a `Config`:

```python
from botocore.config import Config

config = Config(retries={"max_attempts": 5, "mode": "standard"}, connect_timeout=5, read_timeout=30)
s3 = session.client("s3", config=config)
```

The `standard` retry mode retries throttling and transient errors with exponential backoff; `adaptive` also slows the client down on the client side when it is throttled. Don't add your own retry loop around these calls.

## Paginators and waiters

List operations return results in pages: `list_objects_v2` returns at most 1,000 objects per call. A **paginator** follows the continuation tokens for you:

```python
paginator = s3.get_paginator("list_objects_v2")
count = 0
for page in paginator.paginate(Bucket="my-org-reports", Prefix="logs/"):
    count += len(page.get("Contents", []))
```

Use `page.get("Contents", [])`: a page with no objects has no `Contents` key at all.

A **waiter** polls until a resource reaches a state, for example `s3.get_waiter("bucket_exists").wait(Bucket="my-org-reports")`.

## Errors

Service errors arrive as `botocore.exceptions.ClientError`. The exception carries the response, including the error **code**:

```python
from botocore.exceptions import ClientError

try:
    s3.get_object(Bucket="my-org-reports", Key="missing.json")
except ClientError as err:
    code = err.response["Error"]["Code"]
    if code == "NoSuchKey":
        print("Report not found")
    else:
        raise
```

Common codes include `NoSuchKey`, `NoSuchBucket`, `AccessDenied` and throttling errors. Handle the ones you expect and re-raise the rest. Missing credentials raise `NoCredentialsError` instead.

## Worked example: Amazon S3

```python
import boto3
from botocore.exceptions import ClientError

s3 = boto3.Session(region_name="eu-west-1").client("s3")
bucket = "my-org-reports"

s3.upload_file("report.json", bucket, "daily/report.json",
               ExtraArgs={"ContentType": "application/json"})

for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix="daily/"):
    for obj in page.get("Contents", []):
        print(obj["Key"], obj["Size"])

url = s3.generate_presigned_url("get_object", Params={"Bucket": bucket, "Key": "daily/report.json"},
                                ExpiresIn=3600)
print(url)
```

A **presigned URL** lets someone download one object for a limited time (here one hour) without AWS credentials of their own. Bucket names are global across all AWS accounts, so real names must be unique.

## Testing without an AWS account

**moto** fakes AWS APIs. In tests, wrap code in `with mock_aws():` and boto3 talks to an in-memory fake instead of AWS. moto can also run as a local server (`moto_server`), and you point a client at it with `endpoint_url="http://localhost:5000"` and dummy credentials. Nothing is created in a real account and nothing costs money.

## Try it

1. In a project, run `uv add boto3 "moto[server]"`.
2. Start `uv run moto_server` in a second terminal (it listens on port 5000).
3. Set dummy credentials: `export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=eu-west-1`.
4. In Python, create a client with `boto3.client("s3", endpoint_url="http://localhost:5000")`, create a bucket with `create_bucket(Bucket="demo", CreateBucketConfiguration={"LocationConstraint": "eu-west-1"})`, upload a file, list it with a paginator and ask for a missing key to see `NoSuchKey`.
5. Clean up: stop the moto server with Ctrl+C (everything it stored disappears) and unset the variables.

## Common mistakes

- Access keys in code or committed in a file. Use profiles, SSO and roles.
- Calling `list_objects_v2` once and missing everything after the first 1,000 objects.
- Catching `ClientError` and ignoring the code, so `AccessDenied` looks like "not found".
- Forgetting the region, then creating resources in a region you didn't expect.
- Wrapping SDK calls in extra retry loops on top of botocore's own retries.

## Key terms

- **boto3**: the AWS SDK for Python, built on botocore.
- **Client**: an object whose methods map to one service's API operations.
- **Session**: holds credentials, profile and region for creating clients.
- **Credential provider chain**: the ordered list of places boto3 looks for credentials.
- **Paginator**: a helper that follows pages of a list operation.
- **Waiter**: a helper that polls until a resource reaches a state.
- **ClientError**: the exception for service errors, with a code such as `NoSuchKey`.
- **Presigned URL**: a temporary link that grants access to one object.
