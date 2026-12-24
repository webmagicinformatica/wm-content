# Lab: Create a role and switch to it from the console and from AWS CloudShell

## Goal

A role has no password and no long-lived keys. Someone it trusts assumes it and gets temporary credentials. You create a read-only role, use it from the console with **Switch role**, then use the same role from the CLI with `aws sts assume-role`, and see when its credentials expire.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell in your browser.
- **Time:** about 25 minutes.
- **Cost:** nothing. IAM, STS and CloudShell are free, and every action you try as the role is a read or a denied write.

## Before you start

Sign in through your IAM Identity Center access portal as your admin user, as in the earlier labs. Nothing from the policy simulator lab is needed.

## Step 1: Create the ReadOnlyLab role

1. Open **IAM > Roles > Create role**.
2. **Trusted entity type:** AWS account. **An AWS account:** This account. Leave **Require external ID** and **Require MFA** unticked. Choose **Next**.
3. In **Permissions policies**, search for `ReadOnlyAccess` and tick the AWS managed policy with exactly that name (not one of the service-specific ones). Choose **Next**.
4. **Role name:** `ReadOnlyLab`. Choose **Create role**.
5. Copy your 12-digit account ID from the account menu at the top right. You need it in Step 3.

## Step 2: Read the two policies

Open **Roles > ReadOnlyLab**.

1. On the **Trust relationships** tab you see the trust policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::111122223333:root" },
      "Action": "sts:AssumeRole",
      "Condition": {}
    }
  ]
}
```

   `...:root` here means "this account", not the root user. The account delegates the decision to its own IAM policies: any identity in the account whose permissions allow `sts:AssumeRole` on this role can use it. Your AdministratorAccess sign-in can.
2. On the **Permissions** tab you see `ReadOnlyAccess`, an AWS managed policy that allows `Get*`, `List*`, `Describe*` and similar read actions across most services.

In one sentence each, write down: the **trust policy** controls who can assume the role; the **permissions policy** controls what the role can do once assumed.

## Step 3: Switch role in the console

1. Open the account menu at the top right and choose **Switch role**. (If you have turned on multi-session support, choose **Add session** and then **Switch role**; the role opens as a separate session.)
2. **Account ID:** your account ID. **IAM role name:** `ReadOnlyLab`. **Display name:** `ReadOnlyLab`. Pick a **Display color**, for example yellow. Choose **Switch Role**.
3. The top bar now shows `ReadOnlyLab` in that colour.
4. Open **S3** and browse your buckets: reading works.
5. Choose **Create bucket**, enter any unique name, for example `readonly-test-20261224`, and choose **Create bucket**. Creation fails with a message that your assumed role (`assumed-role/ReadOnlyLab/...`) is not authorized to perform `s3:CreateBucket`. That is the permissions policy doing its job.
6. Open the account menu and choose **Switch back** to return to your admin sign-in. (With multi-session support, sign out of the `ReadOnlyLab` session instead; your admin session stays signed in.)

## Step 4: Assume the role in CloudShell

1. Open **CloudShell** from the top bar. Check that you are your admin user first:

```bash
aws sts get-caller-identity --query Arn --output text
```

   It prints your `AWSReservedSSO_AdministratorAccess_...` assumed-role ARN (or your IAM user ARN if you used the IAM user fallback in the first lab).

2. Assume the role and keep the returned credentials in a variable:

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
CREDS=$(aws sts assume-role \
  --role-arn arn:aws:iam::$ACCOUNT_ID:role/ReadOnlyLab \
  --role-session-name cli-lab \
  --query Credentials --output json)
echo "$CREDS" | jq '{AccessKeyId, Expiration}'
```

   You see an access key ID starting with `ASIA` (temporary keys start with ASIA; long-lived keys start with AKIA) and an **Expiration** time about one hour from now, in UTC. One hour is the default session length.

3. Export the three values. Environment variables take priority over CloudShell's own credentials:

```bash
export AWS_ACCESS_KEY_ID=$(echo "$CREDS" | jq -r .AccessKeyId)
export AWS_SECRET_ACCESS_KEY=$(echo "$CREDS" | jq -r .SecretAccessKey)
export AWS_SESSION_TOKEN=$(echo "$CREDS" | jq -r .SessionToken)
```

   Never paste these values anywhere else. They are short-lived, but anyone holding them can act as the role until they expire.

## Step 5: Use the role from the CLI

```bash
aws sts get-caller-identity --query Arn --output text
aws s3 ls
aws s3 mb s3://readonly-test-$ACCOUNT_ID
echo "$CREDS" | jq -r .Expiration
```

- The first command prints `arn:aws:sts::111122223333:assumed-role/ReadOnlyLab/cli-lab` (with your account ID): the same role as the console, now with your session name.
- `aws s3 ls` lists your buckets (or prints nothing if you have none). Reading is allowed.
- `aws s3 mb` fails with `An error occurred (AccessDenied) when calling the CreateBucket operation`. Writing is not allowed.
- The last command prints the expiry time. After it, every call fails with an `ExpiredToken` error until you assume the role again.

## Check your work

- You switched to `ReadOnlyLab` in the console and saw the create-bucket attempt denied.
- In CloudShell, `get-caller-identity` showed `assumed-role/ReadOnlyLab/cli-lab`, `aws s3 ls` worked and `aws s3 mb` was denied.
- You noted the credentials' **Expiration** time.

## Clean up

1. In CloudShell, go back to your own identity:

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN CREDS
aws sts get-caller-identity --query Arn --output text
```

   The ARN shows your AdministratorAccess sign-in again. Typing `exit` to close the CloudShell session also clears them.
2. In the console (as your admin user, not the role), open **IAM > Roles**, select `ReadOnlyLab`, choose **Delete**, type `ReadOnlyLab` and confirm.
