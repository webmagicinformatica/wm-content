# Lab: Delegate role creation safely with a permissions boundary

**Goal:** Let a team administrator create IAM roles for their applications without being able to escalate privileges. Every role they create must carry a permissions boundary, so even AdministratorAccess on such a role is capped at what the boundary allows.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1` (IAM itself is global). About 30 minutes. Free: IAM, the policy simulator and IAM Access Analyzer policy checks have no charge.

## Before you start

- Sign in as an IAM user or IAM Identity Center user with administrator rights, not the root user (the root user cannot assume roles).
- Open **CloudShell** and run `ACCOUNT=$(aws sts get-caller-identity --query Account --output text)`.

## Step 1: Create the boundary policy

```bash
cat > boundary.json <<'JSON'
{
  "Version": "2012-10-17",
  "Statement": [
    { "Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject", "logs:*"], "Resource": "*" }
  ]
}
JSON
aws iam create-policy --policy-name dop-boundary --policy-document file://boundary.json
```

A permissions boundary is a managed policy that sets the maximum permissions of a user or role. It grants nothing itself: effective permissions are the overlap of the identity policies and the boundary.

## Step 2: Create the team admin role

```bash
cat > team-admin.json <<JSON
{
  "Version": "2012-10-17",
  "Statement": [
    { "Sid": "ManageRolesOnlyWithBoundary", "Effect": "Allow",
      "Action": ["iam:CreateRole", "iam:AttachRolePolicy", "iam:DetachRolePolicy",
                 "iam:PutRolePolicy", "iam:DeleteRolePolicy", "iam:PutRolePermissionsBoundary"],
      "Resource": "arn:aws:iam::$ACCOUNT:role/dop-app-*",
      "Condition": { "StringEquals": { "iam:PermissionsBoundary": "arn:aws:iam::$ACCOUNT:policy/dop-boundary" } } },
    { "Sid": "DeleteOwnRoles", "Effect": "Allow", "Action": "iam:DeleteRole",
      "Resource": "arn:aws:iam::$ACCOUNT:role/dop-app-*" },
    { "Sid": "ReadIam", "Effect": "Allow", "Action": ["iam:Get*", "iam:List*"], "Resource": "*" },
    { "Sid": "ProtectBoundaryPolicy", "Effect": "Deny",
      "Action": ["iam:CreatePolicyVersion", "iam:DeletePolicy", "iam:DeletePolicyVersion", "iam:SetDefaultPolicyVersion"],
      "Resource": "arn:aws:iam::$ACCOUNT:policy/dop-boundary" },
    { "Sid": "NoBoundaryRemoval", "Effect": "Deny", "Action": "iam:DeleteRolePermissionsBoundary", "Resource": "*" }
  ]
}
JSON
aws iam create-role --role-name dop-team-admin \
  --assume-role-policy-document "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"AWS\":\"arn:aws:iam::$ACCOUNT:root\"},\"Action\":\"sts:AssumeRole\"}]}"
aws iam put-role-policy --role-name dop-team-admin --policy-name delegated-role-admin --policy-document file://team-admin.json
```

What each part does:

- `iam:PermissionsBoundary` is the ARN of the boundary on the role being created or changed. The allow applies only when it equals `dop-boundary`, so roles without it, or with another boundary, are refused.
- The `dop-app-*` resource limits the admin to its own naming space.
- The two deny statements stop the admin from rewriting the boundary or removing it from a role.

## Step 3: Act as the team admin

A new role can take a few seconds to become usable. If `assume-role` returns AccessDenied straight after Step 2, wait about 10 seconds and run it again.

```bash
CREDS=$(aws sts assume-role --role-arn arn:aws:iam::$ACCOUNT:role/dop-team-admin --role-session-name team-admin --query Credentials --output json)
export AWS_ACCESS_KEY_ID=$(echo "$CREDS" | jq -r .AccessKeyId)
export AWS_SECRET_ACCESS_KEY=$(echo "$CREDS" | jq -r .SecretAccessKey)
export AWS_SESSION_TOKEN=$(echo "$CREDS" | jq -r .SessionToken)
aws sts get-caller-identity --query Arn --output text
```

The ARN ends in `assumed-role/dop-team-admin/team-admin`. The keys live only in this shell session's variables. Now create an application role:

```bash
TRUST='{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}'
aws iam create-role --role-name dop-app-role --assume-role-policy-document "$TRUST" \
  --permissions-boundary arn:aws:iam::$ACCOUNT:policy/dop-boundary
aws iam attach-role-policy --role-name dop-app-role --policy-arn arn:aws:iam::aws:policy/AdministratorAccess
```

Both commands succeed.

## Step 4: Try to escape the boundary

```bash
aws iam create-role --role-name dop-app-unbounded --assume-role-policy-document "$TRUST"
aws iam delete-role-permissions-boundary --role-name dop-app-role
```

Both fail with `AccessDenied`. The first has no boundary, so the condition does not match. The second hits the explicit deny. Return to your own identity:

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
```

## Step 5: Simulate the application role

```bash
aws iam simulate-principal-policy --policy-source-arn arn:aws:iam::$ACCOUNT:role/dop-app-role \
  --action-names s3:PutObject ec2:RunInstances --query 'EvaluationResults[].[EvalActionName,EvalDecision]' --output table
```

`s3:PutObject` is `allowed`; `ec2:RunInstances` is `implicitDeny`, even though AdministratorAccess allows everything, because the boundary does not include it. In the console the same check is the IAM policy simulator (choose **Policy simulator** on the IAM dashboard, then **Roles > dop-app-role**).

## Step 6: Check the boundary with IAM Access Analyzer

```bash
aws accessanalyzer validate-policy --policy-type IDENTITY_POLICY --policy-document file://boundary.json
```

The result lists findings of type ERROR, SECURITY_WARNING, WARNING or SUGGESTION. Read any that appear, for example about the broad `logs:*` action with `"Resource": "*"`, and consider narrowing them. In the console, the policy editor runs the same checks as you type. For a role with real activity, **IAM > Roles > role > Generate policy** creates a least-privilege policy from its CloudTrail history; this needs an existing trail and takes several minutes.

## Check your work

- As `dop-team-admin`, you could create `dop-app-role` with the boundary, but not a role without it, and not remove the boundary.
- The simulator showed AdministratorAccess capped by the boundary: S3 allowed, EC2 denied.

## Clean up

```bash
aws iam detach-role-policy --role-name dop-app-role --policy-arn arn:aws:iam::aws:policy/AdministratorAccess
aws iam delete-role-permissions-boundary --role-name dop-app-role
aws iam delete-role --role-name dop-app-role
aws iam delete-role-policy --role-name dop-team-admin --policy-name delegated-role-admin
aws iam delete-role --role-name dop-team-admin
aws iam delete-policy --policy-arn arn:aws:iam::$ACCOUNT:policy/dop-boundary
```

Run these as your own administrator identity, after the `unset` in Step 4.
