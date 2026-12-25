# Lab: Write a least-privilege IAM policy and test it with the policy simulator

## Goal

You write a policy that lets a role read one S3 bucket and nothing else, then prove it with the IAM policy simulator before anyone uses it. You will see the three possible answers AWS gives: allowed, implicitly denied (nothing allowed it) and explicitly denied (a Deny statement matched).

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell in your browser.
- **Time:** about 30 minutes.
- **Cost:** nothing worth measuring. IAM and the policy simulator are free; one tiny file in S3 costs a fraction of a cent, and you delete it at the end.

## Before you start

Sign in through your IAM Identity Center access portal as your admin user (from the lab where you secured the account). Work in your home Region.

## Step 1: Create a bucket with one file

1. Open **S3** and choose **Create bucket**.
2. **Bucket type:** General purpose. **Bucket name:** a globally unique name in lowercase, for example `iam-lab-asha-20261224`. Leave every other setting at its default (ACLs disabled, **Block all public access** on, SSE-S3 encryption) and choose **Create bucket**.
3. On your computer, create a text file `hello.txt` containing one line, for example `hello from the IAM lab`.
4. Open the bucket, choose **Upload > Add files**, pick `hello.txt` and choose **Upload**.

Write down your bucket name. The steps below use `iam-lab-asha-20261224`; use yours instead.

## Step 2: Create the policy in the visual editor

1. Open **IAM > Policies > Create policy**. The **Policy editor** opens on **Visual**.
2. **Select a service:** `S3`.
3. Under **Actions allowed**, type `ListBucket` in the filter and tick **ListBucket**. Clear the filter, type `GetObject` and tick **GetObject**. Tick nothing else.
4. Under **Resources** choose **Specific**.
   - Next to **bucket**, choose **Add ARNs**. **Resource bucket name:** your bucket name. Choose **Add ARNs**.
   - Next to **object**, choose **Add ARNs**. **Resource bucket name:** your bucket name; tick **Any object name**. Choose **Add ARNs**.
5. Switch the editor to **JSON** and read what it wrote. It should look like this:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "VisualEditor0",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:ListBucket"],
      "Resource": [
        "arn:aws:s3:::iam-lab-asha-20261224/*",
        "arn:aws:s3:::iam-lab-asha-20261224"
      ]
    }
  ]
}
```

   `ListBucket` applies to the bucket ARN; `GetObject` applies to the objects (`/*`). The editor puts both in one statement, which is fine.
6. Choose **Next**. **Policy name:** `S3ReadOneBucket`. Choose **Create policy**.

## Step 3: Create a role that uses the policy

1. Open **IAM > Roles > Create role**.
2. **Trusted entity type:** AWS account. **An AWS account:** This account. Choose **Next**.
3. Search for `S3ReadOneBucket`, tick it, choose **Next**.
4. **Role name:** `S3ReadLabRole`. Choose **Create role**.

## Step 4: Test the role in the policy simulator

1. Open the simulator at `https://policysim.aws.amazon.com` (also linked from the IAM dashboard under **Tools > Policy simulator**). It opens in a new tab and uses your current sign-in.
2. In the left pane, change **Users, Groups, and Roles** to **Roles** and select `S3ReadLabRole`. Its policy `S3ReadOneBucket` appears, ticked.
3. On the right, **Select service:** Amazon S3. **Select actions:** tick `GetObject`, `PutObject` and `DeleteBucket`.
4. Expand each action and set its **Resource**:
   - GetObject and PutObject: `arn:aws:s3:::iam-lab-asha-20261224/hello.txt`
   - DeleteBucket: `arn:aws:s3:::iam-lab-asha-20261224`
5. Choose **Run Simulation**. You should see **GetObject: allowed**, and **PutObject** and **DeleteBucket: denied**. Expand a denied row: it says **Implicitly denied (no matching statements)**. Nothing denied them; nothing allowed them either.

## Step 5: Add an explicit Deny and test again

1. Back in IAM, open **Policies > S3ReadOneBucket > Edit**, switch to **JSON** and replace the policy with this (your bucket name in all three places):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadOneBucket",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:ListBucket"],
      "Resource": [
        "arn:aws:s3:::iam-lab-asha-20261224/*",
        "arn:aws:s3:::iam-lab-asha-20261224"
      ]
    },
    {
      "Sid": "DenyPrivatePrefix",
      "Effect": "Deny",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::iam-lab-asha-20261224/private/*"
    }
  ]
}
```

2. Choose **Next**, then **Save changes**.
3. In the simulator tab, select the role again so it reloads the policy. Set GetObject's **Resource** to `arn:aws:s3:::iam-lab-asha-20261224/private/report.txt` and choose **Run Simulation**.
4. GetObject now shows **denied**, and the detail says **Explicitly denied**. The Allow still matches, but an explicit Deny always wins. Set the resource back to `.../hello.txt` and run again: allowed.

CLI fallback in CloudShell (same tests, one command):

```bash
BUCKET=iam-lab-asha-20261224
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
for ARN in "arn:aws:s3:::$BUCKET/hello.txt" "arn:aws:s3:::$BUCKET/private/report.txt" "arn:aws:s3:::$BUCKET"; do
  aws iam simulate-principal-policy \
    --policy-source-arn arn:aws:iam::$ACCOUNT_ID:role/S3ReadLabRole \
    --action-names s3:GetObject s3:PutObject s3:DeleteBucket \
    --resource-arns "$ARN" \
    --query 'EvaluationResults[].[EvalActionName,EvalResourceName,EvalDecision]' --output table
done
```

Look at the GetObject rows: `allowed` for `hello.txt`, `explicitDeny` for `private/report.txt`. PutObject and DeleteBucket show `implicitDeny`. (Rows that pair an object action with the bucket ARN, or the reverse, are not meaningful tests; ignore them.)

## Check your work

The simulator shows:

- `s3:GetObject` on `hello.txt`: allowed.
- `s3:PutObject` and `s3:DeleteBucket`: implicitly denied.
- `s3:GetObject` on `private/report.txt`: explicitly denied.

## Clean up

1. **S3:** open the bucket, tick `hello.txt`, choose **Delete**, type `permanently delete` and confirm. Then go back to **Buckets**, select the bucket, choose **Delete**, type the bucket name and confirm.
2. **IAM > Roles:** select `S3ReadLabRole`, choose **Delete**, type the role name and confirm.
3. **IAM > Policies:** select `S3ReadOneBucket`, choose **Actions > Delete**, type the policy name and confirm.

The next lab creates its own role, so nothing from this one needs to stay.
