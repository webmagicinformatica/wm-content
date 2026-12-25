# Lab: Fix open SSH automatically with an AWS Config rule and remediation

**Goal:** record security group changes with **AWS Config**, evaluate them with the managed rule `restricted-ssh`, and attach an **automatic remediation**: a Systems Manager Automation runbook that removes SSH access open to the whole internet. Then open port 22 to `0.0.0.0/0` on purpose and watch Config find it and fix it on its own.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS Config console, Region us-east-1. About 30 minutes. Config charges per configuration item recorded (US$0.003) and per rule evaluation (US$0.001); recording only security groups for half an hour creates a few dozen of each, so a few cents at most. A small S3 bucket for Config's delivery channel costs almost nothing. Turn recording off at the end.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell**. Use one CloudShell tab for the whole lab.

Check whether Config already records in this Region:

```bash
aws configservice describe-configuration-recorder-status --query 'ConfigurationRecordersStatus[].[name, recording]' --output text
```

- **No output**: follow every part.
- **A recorder named `default` that isn't recording** (`default False`): run `aws configservice start-configuration-recorder --configuration-recorder-name default`, skip Part 1, and skip the recorder lines in the clean-up, because the recorder isn't yours to delete.
- Ignore recorders whose names start with `AWSConfigurationRecorderFor`: other AWS services manage them.
- **A recorder that is recording** (for example `default True`): skip Part 1, use the existing recorder, and skip the recorder lines in the clean-up. Check that it records security groups (`AWS::EC2::SecurityGroup`).

## Part 1: Record security group changes

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET=soa-lab-config-$ACCOUNT_ID
aws iam create-service-linked-role --aws-service-name config.amazonaws.com 2>/dev/null
aws s3 mb s3://$BUCKET
cat > config-bucket-policy.json <<EOF
{"Version": "2012-10-17", "Statement": [
  {"Effect": "Allow", "Principal": {"Service": "config.amazonaws.com"}, "Action": ["s3:GetBucketAcl", "s3:ListBucket"],
   "Resource": "arn:aws:s3:::$BUCKET", "Condition": {"StringEquals": {"aws:SourceAccount": "$ACCOUNT_ID"}}},
  {"Effect": "Allow", "Principal": {"Service": "config.amazonaws.com"}, "Action": "s3:PutObject",
   "Resource": "arn:aws:s3:::$BUCKET/AWSLogs/$ACCOUNT_ID/Config/*",
   "Condition": {"StringEquals": {"s3:x-amz-acl": "bucket-owner-full-control", "aws:SourceAccount": "$ACCOUNT_ID"}}}
]}
EOF
aws s3api put-bucket-policy --bucket $BUCKET --policy file://config-bucket-policy.json
cat > recorder.json <<EOF
{"name": "default",
 "roleARN": "arn:aws:iam::$ACCOUNT_ID:role/aws-service-role/config.amazonaws.com/AWSServiceRoleForConfig",
 "recordingGroup": {"allSupported": false, "includeGlobalResourceTypes": false,
   "recordingStrategy": {"useOnly": "INCLUSION_BY_RESOURCE_TYPES"},
   "resourceTypes": ["AWS::EC2::SecurityGroup"]}}
EOF
aws configservice put-configuration-recorder --configuration-recorder file://recorder.json
aws configservice put-delivery-channel --delivery-channel name=default,s3BucketName=$BUCKET
aws configservice start-configuration-recorder --configuration-recorder-name default
aws configservice describe-configuration-recorder-status --query 'ConfigurationRecordersStatus[0].[name, recording]' --output text
```

Output: `default  True`. Config now records a **configuration item** each time a security group changes, using the service-linked role `AWSServiceRoleForConfig`. It stores snapshots and history in the bucket. Recording only one resource type keeps the lab cheap; in production you'd usually record all types.

## Part 2: The rule and its remediation

```bash
aws configservice put-config-rule --config-rule '{
  "ConfigRuleName": "soa-restricted-ssh",
  "Source": {"Owner": "AWS", "SourceIdentifier": "INCOMING_SSH_DISABLED"},
  "Scope": {"ComplianceResourceTypes": ["AWS::EC2::SecurityGroup"]}}'
cat > ssm-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "ssm.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
aws iam create-role --role-name soa-lab-remediation --assume-role-policy-document file://ssm-trust.json --query Role.Arn --output text
aws iam put-role-policy --role-name soa-lab-remediation --policy-name revoke-ingress --policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":["ec2:DescribeSecurityGroups","ec2:RevokeSecurityGroupIngress"],"Resource":"*"}]}'
cat > remediation.json <<EOF
[{"ConfigRuleName": "soa-restricted-ssh",
  "TargetType": "SSM_DOCUMENT",
  "TargetId": "AWS-DisablePublicAccessForSecurityGroup",
  "Parameters": {
    "AutomationAssumeRole": {"StaticValue": {"Values": ["arn:aws:iam::$ACCOUNT_ID:role/soa-lab-remediation"]}},
    "GroupId": {"ResourceValue": {"Value": "RESOURCE_ID"}}},
  "Automatic": true,
  "MaximumAutomaticAttempts": 3,
  "RetryAttemptSeconds": 60}]
EOF
sleep 10
aws configservice put-remediation-configurations --remediation-configurations file://remediation.json \
  --query 'length(FailedBatches)'
```

Output: `0` (no failures). What you connected:

- `restricted-ssh` (identifier `INCOMING_SSH_DISABLED`) marks a security group **NON_COMPLIANT** if it allows port 22 from `0.0.0.0/0` or `::/0`.
- The remediation runs the AWS-owned runbook **`AWS-DisablePublicAccessForSecurityGroup`**, which removes rules that open SSH (22) and RDP (3389) to the internet. `RESOURCE_ID` passes the non-compliant group's ID.
- `Automatic: true` runs it without anyone clicking, with up to 3 tries 60 seconds apart.

## Part 3: Break the rule

```bash
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)
SG=$(aws ec2 create-security-group --group-name soa-lab-open-ssh --description "SOA lab: SSH open to the world" \
  --vpc-id $VPC --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 22 --cidr 0.0.0.0/0 --query Return
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 443 --cidr 0.0.0.0/0 --query Return
echo $SG
```

The group allows SSH and HTTPS from anywhere. HTTPS to the world is normal for a web server; SSH to the world is not.

The lab uses the **default VPC** on purpose. In other VPCs, the runbook `AWS-DisablePublicAccessForSecurityGroup` fails with `InvalidPermission.NotFound` unless the group has all four rules it tries to remove (ports 22 and 3389, from `0.0.0.0/0` and `::/0`). For those groups, you'd write your own Automation runbook that revokes only the rules that exist.

## Part 4: Watch Config detect and fix it

Config records the change and evaluates the rule within a few minutes. Check every minute:

```bash
for i in $(seq 1 12); do
  C=$(aws configservice get-compliance-details-by-resource --resource-type AWS::EC2::SecurityGroup --resource-id $SG \
    --query 'EvaluationResults[0].ComplianceType' --output text)
  P=$(aws ec2 describe-security-groups --group-ids $SG --query 'SecurityGroups[0].IpPermissions[].FromPort' --output text)
  echo "$(date +%T) compliance=$C open ports=$P"
  sleep 60
done
```

You see something like:

1. `compliance=None open ports=22 443` while Config catches up,
2. then `compliance=NON_COMPLIANT`,
3. then, a minute or two later, `open ports=443`: the remediation removed port 22 and left 443 alone,
4. and finally `compliance=COMPLIANT` after Config records the fixed group.

Look at the remediation in the console:

1. Open **AWS Config**, **Rules**, `soa-restricted-ssh`. The **Resources in scope** list shows your group's compliance. The **Remediation action** section shows the runbook and **Automatic** remediation.
2. Open **Systems Manager**, **Automation**: an execution of `AWS-DisablePublicAccessForSecurityGroup` with status **Success**. Open it to see each step and the group ID it received.
3. In Config, open **Resources**, find `soa-lab-open-ssh`, and choose **Resource timeline**: the configuration items before and after the fix, and the compliance changes.

## Check your work

- The group went `NON_COMPLIANT`, then had port 22 removed without your action, then went `COMPLIANT`.
- Port 443 is still open: the runbook only removed the risky rule.
- Systems Manager Automation shows a successful execution of `AWS-DisablePublicAccessForSecurityGroup`.

## Clean up

```bash
aws configservice delete-remediation-configuration --config-rule-name soa-restricted-ssh
aws configservice delete-config-rule --config-rule-name soa-restricted-ssh
aws ec2 delete-security-group --group-id $SG
aws configservice stop-configuration-recorder --configuration-recorder-name default
aws configservice delete-delivery-channel --delivery-channel-name default
aws configservice delete-configuration-recorder --configuration-recorder-name default
aws s3 rb s3://$BUCKET --force
aws iam delete-role-policy --role-name soa-lab-remediation --policy-name revoke-ingress
aws iam delete-role --role-name soa-lab-remediation
rm -f config-bucket-policy.json recorder.json ssm-trust.json remediation.json
```

If you used an existing recorder, skip the `stop-configuration-recorder`, `delete-delivery-channel`, `delete-configuration-recorder` and `s3 rb` lines. The service-linked role `AWSServiceRoleForConfig` can stay; it costs nothing.

## Troubleshooting

- **`put-delivery-channel` fails with `InsufficientDeliveryPolicyException`**: the bucket policy is missing or wrong; check it with `aws s3api get-bucket-policy --bucket $BUCKET`.
- **`MaxNumberOfConfigurationRecordersExceededException`**: a recorder already exists; use it (see "Before you start").
- **Compliance stays `None` after 10 minutes**: check the recorder is recording, and that it records `AWS::EC2::SecurityGroup`. You can trigger an evaluation with `aws configservice start-config-rules-evaluation --config-rule-names soa-restricted-ssh`.
- **`NON_COMPLIANT` but port 22 stays open**: open **Systems Manager**, **Automation** and read the failed execution. An `AccessDenied` there means the remediation role is missing a permission or was too new; run `aws configservice start-remediation-execution --config-rule-name soa-restricted-ssh --resource-keys resourceType=AWS::EC2::SecurityGroup,resourceId=$SG`.
- **`create-security-group` fails and `echo $VPC` prints `None`**: the Region has no default VPC; create one with `aws ec2 create-default-vpc` and run Part 3 again. A VPC costs nothing, so you can keep it.
- **`delete-security-group` fails with `DependencyViolation`**: something uses the group; this lab attaches it to nothing, so check you're deleting `soa-lab-open-ssh`.
