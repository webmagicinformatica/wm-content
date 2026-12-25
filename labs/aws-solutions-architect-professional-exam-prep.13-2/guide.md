# Lab: Policy as code twice: CloudFormation Guard in the pipeline and a Guard Hook in the account

## Goal

Write one CloudFormation Guard rule and use it in two places: in CloudShell, the way a pipeline checks a template before deploying (shift left), and as a **Guard Hook** in your account, which blocks any non-compliant S3 bucket that CloudFormation tries to create, whoever runs the deployment.

## Where and cost

- Your own AWS account: AWS CloudShell and the CloudFormation console in us-east-1.
- About 35 minutes.
- Cost: under US$0.01. A few Hook invocations, two short-lived S3 buckets and a small rules bucket. CloudFormation itself has no charge for AWS resource types.

## Before you start

- Watch the lessons "Governed, reusable infrastructure: AWS Service Catalog, CloudFormation Guard and AWS CDK Aspects" and "Extending CloudFormation: custom resources, macros, modules, nested stacks and Hooks".
- Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: Install Guard and write the rule

```bash
curl --proto '=https' --tlsv1.2 -sSf https://raw.githubusercontent.com/aws-cloudformation/cloudformation-guard/main/install-guard.sh | sh
export PATH=$HOME/.guard/bin:$PATH
cfn-guard --version
mkdir -p guard && cd guard
cat > s3.guard <<'GUARD'
let buckets = Resources.*[ Type == 'AWS::S3::Bucket' ]

rule S3_VERSIONING_ENABLED when %buckets !empty {
  %buckets.Properties.VersioningConfiguration.Status == 'Enabled'
  <<
    Violation: S3 buckets must have versioning enabled.
    Fix: Set VersioningConfiguration.Status to Enabled.
  >>
}
GUARD
```

`cfn-guard --version` prints a version number. If the install script address has changed, use the install command in the current CloudFormation Guard documentation.

## Step 2: Check two templates locally

```bash
cat > bad.yaml <<'YAML'
Resources:
  Data:
    Type: AWS::S3::Bucket
YAML
cat > good.yaml <<'YAML'
Resources:
  Data:
    Type: AWS::S3::Bucket
    Properties:
      VersioningConfiguration:
        Status: Enabled
YAML
cfn-guard validate --data bad.yaml --rules s3.guard
cfn-guard validate --data good.yaml --rules s3.guard --show-summary pass
```

The first run reports `FAIL` for `S3_VERSIONING_ENABLED` with the violation text and exits with a non-zero code, which is what stops a pipeline stage. The second reports `PASS`. A pipeline check is cheap and gives fast feedback, but only covers deployments that go through that pipeline.

## Step 3: Store the rule in S3

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
RB=sap-guard-rules-$ACCOUNT
aws s3 mb s3://$RB
aws s3api put-bucket-versioning --bucket $RB --versioning-configuration Status=Enabled
aws s3 cp s3.guard s3://$RB/rules/s3.guard
```

The Hook downloads its rules from S3 on every invocation. Versioning the rules bucket lets you pin a rule version and see every change.

## Step 4: Create the Guard Hook

1. Open **CloudFormation > Hooks** and choose **Create a Hook > With Guard**.
2. **Guard Hook source**: S3 URI `s3://sap-guard-rules-<account>/rules/s3.guard` (or **Browse S3**). Skip the output report bucket and input parameters. Choose **Next**.
3. **Hook name**: `SapS3Versioning` (it becomes `Private::Guard::SapS3Versioning`).
4. **Hook targets**: **Resources**. **Actions**: **Create** and **Update**.
5. **Hook mode**: **Fail**.
6. **Execution role**: let CloudFormation create a new execution role. Choose **Next**.
7. **Hook filters**: Resource filter `AWS::S3::Bucket`. Stack names **Include**: `sap-guard-good`, `sap-guard-bad`. The filter keeps the Hook from affecting any other stacks in your account. Choose **Next**, then **Activate Hook**.

The Hook now runs before CloudFormation creates or updates a matching bucket, in any stack you named, from the console, the CLI, a pipeline or a StackSet. Console labels change from time to time; if yours differ, follow **Activate a Guard Hook** in the CloudFormation Hooks User Guide.

## Step 5: Deploy both templates

```bash
aws cloudformation create-stack --stack-name sap-guard-bad --template-body file://bad.yaml
aws cloudformation create-stack --stack-name sap-guard-good --template-body file://good.yaml
aws cloudformation wait stack-create-complete --stack-name sap-guard-good && echo good-ok
sleep 30
aws cloudformation describe-stacks --stack-name sap-guard-bad --query 'Stacks[0].StackStatus' --output text
aws cloudformation describe-stack-events --stack-name sap-guard-bad \
  --query "StackEvents[?contains(ResourceStatusReason||'', 'Hook')].[LogicalResourceId,ResourceStatus,ResourceStatusReason]" --output text | head -5
```

- `sap-guard-good` reaches `CREATE_COMPLETE` (`good-ok` prints).
- `sap-guard-bad` ends in `ROLLBACK_COMPLETE` (or `ROLLBACK_IN_PROGRESS` if you check early). Its events show the bucket `Data` failed because the Hook `Private::Guard::SapS3Versioning` failed. The bucket was never created.

In the console, open the `sap-guard-bad` stack's **Events** and **Hooks** tabs to read the same result. You used the same rule as in Step 2: one source of truth, enforced in the pipeline and in the account.

## Check your work

- `cfn-guard` failed `bad.yaml` and passed `good.yaml` locally.
- The Hook blocked the bucket in `sap-guard-bad` and allowed `sap-guard-good`.
- You can say why both checks are useful: the pipeline check is early and cheap, the Hook cannot be bypassed by deploying another way.

## Clean up

1. **CloudFormation > Hooks**: open `Private::Guard::SapS3Versioning` and choose **Actions > Deactivate** (or **Disable**, then deactivate).
2. In CloudShell:

```bash
aws cloudformation delete-stack --stack-name sap-guard-bad
aws cloudformation delete-stack --stack-name sap-guard-good
aws cloudformation wait stack-delete-complete --stack-name sap-guard-good
aws s3api delete-objects --bucket $RB --delete "$(aws s3api list-object-versions --bucket $RB \
  --query '{Objects: Versions[].{Key:Key,VersionId:VersionId}}' --output json)" >/dev/null
aws s3 rb s3://$RB
cd .. && rm -rf guard
```

The `good` stack's bucket is empty, so deleting the stack deletes it. The last commands delete every version of the rules file, then the rules bucket.

3. **IAM > Roles**: delete the execution role CloudFormation created for the Hook (its name contains `SapS3Versioning` or `GuardHook`).

## Troubleshooting

- **Both stacks succeed:** the Hook's stack name filter does not match, or the Hook is in another Region; check its configuration in **CloudFormation > Hooks**.
- **Both stacks fail with a Hook error:** the Hook could not read the rules; check the S3 URI and that the execution role can read the rules bucket.
- **`cfn-guard: command not found`:** run the `export PATH=...` line again in this tab.
- **`delete-objects` complains about a missing `Objects`:** the bucket is already empty; run `aws s3 rb s3://$RB`.
