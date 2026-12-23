# Lab: Refuse plain HTTP and require a VPC endpoint in an S3 bucket policy

**Goal**: write an Amazon S3 bucket policy that refuses any request made without TLS, prove it from AWS CloudShell, then add an `aws:SourceVpce` condition and see why it also blocks you.

**Where and cost**: your own AWS account, in the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 20 minutes. One small object in S3 and a few requests fall within the free tier for most accounts or cost a tiny amount; check the current S3 pricing page. No VPC endpoint is created: the endpoint ID is a placeholder.

**Before you start**

- Sign in as an IAM user or role with administrator access (not the root user), Region **US East (N. Virginia)**.
- Pick your initials in lowercase, for example `ak`. Bucket names are global, so add digits if the name is taken.
- Never use the `aws:SourceVpce` statement from step 4 on a real bucket without an exception for an administrator role: it can lock everyone out, including you.

## Step 1: Create the bucket and upload a file

1. Open the **Amazon S3** console and choose **Create bucket**.
2. **Bucket type**: General purpose. **Bucket name**: `scs-lab-transit-<your-initials>`. Leave **Block all public access** on and default encryption as it is. Choose **Create bucket**.
3. Open CloudShell (the terminal icon in the top bar) and create and upload a small file:

```bash
B=scs-lab-transit-<your-initials>
echo "hello from the transit lab" > hello.txt
aws s3 cp hello.txt s3://$B/hello.txt
```

Expected output: `upload: ./hello.txt to s3://scs-lab-transit-.../hello.txt`.

## Step 2: Deny every request without TLS

1. In the S3 console open the bucket, choose the **Permissions** tab, and under **Bucket policy** choose **Edit**.
2. Paste this policy, replacing both bucket names with yours, and choose **Save changes**:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::scs-lab-transit-<your-initials>",
        "arn:aws:s3:::scs-lab-transit-<your-initials>/*"
      ],
      "Condition": { "Bool": { "aws:SecureTransport": "false" } }
    }
  ]
}
```

CLI fallback: save the JSON as `policy.json` in CloudShell (with your bucket name) and run `aws s3api put-bucket-policy --bucket $B --policy file://policy.json`. No output means it worked.

The statement is a Deny, so it wins over any Allow, for every principal. Both the bucket ARN and the objects ARN are listed, so list requests and object requests are both covered.

## Step 3: Test HTTPS and plain HTTP

1. List the bucket with the default endpoint, which uses HTTPS:

```bash
aws s3 ls s3://$B
```

Expected output: one line showing `hello.txt` and its size.

2. List it again over plain HTTP:

```bash
aws s3 ls s3://$B --endpoint-url http://s3.us-east-1.amazonaws.com
```

Expected output: `An error occurred (AccessDenied) when calling the ListObjectsV2 operation: Access Denied`. The request reached S3, but `aws:SecureTransport` was `false`, so your Deny statement refused it, even though you are an administrator.

## Step 4: Require a VPC endpoint for downloads

1. Edit the bucket policy again. Add a second statement to the `Statement` list (a comma after the first statement's closing brace), replacing the bucket name:

```json
{
  "Sid": "DenyGetUnlessFromEndpoint",
  "Effect": "Deny",
  "Principal": "*",
  "Action": "s3:GetObject",
  "Resource": "arn:aws:s3:::scs-lab-transit-<your-initials>/*",
  "Condition": { "StringNotEquals": { "aws:SourceVpce": "vpce-1a2b3c4d5e6f7a8b9" } }
}
```

   Choose **Save changes**. The endpoint ID is a placeholder; no such endpoint exists in your account.

2. In CloudShell, try to download the file:

```bash
aws s3 cp s3://$B/hello.txt ./copy.txt
```

Expected output: `fatal error: An error occurred (403) when calling the HeadObject operation: Forbidden` (or an `AccessDenied` message for `GetObject`).

3. Why: CloudShell reaches S3 over the public service endpoint, not through a VPC endpoint. For such requests the `aws:SourceVpce` key is missing, so `StringNotEquals` is true and the Deny applies. The same happens in the S3 console if you choose **Download**. This is exactly how a real team locks itself out. In production you would add an exception to the Deny, for example a `StringNotLike` on `aws:PrincipalArn` for an administrator role, and the application would reach S3 through a real gateway endpoint in its VPC.

4. Listing still works (`aws s3 ls s3://$B`), because the second statement only covers `s3:GetObject`.

## Step 5: Remove the endpoint statement

1. Edit the bucket policy and delete the `DenyGetUnlessFromEndpoint` statement (and the comma before it), so only `DenyInsecureTransport` remains. Choose **Save changes**.
2. Download again:

```bash
aws s3 cp s3://$B/hello.txt ./copy.txt && cat copy.txt
```

Expected output: `download: s3://.../hello.txt to ./copy.txt` followed by `hello from the transit lab`.

## Check your work

- The plain HTTP listing (`--endpoint-url http://...`) was refused with Access Denied, while the HTTPS listing worked.
- With the `aws:SourceVpce` statement in place, your CloudShell download was denied, and you can say why: the request did not come through the (placeholder) endpoint.
- After removing that statement, the download works again.

## Clean up

1. Empty and delete the bucket:

```bash
aws s3 rm s3://$B --recursive
aws s3 rb s3://$B
```

   Expected output: a `delete:` line for `hello.txt`, then `remove_bucket: scs-lab-transit-...`. (The bucket policy only requires HTTPS, which the CLI uses by default, so these commands work.)
2. Delete the local files: `rm -f hello.txt copy.txt policy.json`.
3. Remember for real buckets: never lock yourself out with `aws:SourceVpce`; always keep an exception for an admin role.
