# Lab: Create a least-privilege role and assume it from CloudShell

**Goal:** create an IAM role that can only list your buckets and read objects in one lab bucket, assume it with AWS STS from CloudShell, and see least privilege at work when a bucket creation is denied.

**Where and cost:** your own AWS account, in the AWS Management Console and AWS CloudShell, Region us-east-1. About 20 minutes. IAM roles and STS are free; one small S3 bucket with one tiny object costs nothing noticeable, and you delete it at the end.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell** from the top bar.

## Part 1: Create the lab bucket and a test object

1. In CloudShell, set a few variables. The bucket name must be globally unique, so it includes your account ID:

   ```bash
   ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
   BUCKET=saa-lab-reader-$ACCOUNT_ID
   echo $BUCKET
   ```

   You should see a name like `saa-lab-reader-` followed by your 12-digit account ID.

2. Create the bucket and put one object in it:

   ```bash
   aws s3 mb s3://$BUCKET
   echo "hello from the lab" > hello.txt
   aws s3 cp hello.txt s3://$BUCKET/hello.txt
   ```

   You should see `make_bucket: saa-lab-reader-...` and then `upload: ./hello.txt to s3://.../hello.txt`.

## Part 2: Create the role with a trust policy

3. Write a trust policy that trusts your own account. Trusting the account's `root` principal means "this account", and your admin identity's own IAM permissions then decide who may assume the role:

   ```bash
   cat > trust.json <<JSON
   {
     "Version": "2012-10-17",
     "Statement": [{
       "Effect": "Allow",
       "Principal": { "AWS": "arn:aws:iam::$ACCOUNT_ID:root" },
       "Action": "sts:AssumeRole"
     }]
   }
   JSON
   ```

4. Create the role:

   ```bash
   aws iam create-role --role-name saa-lab-s3-reader \
     --assume-role-policy-document file://trust.json \
     --query Role.Arn --output text
   ```

   The output is the role ARN, `arn:aws:iam::<account-id>:role/saa-lab-s3-reader`.

## Part 3: Attach a least-privilege inline policy

5. Write a permissions policy that allows only listing buckets and reading objects in the lab bucket:

   ```bash
   cat > reader.json <<JSON
   {
     "Version": "2012-10-17",
     "Statement": [
       { "Effect": "Allow", "Action": "s3:ListAllMyBuckets", "Resource": "*" },
       { "Effect": "Allow", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::$BUCKET/*" }
     ]
   }
   JSON
   aws iam put-role-policy --role-name saa-lab-s3-reader \
     --policy-name s3-reader --policy-document file://reader.json
   ```

   `put-role-policy` prints nothing when it succeeds.

6. Check it in the console: open **IAM > Roles**, search for `saa-lab-s3-reader` and open it. On the **Permissions** tab you should see the inline policy `s3-reader`; on the **Trust relationships** tab, your account as the trusted entity.

## Part 4: Assume the role

7. Wait about 10 seconds for IAM changes to take effect, then call AssumeRole and export the three returned values:

   ```bash
   read -r AK SK ST <<< "$(aws sts assume-role \
     --role-arn arn:aws:iam::$ACCOUNT_ID:role/saa-lab-s3-reader \
     --role-session-name lab-session \
     --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken]' --output text)"
   export AWS_ACCESS_KEY_ID=$AK AWS_SECRET_ACCESS_KEY=$SK AWS_SESSION_TOKEN=$ST
   ```

   If you see `AccessDenied` here, wait a few more seconds and run it again.

8. Confirm who you are now:

   ```bash
   aws sts get-caller-identity
   ```

   The `Arn` now looks like `arn:aws:sts::<account-id>:assumed-role/saa-lab-s3-reader/lab-session`. These credentials expire after one hour by default.

## Part 5: Test least privilege

9. List your buckets and read the object. Both are allowed:

   ```bash
   aws s3 ls
   aws s3 cp s3://$BUCKET/hello.txt -
   ```

   You should see your buckets, then the line `hello from the lab`.

10. Try to create a bucket:

    ```bash
    aws s3 mb s3://$BUCKET-second
    ```

    You should see `make_bucket failed` with `An error occurred (AccessDenied) when calling the CreateBucket operation`. The role has no `s3:CreateBucket` permission, so the request is denied even though your admin identity could do it.

## Part 6: Return to your admin identity

11. Unset the variables and check your identity again:

    ```bash
    unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
    aws sts get-caller-identity
    ```

    The ARN shows your admin identity again.

## Check your work

- While using the role, `aws sts get-caller-identity` showed the `assumed-role/saa-lab-s3-reader/lab-session` ARN.
- `aws s3 ls` worked with the role, and `aws s3 mb` was denied with `AccessDenied`.
- After unsetting the variables, `get-caller-identity` showed your admin identity.

## Clean up

Run these as your admin identity (after step 11). Nothing from this lab is needed later.

```bash
aws iam delete-role-policy --role-name saa-lab-s3-reader --policy-name s3-reader
aws iam delete-role --role-name saa-lab-s3-reader
aws s3 rm s3://$BUCKET --recursive
aws s3 rb s3://$BUCKET
rm -f trust.json reader.json hello.txt
unset AK SK ST BUCKET ACCOUNT_ID
```

If CloudShell timed out and the variables are gone, set `ACCOUNT_ID` and `BUCKET` again as in step 1 first. In the console, **IAM > Roles** should no longer list `saa-lab-s3-reader`, and **S3 > Buckets** should no longer list the lab bucket.
