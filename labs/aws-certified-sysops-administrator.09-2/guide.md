# Lab: Route high-severity GuardDuty findings to a queue with EventBridge

**Goal:** turn on **Amazon GuardDuty**, generate **sample findings** so you have something to look at, and read a finding's type, severity and affected resource. Then build an **EventBridge** rule that forwards only **high-severity** findings to an SQS queue: the starting point for alerting or an automatic response such as a Lambda function that isolates an instance.

**Where and cost:** your own AWS account, in AWS CloudShell and the GuardDuty console, Region us-east-1. About 20 minutes. New GuardDuty accounts get a **30-day free trial**; after it, GuardDuty charges by the volume of logs and events it analyses. Sample findings cost nothing. EventBridge rules for AWS service events and a few SQS messages cost nothing noticeable. You turn GuardDuty off at the end, unless you already used it.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell**. Use one CloudShell tab for the whole lab.

## Part 1: Turn on GuardDuty

```bash
DET=$(aws guardduty list-detectors --query 'DetectorIds[0]' --output text)
if [ "$DET" = "None" ]; then
  DET=$(aws guardduty create-detector --enable --query DetectorId --output text); CREATED=yes
else
  CREATED=no
fi
echo "detector=$DET created_by_lab=$CREATED"
```

If GuardDuty was already on, the lab uses your existing detector and leaves it on at the end (`created_by_lab=no`). A **detector** is GuardDuty in one Region. Once enabled, it analyses CloudTrail management events, VPC Flow Logs and DNS logs, using its own copies, so you don't have to turn those logs on. Protection plans add S3 data events, EKS, runtime monitoring, malware scanning and more.

## Part 2: A queue and a rule for high-severity findings

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
Q_URL=$(aws sqs create-queue --queue-name soa-lab-guardduty-high --query QueueUrl --output text)
Q_ARN=arn:aws:sqs:us-east-1:$ACCOUNT_ID:soa-lab-guardduty-high
RULE_ARN=$(aws events put-rule --name soa-lab-guardduty-high --event-pattern '{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": {"severity": [{"numeric": [">=", 7]}]}}' --query RuleArn --output text)
cat > qpolicy.json <<EOF
{"Policy": "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"Service\":\"events.amazonaws.com\"},\"Action\":\"sqs:SendMessage\",\"Resource\":\"$Q_ARN\",\"Condition\":{\"ArnEquals\":{\"aws:SourceArn\":\"$RULE_ARN\"}}}]}"}
EOF
aws sqs set-queue-attributes --queue-url $Q_URL --attributes file://qpolicy.json
aws events put-targets --rule soa-lab-guardduty-high --targets Id=queue,Arn=$Q_ARN --query FailedEntryCount
```

GuardDuty sends every finding to the **default** event bus with the detail type `GuardDuty Finding`. Its severity is a number: **Low** is 1.0 to 3.9, **Medium** 4.0 to 6.9, **High** 7.0 to 8.9 and **Critical** 9.0 to 10.0 (used for attack sequences). The rule matches 7 and above, so only High and Critical findings reach the queue.

## Part 3: Generate sample findings

```bash
aws guardduty create-sample-findings --detector-id $DET --finding-types \
  "Recon:EC2/PortProbeUnprotectedPort" \
  "UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration.OutsideAWS"
sleep 30
aws guardduty list-findings --detector-id $DET \
  --finding-criteria '{"Criterion": {"service.additionalInfo.sample": {"Eq": ["true"]}}}' \
  --query FindingIds --output text > ids.txt
aws guardduty get-findings --detector-id $DET --finding-ids $(cat ids.txt) \
  --query 'Findings[].[Severity, Type, Resource.ResourceType]' --output text
```

You see two findings, for example:

- `2.0` (Low) `Recon:EC2/PortProbeUnprotectedPort` on an `Instance`: someone probed an open port on an EC2 instance.
- `8.0` (High) `UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration.OutsideAWS` on an `AccessKey`: credentials from an instance's role were used from outside AWS. That usually means they were stolen.

The finding type reads as **ThreatPurpose:ResourceType/ThreatFamily**. Sample findings are marked as samples and use made-up resource IDs, so nothing in your account is really affected. If you used GuardDuty before, you may see older samples too.

## Part 4: Check what reached the queue

```bash
sleep 30
aws sqs receive-message --queue-url $Q_URL --max-number-of-messages 10 --wait-time-seconds 10 \
  --query 'Messages[].Body' --output text | tr '\t' '\n' | \
  python3 -c "import sys, json; [print(json.loads(l)['detail']['severity'], json.loads(l)['detail']['type']) for l in sys.stdin if l.strip() not in ('', 'None')]"
```

New findings reach EventBridge within about 5 minutes; if nothing prints, wait and run the command again. Only the **high-severity** finding (severity 8, the credential exfiltration) is in the queue. The low-severity port probe was filtered out by the rule.

In production, the target would be an SNS topic that emails or pages the security team, a ticketing integration, or a Lambda function or Systems Manager Automation runbook that responds automatically: for example, it could disable the access key or move an instance into a quarantine security group. **AWS Security Hub** can collect GuardDuty findings with findings from other services into one view.

## Part 5: Look at it in the console

Open **Amazon GuardDuty**, **Findings**. The two sample findings are listed with `[SAMPLE]` in the title. Choose the high-severity one: the panel shows the affected resource, the action (the API call made from outside AWS), the actor's IP address and location, and when it was first and last seen. GuardDuty also suggests remediation steps in its documentation for each finding type.

## Check your work

- `get-findings` listed a low-severity port probe and a high-severity credential exfiltration finding.
- The queue received only the high-severity finding.

## Clean up

```bash
aws events remove-targets --rule soa-lab-guardduty-high --ids queue --query FailedEntryCount
aws events delete-rule --name soa-lab-guardduty-high
aws sqs delete-queue --queue-url $Q_URL
aws guardduty archive-findings --detector-id $DET --finding-ids $(cat ids.txt)
[ "$CREATED" = yes ] && aws guardduty delete-detector --detector-id $DET
rm -f qpolicy.json ids.txt
```

If the lab created the detector, `delete-detector` turns GuardDuty off and deletes its findings. If you already used GuardDuty, it stays on, and the sample findings are only archived.

## Troubleshooting

- **The queue is empty**: findings can take up to 5 minutes to reach EventBridge; wait and run Part 4 again. If you ran the lab before and an old sample of the same type still exists, GuardDuty counts the new one as another occurrence of the old finding and sends updates only every 6 hours by default, so archive the old samples first or expect no event. Check the rule's pattern with `aws events describe-rule --name soa-lab-guardduty-high`, and the queue policy names the rule ARN.
- **`list-findings` returns nothing**: sample findings take a few seconds to appear; wait and try again.
- **`create-detector` fails with `BadRequestException` because a detector exists**: run Part 1 again; it finds and reuses the existing detector.
- **The variables are empty after a CloudShell restart**: set `DET` with `aws guardduty list-detectors --query 'DetectorIds[0]' --output text`. Before deleting the detector, decide whether the lab created it.
