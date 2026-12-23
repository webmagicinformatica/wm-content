# Lab: Assume a role with temporary credentials and share a file with a presigned URL

**Goal:** create a read-only role, assume it with AWS STS and use its temporary credentials, see an action denied, then share one private S3 object for five minutes with a presigned URL and find the `AssumeRole` event in CloudTrail.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 20 minutes. IAM roles and STS have no charge. One tiny S3 object for a few minutes costs a fraction of a cent, and the clean-up removes it.

**Before you start:** sign in with the admin identity from the lab account setup (not the root user), check that the Region selector shows **N. Virginia**, and open **CloudShell**. Run `aws sts get-caller-identity` and confirm the ARN is your admin user or Identity Center role.

## Step 1: Create the role scs-lab-readonly

The trust policy below trusts your own account, so any identity in the account that has `sts:AssumeRole` permission (your admin identity does) can assume the role.

1. In CloudShell, save your account ID and write the trust policy:

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

cat > trust.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::${ACCOUNT_ID}:root" },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF
```

2. Create the role and attach the AWS managed `ReadOnlyAccess` policy:

```bash
aws iam create-role --role-name scs-lab-readonly \
  --assume-role-policy-document file://trust.json \
  --query 'Role.Arn' --output text

aws iam attach-role-policy --role-name scs-lab-readonly \
  --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess
```

The first command prints the role ARN, `arn:aws:iam::111122223333:role/scs-lab-readonly` with your account ID. The second prints nothing when it succeeds.

3. In the console, open **IAM > Roles > scs-lab-readonly**. On the **Permissions** tab you see `ReadOnlyAccess`; on **Trust relationships** you see your account as the trusted principal. (The `:root` in the ARN means the whole account, not the root user.)

**Console alternative:** **IAM > Roles > Create role**, **Trusted entity type:** **AWS account**, **This account**, **Next**, select `ReadOnlyAccess`, **Next**, **Role name:** `scs-lab-readonly`, **Create role**.

## Step 2: Assume the role and export the credentials

IAM changes can take a few seconds to apply, so wait about ten seconds, then run:

```bash
creds=$(aws sts assume-role \
  --role-arn "arn:aws:iam::${ACCOUNT_ID}:role/scs-lab-readonly" \
  --role-session-name lab-session \
  --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken,Expiration]' --output text)

read -r AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN EXPIRATION <<< "$creds"
export AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
echo "Expires: $EXPIRATION"

aws sts get-caller-identity
```

You see the expiry time, about one hour from now (the default). The ARN is now `arn:aws:sts::111122223333:assumed-role/scs-lab-readonly/lab-session`: the role, then your session name. The access key ID starts with `ASIA`, which marks a temporary credential.

## Step 3: Try to create a bucket with the role

```bash
aws s3 mb "s3://scs-lab-<your-initials>-${ACCOUNT_ID}"
```

Replace `<your-initials>` with lowercase letters. The command fails with `make_bucket failed` and an `AccessDenied` error for the `CreateBucket` operation. Depending on the service, the message can name the assumed-role session and the missing action. `ReadOnlyAccess` lets the role read and list, but never create.

## Step 4: Go back to your admin identity and make a presigned URL

1. Remove the role's credentials from the shell and check who you are:

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
aws sts get-caller-identity --query Arn --output text
```

The ARN is your admin identity again.

2. Create a private bucket, upload a small file and make a URL valid for 300 seconds:

```bash
BUCKET="scs-lab-<your-initials>-${ACCOUNT_ID}"
aws s3 mb "s3://${BUCKET}" --region us-east-1

echo "Hello from the STS lab" > hello.txt
aws s3 cp hello.txt "s3://${BUCKET}/hello.txt"

aws s3 presign "s3://${BUCKET}/hello.txt" --expires-in 300
```

You see `make_bucket: ...`, then `upload: ./hello.txt to s3://.../hello.txt`, then a long `https://` URL with `X-Amz-Expires=300` and a signature in it. New buckets block public access by default, so the object itself is private.

3. Copy the URL and open it in a new browser tab, or a private window. The text `Hello from the STS lab` appears, without any sign-in.
4. Wait at least five minutes and reload the tab. You get an `AccessDenied` XML response with a message that the request has expired.

If the URL stops working earlier than five minutes, that is expected too: CloudShell signs with its own temporary credentials, and a presigned URL can't outlive the credentials that signed it.

## Step 5: Find the AssumeRole event in CloudTrail

1. Open **CloudTrail > Event history** in us-east-1.
2. Under **Lookup attributes**, choose **Event name** and type `AssumeRole`.
3. Open the event from a few minutes ago and choose **View event** (or scroll to **Event record**).
4. In `requestParameters`, find `roleArn` (your `scs-lab-readonly` role) and `roleSessionName` (`lab-session`). In `responseElements`, `assumedRoleUser` shows the assumed-role ARN, and `credentials` shows the temporary access key ID and expiration, but never the secret.

CLI version:

```bash
aws cloudtrail lookup-events --region us-east-1 \
  --lookup-attributes AttributeKey=EventName,AttributeValue=AssumeRole \
  --max-results 3 --query 'Events[].CloudTrailEvent' --output text
```

Events can take several minutes to appear.

## Check your work

- In step 2, `get-caller-identity` showed the assumed-role ARN ending in `scs-lab-readonly/lab-session`.
- In step 3, bucket creation was denied while you used the role.
- In step 4, the presigned URL showed the file, then failed after it expired.
- The `AssumeRole` event shows your role ARN and session name in `requestParameters`.

## Clean up

Delete the object and the bucket, detach `ReadOnlyAccess`, delete the role and unset the variables. Run these as your admin identity:

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
aws s3 rm "s3://${BUCKET}/hello.txt"
aws s3 rb "s3://${BUCKET}"

aws iam detach-role-policy --role-name scs-lab-readonly \
  --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess
aws iam delete-role --role-name scs-lab-readonly

rm -f trust.json hello.txt
```

You see `delete:` and `remove_bucket:` lines; the IAM commands print nothing. If CloudShell restarted and the variables are empty, set `ACCOUNT_ID` and `BUCKET` again as in steps 1 and 4. In the console, **IAM > Roles** no longer lists `scs-lab-readonly`, and **S3 > Buckets** no longer lists your lab bucket. Keep your budget and MFA.
