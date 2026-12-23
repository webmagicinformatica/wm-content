# Lab: Attribute-based access control with session tags and IAM Access Analyzer

## Goal

Grant access by matching a tag on the session with a tag on the bucket, so one policy serves every project, then validate the policy with IAM Access Analyzer.

## Where and cost

- Your own AWS account: the AWS console and AWS CloudShell in us-east-1.
- About 25 minutes.
- Cost: a fraction of a cent for a few S3 requests and two tiny objects.

## Before you start

- Finish the lab account setup and sign in as your admin identity.
- ABAC for S3 general purpose buckets must be **turned on per bucket**; you will do that in step 1.

## Step 1: Create two tagged buckets

In CloudShell:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
for P in blue green; do
  aws s3api create-bucket --bucket sap-abac-$P-$ACCOUNT
  aws s3api put-bucket-tagging --bucket sap-abac-$P-$ACCOUNT \
    --tagging "TagSet=[{Key=project,Value=$P}]"
  aws s3api put-bucket-abac --bucket sap-abac-$P-$ACCOUNT --abac-status Status=Enabled
  echo "hello $P" > $P.txt
  aws s3 cp $P.txt s3://sap-abac-$P-$ACCOUNT/
done
```

Each `create-bucket` prints a `Location`, and each copy prints `upload:`. If your CLI doesn't know `put-bucket-abac`, use the console instead: open each bucket > **Properties** > **Bucket ABAC** > **Edit**, turn on **Enable**, and **Save changes**. Tag the bucket before turning ABAC on, because afterwards tags are changed with `TagResource`, not `put-bucket-tagging`.

## Step 2: Create the role

1. Write the trust policy. It lets your own account assume the role and pass session tags:

```bash
cat > trust.json <<EOF
{"Version":"2012-10-17","Statement":[{"Effect":"Allow",
 "Principal":{"AWS":"arn:aws:iam::$ACCOUNT:root"},
 "Action":["sts:AssumeRole","sts:TagSession"]}]}
EOF
aws iam create-role --role-name sap-abac-role --assume-role-policy-document file://trust.json
```

2. Write the permissions policy. It allows listing and reading only where the bucket's `project` tag equals the session's `project` tag:

```bash
cat > abac.json <<'EOF'
{"Version":"2012-10-17","Statement":[{"Effect":"Allow",
 "Action":["s3:ListBucket","s3:GetObject"],
 "Resource":["arn:aws:s3:::sap-abac-*","arn:aws:s3:::sap-abac-*/*"],
 "Condition":{"StringEquals":{"aws:ResourceTag/project":"${aws:PrincipalTag/project}"}}}]}
EOF
aws iam put-role-policy --role-name sap-abac-role --policy-name abac --policy-document file://abac.json
```

Both commands print nothing (or the role JSON) when they succeed. Wait about ten seconds for IAM to update.

## Step 3: Assume the role as project blue

```bash
CREDS=$(aws sts assume-role --role-arn arn:aws:iam::$ACCOUNT:role/sap-abac-role \
  --role-session-name blue --tags Key=project,Value=blue \
  --query Credentials --output json)
export AWS_ACCESS_KEY_ID=$(echo $CREDS | jq -r .AccessKeyId)
export AWS_SECRET_ACCESS_KEY=$(echo $CREDS | jq -r .SecretAccessKey)
export AWS_SESSION_TOKEN=$(echo $CREDS | jq -r .SessionToken)
aws sts get-caller-identity
```

The `Arn` now ends in `assumed-role/sap-abac-role/blue`.

## Step 4: Test access

```bash
aws s3 ls s3://sap-abac-blue-$ACCOUNT/
aws s3 ls s3://sap-abac-green-$ACCOUNT/
```

The blue bucket lists `blue.txt`. The green bucket fails with `AccessDenied`, because its tag is `green` and your session's is `blue`. No policy names either bucket: the tags decide.

Return to your admin identity:

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
```

## Step 5: Validate the policy

```bash
aws accessanalyzer validate-policy --policy-type IDENTITY_POLICY \
  --policy-document file://abac.json --query findings
```

An empty list `[]` means no errors or warnings. If you see suggestions, read each `findingDetails`.

## Check your work

- The session tagged `project=blue` lists the blue bucket, and the green bucket returns `AccessDenied`.
- `validate-policy` returns no errors.

## Clean up

```bash
for P in blue green; do aws s3 rb s3://sap-abac-$P-$ACCOUNT --force; done
aws iam delete-role-policy --role-name sap-abac-role --policy-name abac
aws iam delete-role --role-name sap-abac-role
```

The first command empties and deletes both buckets; the last two remove the role and its inline policy.
