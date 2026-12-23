# Lab: Offer an approved S3 bucket through AWS Service Catalog with a launch constraint

**Goal:** Publish an approved S3 bucket template as an AWS Service Catalog product. A developer role that cannot create buckets will still launch it, because a launch constraint makes Service Catalog use a separate launch role. Then check templates with CloudFormation Guard.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 30 minutes. Free: Service Catalog has no charge for this lab and the bucket stays empty.

## Before you start

- Sign in as an IAM user or an IAM Identity Center user with administrator rights, not the root user (the root user cannot switch roles). Select **US East (N. Virginia)**.
- Pick a suffix such as `ab-4821`.

## Step 1: Write the template

In **CloudShell**:

```bash
cat > bucket.yaml <<'YML'
AWSTemplateFormatVersion: "2010-09-09"
Description: Approved S3 bucket
Parameters:
  BucketSuffix:
    Type: String
    AllowedPattern: "[a-z0-9-]+"
Resources:
  Bucket:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: !Sub "dop-approved-${BucketSuffix}"
      VersioningConfiguration:
        Status: Enabled
      BucketEncryption:
        ServerSideEncryptionConfiguration:
          - ServerSideEncryptionByDefault:
              SSEAlgorithm: AES256
      PublicAccessBlockConfiguration:
        BlockPublicAcls: true
        BlockPublicPolicy: true
        IgnorePublicAcls: true
        RestrictPublicBuckets: true
Outputs:
  BucketName:
    Value: !Ref Bucket
YML
```

Download it with **Actions > Download file**, path `bucket.yaml`.

## Step 2: Create the portfolio and product

1. Open **Service Catalog > Administration > Portfolios > Create portfolio**. Name `dop-portfolio`, Owner `Platform team`. **Create**.
2. Open **Product list > Create product**. Product type **CloudFormation**, Product name `approved-bucket`, Owner `Platform team`.
3. Version source **Use a template file**, upload `bucket.yaml`, Version name `v1`. **Create product**.
4. Select `approved-bucket`, choose **Actions > Add product to portfolio**, pick `dop-portfolio`.

## Step 3: Create the launch role and the constraint

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws iam create-role --role-name dop-sc-launch --assume-role-policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"servicecatalog.amazonaws.com"},"Action":"sts:AssumeRole"}]}'
cat > launch-policy.json <<'JSON'
{
  "Version": "2012-10-17",
  "Statement": [
    { "Effect": "Allow",
      "Action": ["cloudformation:CreateStack", "cloudformation:DeleteStack", "cloudformation:DescribeStackEvents",
                 "cloudformation:DescribeStacks", "cloudformation:GetTemplateSummary", "cloudformation:SetStackPolicy",
                 "cloudformation:ValidateTemplate", "cloudformation:UpdateStack"],
      "Resource": "*" },
    { "Effect": "Allow", "Action": "s3:GetObject", "Resource": "*",
      "Condition": { "StringEquals": { "s3:ExistingObjectTag/servicecatalog:provisioning": "true" } } },
    { "Effect": "Allow", "Action": "s3:*", "Resource": ["arn:aws:s3:::dop-approved-*", "arn:aws:s3:::dop-approved-*/*"] }
  ]
}
JSON
aws iam put-role-policy --role-name dop-sc-launch --policy-name dop-sc-launch --policy-document file://launch-policy.json
```

The `s3:GetObject` statement lets CloudFormation read the template that Service Catalog stored. The last statement limits bucket work to `dop-approved-*` names.

In the console: **dop-portfolio > Constraints > Create constraint**. Product `approved-bucket`, Constraint type **Launch**, Method **Enter role name**, `dop-sc-launch`. **Create**.

## Step 4: Create the developer role and grant access

```bash
aws iam create-role --role-name dop-developer --assume-role-policy-document "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"AWS\":\"arn:aws:iam::$ACCOUNT:root\"},\"Action\":\"sts:AssumeRole\"}]}"
aws iam attach-role-policy --role-name dop-developer --policy-arn arn:aws:iam::aws:policy/AWSServiceCatalogEndUserFullAccess
echo "https://signin.aws.amazon.com/switchrole?roleName=dop-developer&account=$ACCOUNT"
```

`AWSServiceCatalogEndUserFullAccess` lets the role browse and launch products, but grants no S3 permissions.

In **dop-portfolio > Access > Grant access**, choose **Roles**, select `dop-developer`, **Grant access**.

Open the printed link (or choose your name at the top right, then **Switch role**) and switch to `dop-developer`.

## Step 5: Launch the product as the developer

1. Open **Service Catalog > Products**, select `approved-bucket`, choose **Launch product**.
2. Name `dop-bucket-1`, version `v1`, BucketSuffix your suffix. **Launch product**.
3. After a minute or two the provisioned product shows **Available**, with output `BucketName`.
4. Now open **S3 > Create bucket** and try to create any bucket. You get an access denied error: the developer cannot create buckets directly, only the approved one through the launch role.

Switch back to your own identity from the account menu.

## Step 6: Check templates with CloudFormation Guard

The install script downloads the release binary for your platform into `~/.guard/bin`:

```bash
curl --proto '=https' --tlsv1.2 -sSf https://raw.githubusercontent.com/aws-cloudformation/cloudformation-guard/main/install-guard.sh | sh
export PATH=~/.guard/bin:$PATH
cat > versioning.guard <<'GUARD'
let buckets = Resources.*[ Type == 'AWS::S3::Bucket' ]
rule bucket_versioning_enabled when %buckets !empty {
  %buckets.Properties.VersioningConfiguration.Status == 'Enabled'
}
GUARD
sed '/VersioningConfiguration:/,+1d' bucket.yaml > broken.yaml
cfn-guard validate --data bucket.yaml --rules versioning.guard --show-summary all; echo "exit $?"
cfn-guard validate --data broken.yaml --rules versioning.guard --show-summary all; echo "exit $?"
```

The first run reports `bucket_versioning_enabled` as PASS with exit 0. The second reports FAIL with a non-zero exit code, which is what makes a pipeline step stop.

## Check your work

- `dop-bucket-1` is **Available** and the `dop-approved-<suffix>` bucket exists, created while you were `dop-developer`.
- The direct bucket creation as `dop-developer` was denied.
- Guard passed `bucket.yaml` and failed `broken.yaml`.

## Clean up

1. As your admin identity, open **Service Catalog > Provisioned products**, select `dop-bucket-1` (choose the **Account** access filter if it is hidden), **Actions > Terminate**. This deletes the bucket.
2. In `dop-portfolio`: remove the constraint, remove `dop-developer` on **Access**, remove the product, then delete the portfolio.
3. Delete the product in **Product list**.
4. Delete the roles:

```bash
aws iam delete-role-policy --role-name dop-sc-launch --policy-name dop-sc-launch
aws iam delete-role --role-name dop-sc-launch
aws iam detach-role-policy --role-name dop-developer --policy-arn arn:aws:iam::aws:policy/AWSServiceCatalogEndUserFullAccess
aws iam delete-role --role-name dop-developer
```

5. If the console created a bucket to store your uploaded template (its name starts with `cf-templates-`), empty and delete it.
