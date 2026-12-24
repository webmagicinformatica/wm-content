# Lab: Effective permissions: an identity policy, a permissions boundary and a session policy

## Goal

See how AWS combines the policies on one request. A role has a broad identity policy, a permissions boundary cuts it down, and a session policy passed at `AssumeRole` cuts it down again. Only actions allowed by all three succeed.

## Where and cost

- Your own AWS account: AWS CloudShell in us-east-1.
- About 25 minutes.
- Cost: nothing. IAM and STS have no charge, and the two tiny S3 objects cost a fraction of a cent.

## Before you start

- Watch the lesson "How AWS evaluates a request: explicit deny, SCPs, RCPs, permissions boundaries and session policies".
- Sign in as your admin identity (lab 01-1), choose **us-east-1** and open CloudShell.

## Step 1: Create two buckets with one object each

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
for B in reports archive; do
  aws s3 mb s3://sap-eval-$B-$ACCOUNT
  echo "hello from $B" > $B.txt
  aws s3 cp $B.txt s3://sap-eval-$B-$ACCOUNT/$B.txt
done
```

Each `mb` prints `make_bucket: ...` and each `cp` prints `upload: ...`.

## Step 2: Create a role with a broad policy and a narrow boundary

The trust policy lets identities in your own account assume the role (your admin identity still needs `sts:AssumeRole`, which `AdministratorAccess` has).

```bash
cat > trust.json <<JSON
{"Version":"2012-10-17","Statement":[{"Effect":"Allow",
 "Principal":{"AWS":"arn:aws:iam::$ACCOUNT:root"},"Action":"sts:AssumeRole"}]}
JSON
cat > boundary.json <<JSON
{"Version":"2012-10-17","Statement":[
 {"Effect":"Allow","Action":["s3:ListBucket","s3:GetObject","s3:PutObject"],
  "Resource":["arn:aws:s3:::sap-eval-reports-$ACCOUNT","arn:aws:s3:::sap-eval-reports-$ACCOUNT/*"]}]}
JSON
BOUNDARY=$(aws iam create-policy --policy-name sap-eval-boundary \
  --policy-document file://boundary.json --query Policy.Arn --output text)
aws iam create-role --role-name sap-eval-role --assume-role-policy-document file://trust.json \
  --permissions-boundary $BOUNDARY --query Role.Arn --output text
aws iam attach-role-policy --role-name sap-eval-role \
  --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess
```

The role ARN prints. The identity policy (`AmazonS3FullAccess`) allows every S3 action on every bucket, but the boundary allows only three actions on the `reports` bucket. A boundary never grants anything on its own: it sets the maximum.

## Step 3: Assume the role without a session policy

```bash
CREDS=$(aws sts assume-role --role-arn arn:aws:iam::$ACCOUNT:role/sap-eval-role \
  --role-session-name full --query Credentials --output json)
export AWS_ACCESS_KEY_ID=$(echo $CREDS | jq -r .AccessKeyId)
export AWS_SECRET_ACCESS_KEY=$(echo $CREDS | jq -r .SecretAccessKey)
export AWS_SESSION_TOKEN=$(echo $CREDS | jq -r .SessionToken)
aws sts get-caller-identity --query Arn --output text
aws s3 cp s3://sap-eval-reports-$ACCOUNT/reports.txt -
aws s3 cp s3://sap-eval-archive-$ACCOUNT/archive.txt -
aws s3 ls
```

If `assume-role` says the role cannot be assumed, wait 10 seconds (IAM changes take a moment to spread) and run it again.

- `get-caller-identity` shows `assumed-role/sap-eval-role/full`.
- The `reports` object prints `hello from reports`: allowed by the identity policy **and** the boundary.
- The `archive` object fails with `AccessDenied`: the identity policy allows it, the boundary does not.
- `aws s3 ls` fails with `AccessDenied`: `s3:ListAllMyBuckets` is outside the boundary.

## Step 4: Assume the role again with a session policy

Clear the role credentials, then pass a session policy that allows only reading.

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
cat > session.json <<JSON
{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"s3:GetObject","Resource":"*"}]}
JSON
CREDS=$(aws sts assume-role --role-arn arn:aws:iam::$ACCOUNT:role/sap-eval-role \
  --role-session-name readonly --policy file://session.json --query Credentials --output json)
export AWS_ACCESS_KEY_ID=$(echo $CREDS | jq -r .AccessKeyId)
export AWS_SECRET_ACCESS_KEY=$(echo $CREDS | jq -r .SecretAccessKey)
export AWS_SESSION_TOKEN=$(echo $CREDS | jq -r .SessionToken)
aws s3 cp s3://sap-eval-reports-$ACCOUNT/reports.txt -
echo new > new.txt; aws s3 cp new.txt s3://sap-eval-reports-$ACCOUNT/new.txt
aws s3 cp s3://sap-eval-archive-$ACCOUNT/archive.txt -
```

- Reading `reports.txt` works: identity policy, boundary and session policy all allow `s3:GetObject` there.
- Uploading `new.txt` fails with `AccessDenied`: identity policy and boundary allow `PutObject`, the session policy does not.
- Reading `archive.txt` still fails, even though the session policy says `"Resource":"*"`. A session policy can only narrow a session, never widen it.

## Step 5: Add an explicit deny and see it win

Go back to your admin identity and add an inline deny to the role:

```bash
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
aws iam put-role-policy --role-name sap-eval-role --policy-name deny-reports-read --policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Deny\",\"Action\":\"s3:GetObject\",\"Resource\":\"arn:aws:s3:::sap-eval-reports-$ACCOUNT/*\"}]}"
```

Repeat the first block of Step 3 (assume the role with no session policy), wait 10 seconds if needed, and read `reports.txt` again. It now fails with `AccessDenied`: an explicit deny in any policy beats every allow. Then run `unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN` again.

## Check your work

- Without a session policy, the role could read the `reports` bucket only.
- With the session policy, it could read but not write.
- After the explicit deny, it could not read `reports` at all.
- You can say in one sentence why each request was allowed or denied.

In an organization, SCPs (on the account) and RCPs (on the resource) join this evaluation too: the request needs an allow in each layer that applies and no deny anywhere.

## Clean up

Make sure you are your admin identity again (`aws sts get-caller-identity` must not show `sap-eval-role`), then:

```bash
aws iam delete-role-policy --role-name sap-eval-role --policy-name deny-reports-read
aws iam detach-role-policy --role-name sap-eval-role --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess
aws iam delete-role --role-name sap-eval-role
aws iam delete-policy --policy-arn arn:aws:iam::$ACCOUNT:policy/sap-eval-boundary
for B in reports archive; do aws s3 rb s3://sap-eval-$B-$ACCOUNT --force; done
```

## Troubleshooting

- **`AccessDenied` on `assume-role`:** you are still using the role's credentials. Run the `unset` line and try again.
- **`jq: command not found`:** CloudShell includes `jq`; on another machine install it, or copy the three values by hand.
- **A command that should fail succeeds:** check that you exported all three variables and that `get-caller-identity` shows the role session.
- **`DeleteConflict` when deleting the role:** a policy is still attached. Run `aws iam list-attached-role-policies --role-name sap-eval-role` and `aws iam list-role-policies --role-name sap-eval-role`.
