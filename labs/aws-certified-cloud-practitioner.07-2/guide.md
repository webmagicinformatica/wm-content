# Lab: Do one job three ways: the console, the AWS CLI and an SDK

**Goal:** create an Amazon S3 bucket and upload a file from the AWS Management Console, list and download it with the AWS CLI, and do the same from a short Python program that uses the AWS SDK (boto3), so you can see that all three call the same AWS APIs.

**Where and cost:** your own AWS account, in the AWS Management Console and AWS CloudShell in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. A bucket with a few small files and a few requests costs a fraction of a cent, covered by your Free Tier credits. Delete the bucket at the end.

**Before you start:** sign in as your admin identity and check the Region is `us-east-1`.

## 1. The console

1. Open **Amazon S3** and choose **Create bucket**.
2. **Bucket type**: **General purpose**. **Bucket name**: `clf-lab-3ways-` followed by your initials and a few random digits, for example `clf-lab-3ways-ab4821`. Bucket names are global across all AWS accounts, so they must be unique.
3. Keep **Block all public access** turned on, and keep every other default. Choose **Create bucket**.
4. Open the bucket, choose **Upload**, then **Add files**, pick any small text file from your computer (or create `hello.txt` with one line in it first), and choose **Upload**.

The console is best for exploring and one-off jobs: you see every option, and nothing to remember.

## 2. The AWS CLI

1. Open **AWS CloudShell**. It already has the AWS CLI and your sign-in credentials.
2. Set your bucket name and list the buckets that start with `clf-lab`:

```bash
BUCKET=clf-lab-3ways-ab4821   # your bucket name
aws s3 ls | grep clf-lab
```

3. List the bucket and download the file:

```bash
aws s3 ls s3://$BUCKET/
aws s3 cp s3://$BUCKET/hello.txt .     # use your file's name
cat hello.txt
```

4. Upload a second file from the CLI:

```bash
date > from-cli.txt
aws s3 cp from-cli.txt s3://$BUCKET/
```

5. Use the lower-level `s3api` command, which maps one-to-one to an S3 API action, and see the object's metadata:

```bash
aws s3api head-object --bucket $BUCKET --key from-cli.txt
```

You see `ContentLength`, `ETag`, `LastModified` and `ServerSideEncryption: AES256`: S3 encrypts every new object by default.

The CLI is best for repeatable jobs and scripts: one command does what took several clicks.

## 3. An SDK (Python and boto3)

CloudShell has Python 3 and boto3, the AWS SDK for Python, installed.

1. Create a small program:

```bash
cat > list_bucket.py <<'PY'
import sys
import boto3

bucket = sys.argv[1]
s3 = boto3.client("s3", region_name="us-east-1")

s3.put_object(Bucket=bucket, Key="from-sdk.txt", Body=b"Written by boto3\n")

names = [b["Name"] for b in s3.list_buckets()["Buckets"]]
print("Buckets I can see:", len(names))

for obj in s3.list_objects_v2(Bucket=bucket).get("Contents", []):
    print(f'{obj["Key"]:20} {obj["Size"]:6} bytes')
PY
```

2. Run it:

```bash
python3 list_bucket.py $BUCKET
```

You see the number of buckets in your account, then three objects: your console upload, `from-cli.txt` and `from-sdk.txt`, with their sizes.

The SDK is how applications use AWS: the same `PutObject` and `ListObjectsV2` API actions, called from code in Python, Java, JavaScript, Go, .NET and other languages.

## 4. See that they all called the same API

1. Open **CloudTrail**, then **Event history**. Management events are recorded for free; reading and writing objects are data events, which are only recorded if a trail is set up for them, so look for the bucket-level calls instead.
2. Set the filter **Event source** to `s3.amazonaws.com`. Set the filter to **User name** and your user name if the list is long. Find **CreateBucket** (from the console) and the **ListBuckets** events: the console makes some itself, `aws s3 ls` made one, and your Python program made one. Open each and compare **userAgent**: the console, the CLI (`aws-cli/2...`) and boto3 (`Boto3/...`) identify themselves differently, but the API action and your identity are the same.

Events can take up to 5 minutes to appear.

A fourth way, infrastructure as code with AWS CloudFormation, describes the bucket in a template instead of creating it step by step; the CloudFormation lab in this section shows it.

## Check your work

- The bucket holds three objects: one uploaded in the console, one from the CLI and one from boto3.
- `head-object` shows `ServerSideEncryption` set to `AES256`.
- CloudTrail shows **CreateBucket**, and **ListBuckets** events with an `aws-cli` user agent and a `Boto3` user agent.

## Clean up

```bash
aws s3 rb s3://$BUCKET --force
rm -f hello.txt from-cli.txt list_bucket.py   # use your file's name instead of hello.txt if different
```

`rb --force` deletes every object and then the bucket. The output ends with `remove_bucket: clf-lab-3ways-...`.

## Troubleshooting

- **`BucketAlreadyExists`**: someone, in any account, already has that name; add more random digits.
- **`NoSuchKey` when copying**: the file name in S3 is case-sensitive and must match exactly; check it with `aws s3 ls s3://$BUCKET/`.
- **`ModuleNotFoundError: No module named 'boto3'`**: run `pip3 install --user boto3` and try again.
