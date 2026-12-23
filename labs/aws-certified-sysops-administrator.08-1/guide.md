# Lab: Troubleshoot access with the IAM policy simulator and CloudTrail

## Goal

Create a test user with a policy that uses conditions, prove with the IAM policy simulator exactly what it allows and why, add an MFA condition and see the result change, then find your own change in CloudTrail and review IAM Access Analyzer findings.

## Where and cost

- Your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**.
- About 20 minutes.
- Cost: nothing. IAM users and policies, the policy simulator, CloudTrail Event history and an external access analyzer are free.

## Before you start

- Sign in as your admin user (not the root user).
- Check the Region picker shows **US East (N. Virginia)**. IAM is global, but CloudTrail records IAM events in us-east-1.

## Step 1: Create the user and a policy with a Region condition

1. Open the **IAM** console and choose **Policies > Create policy**.
2. Choose the **JSON** tab, replace the contents with the policy below, and choose **Next**.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadOnlyInUsEast1",
      "Effect": "Allow",
      "Action": ["s3:ListAllMyBuckets", "s3:GetObject"],
      "Resource": "*",
      "Condition": {"StringEquals": {"aws:RequestedRegion": "us-east-1"}}
    }
  ]
}
```

3. **Policy name**: `lab-s3-read-us-east-1`. Choose **Create policy**.
4. Choose **Users > Create user**. **User name**: `lab-sim-user`. Leave **Provide user access to the AWS Management Console** unchecked. Choose **Next**.
5. Choose **Attach policies directly**, search for `lab-s3-read-us-east-1`, tick it, choose **Next**, then **Create user**.

CLI fallback (CloudShell, with the JSON above saved as `policy.json`):

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws iam create-user --user-name lab-sim-user
aws iam create-policy --policy-name lab-s3-read-us-east-1 --policy-document file://policy.json
aws iam attach-user-policy --user-name lab-sim-user \
  --policy-arn arn:aws:iam::$ACCOUNT:policy/lab-s3-read-us-east-1
```

## Step 2: Test GetObject and PutObject in the policy simulator

1. In the IAM console, choose **Policy simulator** in the right-hand **Tools** panel of the dashboard (it opens in a new tab). If you cannot find it, open `https://policysim.aws.amazon.com`.
2. On the left, under **Users, Groups, and Roles**, choose **Users** and select `lab-sim-user`. Its attached policy appears in the policy list.
3. Under **Policy Simulator**, set **Select service** to **Amazon S3**, and in **Select actions** tick **GetObject** and **PutObject**.
4. Expand **Simulation Settings** (global settings). Because the policy uses `aws:RequestedRegion`, a field for it appears. Enter `us-east-1`.
5. Choose **Run Simulation**.

You should see **GetObject: allowed** and **PutObject: denied**. Expand the PutObject row: the reason is **Implicitly denied (no matching statements)**, because nothing allows it. Now change the `aws:RequestedRegion` value to `eu-west-1` and run again: GetObject becomes **denied** too, because the condition no longer matches.

## Step 3: Require MFA for GetObject

1. Back in the IAM console, open **Policies > lab-s3-read-us-east-1 > Edit**, choose **JSON**, and replace the policy with:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ListInUsEast1",
      "Effect": "Allow",
      "Action": "s3:ListAllMyBuckets",
      "Resource": "*",
      "Condition": {"StringEquals": {"aws:RequestedRegion": "us-east-1"}}
    },
    {
      "Sid": "GetObjectWithMfaInUsEast1",
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "*",
      "Condition": {
        "StringEquals": {"aws:RequestedRegion": "us-east-1"},
        "Bool": {"aws:MultiFactorAuthPresent": "true"}
      }
    }
  ]
}
```

2. Choose **Next**, then **Save changes**. This creates a new default version of the policy.
3. In the simulator tab, select `lab-sim-user` again so it reloads the policy. Under **Simulation Settings**, set `aws:RequestedRegion` to `us-east-1` and `aws:MultiFactorAuthPresent` to `true`. Run the simulation: **GetObject: allowed**.
4. Change `aws:MultiFactorAuthPresent` to `false` and run again: **GetObject: denied** (implicitly). PutObject stays implicitly denied in both runs.

CLI fallback:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::$ACCOUNT:user/lab-sim-user \
  --action-names s3:GetObject s3:PutObject \
  --context-entries ContextKeyName=aws:RequestedRegion,ContextKeyValues=us-east-1,ContextKeyType=string \
                    ContextKeyName=aws:MultiFactorAuthPresent,ContextKeyValues=true,ContextKeyType=boolean \
  --query 'EvaluationResults[].[EvalActionName,EvalDecision]' --output table
```

Expect `allowed` for `s3:GetObject` and `implicitDeny` for `s3:PutObject`. Run it again with `ContextKeyValues=false` for MFA, and GetObject shows `implicitDeny`.

## Step 4: Find your change in CloudTrail

1. Open the **CloudTrail** console in us-east-1 and choose **Event history**.
2. Under **Lookup attributes**, choose **Event name** and type `CreatePolicy`.
3. Open the event. Check **User name** (your admin identity), **Event time** and, in the event record, `requestParameters.policyName`. Your edit in step 3 appears as a separate `CreatePolicyVersion` event.

Events can take a few minutes to appear. CLI fallback:

```bash
aws cloudtrail lookup-events --region us-east-1 --max-results 5 \
  --lookup-attributes AttributeKey=EventName,AttributeValue=CreatePolicy \
  --query 'Events[].[EventTime,Username,EventName]' --output table
```

## Step 5: Review IAM Access Analyzer

1. In the IAM console, under **Access Analyzer** in the left navigation, choose **Analyzer settings**. If an analyzer is listed, open **Resource analysis** and skip to step 4.
2. Choose **Create analyzer**. Choose **Resource analysis - External access**, **Name**: `lab-analyzer`, **Zone of trust**: **Current account**. Choose **Create analyzer**.
3. Wait a minute or two for the first scan.
4. Choose **Select analyzers**, pick your external access analyzer, choose **Update summary**, then review the **Active** findings. Each one names a resource (for example a bucket, role or KMS key) that an entity outside your account can access. In a fresh lab account there may be none.

## Check your work

- The simulator shows **s3:PutObject implicitly denied**, and **s3:GetObject allowed only when `aws:MultiFactorAuthPresent` is true** (and the Region is us-east-1).
- CloudTrail Event history shows your **CreatePolicy** event with your admin identity.
- You have opened IAM Access Analyzer and read its findings.

## Clean up

1. In IAM, open **Users > lab-sim-user > Delete**, type the user name and confirm. This detaches the policy.
2. Open **Policies > lab-s3-read-us-east-1 > Delete** and confirm (the console deletes the older version too).
3. If you created `lab-analyzer`, open **Access Analyzer > Analyzer settings**, select it and choose **Delete**. External access analyzers are free, so you may also keep it.

CLI fallback:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws iam detach-user-policy --user-name lab-sim-user --policy-arn arn:aws:iam::$ACCOUNT:policy/lab-s3-read-us-east-1
aws iam delete-user --user-name lab-sim-user
for v in $(aws iam list-policy-versions --policy-arn arn:aws:iam::$ACCOUNT:policy/lab-s3-read-us-east-1 \
  --query 'Versions[?!IsDefaultVersion].VersionId' --output text); do
  aws iam delete-policy-version --policy-arn arn:aws:iam::$ACCOUNT:policy/lab-s3-read-us-east-1 --version-id $v
done
aws iam delete-policy --policy-arn arn:aws:iam::$ACCOUNT:policy/lab-s3-read-us-east-1
aws accessanalyzer delete-analyzer --analyzer-name lab-analyzer --region us-east-1
```
