# Lab: Cap a role with a permissions boundary and test policies with the IAM policy simulator

**Goal:** give a role broad managed policies, cap what it can really do with a **permissions boundary**, predict the result with the **IAM policy simulator** before anyone uses the role, confirm the prediction with real calls, and test a **condition key** (`aws:RequestedRegion`) without leaving us-east-1.

**Where and cost:** your own AWS account, in AWS CloudShell and the IAM console, Region us-east-1. About 25 minutes. IAM, STS and the policy simulator are free; one small S3 bucket with one tiny object costs nothing noticeable, and you delete it at the end.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell** from the top bar. Use one CloudShell tab for the whole lab.

## Part 1: A bucket, a boundary and a role

1. Create the lab bucket and one object:

   ```bash
   ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
   BUCKET=saa-lab-boundary-$ACCOUNT_ID
   aws s3 mb s3://$BUCKET
   echo "inside the boundary" > note.txt
   aws s3 cp note.txt s3://$BUCKET/note.txt
   ```

2. Create the **boundary**: a managed policy that allows reading and writing objects in this one bucket, and nothing else:

   ```bash
   cat > boundary.json <<EOF
   {"Version": "2012-10-17", "Statement": [
     {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"], "Resource": "arn:aws:s3:::$BUCKET/*"},
     {"Effect": "Allow", "Action": "s3:ListBucket", "Resource": "arn:aws:s3:::$BUCKET"}
   ]}
   EOF
   BOUNDARY_ARN=$(aws iam create-policy --policy-name saa-lab-boundary --policy-document file://boundary.json \
     --query Policy.Arn --output text)
   ```

3. Create a role that your account can assume, with the boundary, then give it two **broad** managed policies:

   ```bash
   cat > trust.json <<EOF
   {"Version": "2012-10-17", "Statement": [{"Effect": "Allow",
     "Principal": {"AWS": "arn:aws:iam::$ACCOUNT_ID:root"}, "Action": "sts:AssumeRole"}]}
   EOF
   aws iam create-role --role-name saa-lab-capped --assume-role-policy-document file://trust.json \
     --permissions-boundary $BOUNDARY_ARN --query Role.Arn --output text
   aws iam attach-role-policy --role-name saa-lab-capped --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess
   aws iam attach-role-policy --role-name saa-lab-capped --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBReadOnlyAccess
   ```

   The role's **identity-based policies** allow all of S3 and reading all of DynamoDB. The **boundary** sets the maximum. An action is allowed only if **both** allow it (and nothing denies it): the effective permissions are the overlap.

## Part 2: Predict with the policy simulator

```bash
ROLE_ARN=arn:aws:iam::$ACCOUNT_ID:role/saa-lab-capped
aws iam simulate-principal-policy --policy-source-arn $ROLE_ARN \
  --action-names s3:GetObject s3:DeleteObject \
  --resource-arns "arn:aws:s3:::$BUCKET/note.txt" \
  --query 'EvaluationResults[].[EvalActionName, EvalDecision]' --output text
aws iam simulate-principal-policy --policy-source-arn $ROLE_ARN \
  --action-names s3:ListAllMyBuckets dynamodb:ListTables \
  --query 'EvaluationResults[].[EvalActionName, EvalDecision]' --output text
```

Output:

```
s3:GetObject       allowed
s3:DeleteObject    implicitDeny
s3:ListAllMyBuckets    implicitDeny
dynamodb:ListTables    implicitDeny
```

`s3:DeleteObject` is allowed by `AmazonS3FullAccess` but not by the boundary, so it's denied. The same goes for listing all buckets and for DynamoDB. `implicitDeny` means nothing allowed it; `explicitDeny` would mean a `Deny` statement matched.

Ask the simulator **why** one action is denied:

```bash
aws iam simulate-principal-policy --policy-source-arn $ROLE_ARN --action-names dynamodb:ListTables \
  --query 'EvaluationResults[0].[EvalDecision, PermissionsBoundaryDecisionDetail.AllowedByPermissionsBoundary]' --output text
```

Output: `implicitDeny  False`. The DynamoDB managed policy allows the action, but the boundary doesn't, so the boundary decides.

## Part 3: Confirm with real calls

```bash
CREDS=$(aws sts assume-role --role-arn $ROLE_ARN --role-session-name boundary-test \
  --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken]' --output text)
export AWS_ACCESS_KEY_ID=$(echo $CREDS | cut -d' ' -f1)
export AWS_SECRET_ACCESS_KEY=$(echo $CREDS | cut -d' ' -f2)
export AWS_SESSION_TOKEN=$(echo $CREDS | cut -d' ' -f3)
aws sts get-caller-identity --query Arn --output text
aws s3 cp s3://$BUCKET/note.txt -
aws s3 rm s3://$BUCKET/note.txt
aws dynamodb list-tables
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
aws sts get-caller-identity --query Arn --output text
```

You see the assumed-role ARN, then `inside the boundary`. Then `rm` and `list-tables` both fail with an access denied error (`AccessDenied` from S3, `AccessDeniedException` from DynamoDB). The message says the action isn't allowed **because no permissions boundary allows** it. After `unset`, you're back to your admin identity. The simulator was right.

Where boundaries are used: an administrator lets developers create their own roles, but only if every role they create carries a boundary (an IAM condition on `iam:PermissionsBoundary`). The developers can then never create a role more powerful than the boundary. A service control policy in AWS Organizations caps a whole account in the same way.

## Part 4: Test a condition key without changing Region

This policy allows EC2 describe calls only in us-east-1:

```bash
cat > region-only.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": "ec2:Describe*", "Resource": "*",
  "Condition": {"StringEquals": {"aws:RequestedRegion": "us-east-1"}}}]}
EOF
for r in us-east-1 eu-west-1; do
  echo "$r: $(aws iam simulate-custom-policy --policy-input-list file://region-only.json \
    --action-names ec2:DescribeInstances \
    --context-entries ContextKeyName=aws:RequestedRegion,ContextKeyValues=$r,ContextKeyType=string \
    --query 'EvaluationResults[0].EvalDecision' --output text)"
done
```

Output: `us-east-1: allowed`, `eu-west-1: implicitDeny`. `simulate-custom-policy` tests a policy you haven't attached to anything, and `--context-entries` supplies the request details a condition checks. Use it to test a policy before you roll it out.

In the console you can do the same: open **IAM**, then **Policy simulator** (from the IAM dashboard's **Tools** section). Choose **Roles**, `saa-lab-capped`, select **Amazon S3** and the action `DeleteObject`, and choose **Run simulation**. The result shows **denied**; expand the result to see that the permissions boundary doesn't allow it.

## Check your work

- The simulator predicted `allowed` for `s3:GetObject` and `implicitDeny` for `s3:DeleteObject`, `s3:ListAllMyBuckets` and `dynamodb:ListTables`.
- With the role, reading `note.txt` worked and deleting it and listing tables failed.
- The Region condition was `allowed` for us-east-1 and `implicitDeny` for eu-west-1.

## Clean up

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
aws iam detach-role-policy --role-name saa-lab-capped --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess
aws iam detach-role-policy --role-name saa-lab-capped --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBReadOnlyAccess
aws iam delete-role-permissions-boundary --role-name saa-lab-capped
aws iam delete-role --role-name saa-lab-capped
aws iam delete-policy --policy-arn arn:aws:iam::$ACCOUNT_ID:policy/saa-lab-boundary
aws s3 rb s3://$BUCKET --force
rm -f note.txt boundary.json trust.json region-only.json
```

## Troubleshooting

- **`AccessDenied` on the clean-up commands**: the role's credentials are still exported; run the `unset` line first and check `get-caller-identity` shows your admin identity.
- **`assume-role` fails with `AccessDenied`**: the role is a few seconds old; wait 10 seconds and try again.
- **The simulator says `allowed` for `s3:DeleteObject`**: the boundary isn't set; check with `aws iam get-role --role-name saa-lab-capped --query Role.PermissionsBoundary`.
- **`DeleteConflict` on `delete-policy`**: the boundary is still set on the role; run `delete-role-permissions-boundary` first.
