# Lab: Assume a role from code and share an object with a presigned URL

**Goal:** create a narrowly scoped IAM role, assume it with AWS STS to get temporary credentials, prove what it can and cannot do, and share a private S3 object for two minutes with a presigned URL.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 20 minutes. IAM and STS are free, and one tiny S3 object costs nothing noticeable.

**Before you start:** sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Set two variables; replace `xy` with your initials:

```bash
export ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
export BUCKET="dva-share-xy-$(date +%s)"
echo $ACCOUNT_ID $BUCKET
```

## 1. Create a private bucket with one file

```bash
aws s3 mb "s3://$BUCKET"
echo "Quarterly numbers: for the finance team only." > report.txt
aws s3 cp report.txt "s3://$BUCKET/report.txt"
```

Expected: `make_bucket: dva-share-xy-...` and `upload: ./report.txt to s3://...`. New buckets block public access by default, so the object is private.

## 2. Create the dva-reader role

1. Open **IAM > Roles > Create role**.
2. Trusted entity type: **AWS account**. Choose **This account**. Choose **Next**.
3. On **Add permissions**, select nothing and choose **Next**.
4. Role name: `dva-reader`. Choose **Create role**.
5. Open `dva-reader`. On the **Permissions** tab, choose **Add permissions > Create inline policy**, switch to **JSON** and paste the policy below. Replace `BUCKET-NAME` with your bucket name from `echo $BUCKET`.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadOneBucket",
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::BUCKET-NAME/*"
    }
  ]
}
```

6. Choose **Next**. Policy name: `dva-reader-s3`. Choose **Create policy**.

The trust policy the console wrote names `arn:aws:iam::<your-account>:root` as the principal. That means "this account decides": any identity in your account whose own policies allow `sts:AssumeRole` on this role can assume it. Your admin identity can.

CLI fallback:

```bash
aws iam create-role --role-name dva-reader --assume-role-policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"AWS\":\"arn:aws:iam::${ACCOUNT_ID}:root\"},\"Action\":\"sts:AssumeRole\"}]}"
aws iam put-role-policy --role-name dva-reader --policy-name dva-reader-s3 --policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":\"s3:GetObject\",\"Resource\":\"arn:aws:s3:::${BUCKET}/*\"}]}"
```

## 3. Assume the role and check the identity

```bash
read AK SK ST < <(aws sts assume-role \
  --role-arn "arn:aws:iam::${ACCOUNT_ID}:role/dva-reader" \
  --role-session-name dva-lab-session \
  --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken]' --output text)
export AWS_ACCESS_KEY_ID=$AK AWS_SECRET_ACCESS_KEY=$SK AWS_SESSION_TOKEN=$ST
aws sts get-caller-identity --query Arn --output text
```

Expected: `arn:aws:sts::<account>:assumed-role/dva-reader/dva-lab-session`. Environment variables come first in the credential provider chain, so every CLI and SDK call in this shell now uses the role. If `assume-role` fails right after you created the role, wait ten seconds and run it again. The temporary credentials last one hour by default.

## 4. Use the role, then hit its limits

```bash
aws s3 cp "s3://$BUCKET/report.txt" -
aws s3 ls "s3://$BUCKET"
aws s3 ls
```

Expected:

- The first command prints the file's text.
- The second fails with `An error occurred (AccessDenied) when calling the ListObjectsV2 operation`. Listing needs `s3:ListBucket` on the bucket, which the role doesn't have.
- The third fails with `AccessDenied` for `ListBuckets`. The role can't list any bucket in the account, including your other buckets.

Read the message: it names the assumed-role ARN and the action that was denied, which is usually all you need to fix a policy.

## 5. Go back to your identity and presign a URL

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AK SK ST
aws sts get-caller-identity --query Arn --output text
```

The ARN is your admin identity again. Now generate a URL that is valid for 120 seconds:

```bash
cat > presign.py <<'EOF'
import os

import boto3
from botocore.config import Config

s3 = boto3.client("s3", region_name="us-east-1", config=Config(signature_version="s3v4"))
url = s3.generate_presigned_url(
    "get_object",
    Params={"Bucket": os.environ["BUCKET"], "Key": "report.txt"},
    ExpiresIn=120,
)
print(url)
EOF
URL=$(python3 presign.py)
echo "$URL"
curl -s "$URL"; echo
```

Expected: a long URL with `X-Amz-Expires=120` and `X-Amz-Signature=...`, then the file's text from curl. Anyone with this URL can read the object until it expires, using your permissions. Generating it makes no call to AWS; the signature is computed locally from your credentials.

## 6. Let it expire

Wait just over two minutes, then run the same request again:

```bash
sleep 125
curl -s "$URL"; echo
```

Expected: XML with `<Code>AccessDenied</Code>` and `<Message>Request has expired</Message>`. A presigned URL also stops working early if the credentials that signed it expire first, which matters when you sign with a role's temporary credentials.

## Check your work

- `get-caller-identity` showed `assumed-role/dva-reader/dva-lab-session`.
- As the role you could read `report.txt` but listing the bucket and listing buckets were denied.
- The presigned URL returned the file within 120 seconds and `Request has expired` after.

## Clean up

Make sure you are back on your own identity (the `unset` in step 5), then:

```bash
aws s3 rb "s3://$BUCKET" --force
aws iam delete-role-policy --role-name dva-reader --policy-name dva-reader-s3
aws iam delete-role --role-name dva-reader
rm -f report.txt presign.py
```

Expected: `delete: s3://.../report.txt` and `remove_bucket: ...`; the IAM commands print nothing. The next lab doesn't need anything from this one.
