# Lab: Delegate role creation safely with a permissions boundary

**Goal:** let a "delegated admin" role create new roles only when they carry a permissions boundary, then prove that even a new role with `AdministratorAccess` can't step outside that boundary.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 25 minutes. IAM, AWS STS, CloudShell and the IAM Policy Simulator have no charge, and nothing in this lab creates a paid resource.

**Before you start:**

- Sign in as your admin user (IAM Identity Center or IAM), not the root user.
- Set the console Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell** from the toolbar.
- In CloudShell, save your account ID in a variable. Every command below uses it:

```bash
export ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo $ACCOUNT_ID
```

You should see your 12-digit account ID. If CloudShell restarts, run this again.

## 1. Create the boundary policy

1. In the IAM console, choose **Policies > Create policy**.
2. Switch the policy editor to **JSON** and replace the text with:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "BoundaryS3AndLogsOnly",
      "Effect": "Allow",
      "Action": ["s3:*", "logs:*"],
      "Resource": "*"
    }
  ]
}
```

3. Choose **Next**. Policy name: `scs-lab-boundary`. Choose **Create policy**.

This policy will never grant anything by itself. It only sets the maximum for any role that carries it.

## 2. Create the delegated admin role

1. Choose **Roles > Create role**.
2. Trusted entity type: **AWS account**. Select **This account**. Choose **Next**.
3. On **Add permissions**, select nothing and choose **Next**.
4. Role name: `scs-lab-delegated-admin`. Choose **Create role**.
5. Open the new role. On the **Permissions** tab choose **Add permissions > Create inline policy**, switch to **JSON** and paste the policy below. Replace `111122223333` with your account ID (from `echo $ACCOUNT_ID`).

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "CreateOnlyWithBoundary",
      "Effect": "Allow",
      "Action": [
        "iam:CreateRole",
        "iam:AttachRolePolicy",
        "iam:PutRolePermissionsBoundary"
      ],
      "Resource": "*",
      "Condition": {
        "StringEquals": {
          "iam:PermissionsBoundary": "arn:aws:iam::111122223333:policy/scs-lab-boundary"
        }
      }
    }
  ]
}
```

6. Choose **Next**. Policy name: `scs-lab-delegate`. Choose **Create policy**.

The role can now create roles and attach policies, but only when the target role carries `scs-lab-boundary`. In a real account you would also deny `iam:DeleteRolePermissionsBoundary` and edits to the boundary policy, and limit `iam:PassRole`.

## 3. Create roles as the delegated admin

1. In CloudShell, write a trust policy for the role you'll create. It trusts your own account, so you can assume the new role later:

```bash
cat > trust.json <<EOF
{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"AWS":"arn:aws:iam::${ACCOUNT_ID}:root"},"Action":"sts:AssumeRole"}]}
EOF
```

2. Assume the delegated admin role and put its temporary credentials in environment variables:

```bash
read AK SK ST < <(aws sts assume-role \
  --role-arn arn:aws:iam::${ACCOUNT_ID}:role/scs-lab-delegated-admin \
  --role-session-name delegated \
  --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken]' --output text)
export AWS_ACCESS_KEY_ID=$AK AWS_SECRET_ACCESS_KEY=$SK AWS_SESSION_TOKEN=$ST
aws sts get-caller-identity --query Arn --output text
```

The ARN should end in `assumed-role/scs-lab-delegated-admin/delegated`. If assume-role fails straight after creating the role, wait a few seconds and try again.

3. Try to create a role **without** the boundary:

```bash
aws iam create-role --role-name scs-lab-app-role \
  --assume-role-policy-document file://trust.json
```

Expected: `AccessDenied`. The message says the session is not authorized to perform `iam:CreateRole` because no identity-based policy allows it. The condition didn't match, so nothing allowed the call.

4. Now create it **with** the boundary:

```bash
aws iam create-role --role-name scs-lab-app-role \
  --assume-role-policy-document file://trust.json \
  --permissions-boundary arn:aws:iam::${ACCOUNT_ID}:policy/scs-lab-boundary
```

Expected: a JSON description of the new role, including a `PermissionsBoundary` block that names `scs-lab-boundary`.

## 4. Give the new role AdministratorAccess and test it

1. Still as the delegated admin, attach the AWS managed `AdministratorAccess` policy:

```bash
aws iam attach-role-policy --role-name scs-lab-app-role \
  --policy-arn arn:aws:iam::aws:policy/AdministratorAccess
```

No output means it worked. It is allowed because the target role carries the boundary.

2. Return to your own admin credentials, then assume the new role:

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
read AK SK ST < <(aws sts assume-role \
  --role-arn arn:aws:iam::${ACCOUNT_ID}:role/scs-lab-app-role \
  --role-session-name bounded \
  --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken]' --output text)
export AWS_ACCESS_KEY_ID=$AK AWS_SECRET_ACCESS_KEY=$SK AWS_SESSION_TOKEN=$ST
aws sts get-caller-identity --query Arn --output text
```

The ARN should end in `assumed-role/scs-lab-app-role/bounded`.

3. List your buckets (this calls `s3:ListAllMyBuckets`):

```bash
aws s3 ls
```

Expected: your bucket list, or no output if you have no buckets. No error.

4. Try an EC2 call:

```bash
aws ec2 describe-instances --region us-east-1
```

Expected: an `UnauthorizedOperation` error. `AdministratorAccess` allows the action, but the boundary doesn't, so the request is denied. Depending on the service, the message may say that no permissions boundary allows the action.

5. Go back to your own credentials:

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
```

## 5. Confirm with the IAM Policy Simulator

1. Open the IAM Policy Simulator (from the IAM console's **Tools** links, or at policysim.aws.amazon.com).
2. In the left panel, set **Users, Groups, and Roles** to **Roles** and choose `scs-lab-app-role`.
3. Under **Policy Simulator**, select service **Amazon EC2**, action **DescribeInstances**. Then select service **Amazon S3**, action **ListAllMyBuckets**.
4. Choose **Run Simulation**.

Expected: `DescribeInstances` is **denied** and `ListAllMyBuckets` is **allowed**. Expand the denied row to see that the role's permissions boundary does not allow the action.

CLI fallback (with your own credentials):

```bash
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::${ACCOUNT_ID}:role/scs-lab-app-role \
  --action-names ec2:DescribeInstances s3:ListAllMyBuckets \
  --query 'EvaluationResults[].[EvalActionName,EvalDecision]' --output table
```

Expected: `implicitDeny` for `ec2:DescribeInstances` and `allowed` for `s3:ListAllMyBuckets`.

## Check your work

- Creating `scs-lab-app-role` without the boundary was denied, and creating it with the boundary worked.
- With `AdministratorAccess` attached, the bounded role could list buckets but could not describe EC2 instances.
- The Policy Simulator agreed: EC2 denied, S3 allowed.

## Clean up

Run these with your own admin credentials (make sure the `AWS_` variables are unset first):

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AK SK ST
aws iam detach-role-policy --role-name scs-lab-app-role \
  --policy-arn arn:aws:iam::aws:policy/AdministratorAccess
aws iam delete-role --role-name scs-lab-app-role
aws iam delete-role-policy --role-name scs-lab-delegated-admin --policy-name scs-lab-delegate
aws iam delete-role --role-name scs-lab-delegated-admin
aws iam delete-policy --policy-arn arn:aws:iam::${ACCOUNT_ID}:policy/scs-lab-boundary
rm -f trust.json
```

Each command prints nothing when it succeeds. In the IAM console, check that neither role appears under **Roles** and that `scs-lab-boundary` is gone from **Policies**. The next lab doesn't need anything from this one.
