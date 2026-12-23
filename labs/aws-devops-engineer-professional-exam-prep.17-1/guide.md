# Lab: Route GuardDuty sample findings and root sign-in alerts to email with EventBridge

**Goal:** Turn on Amazon GuardDuty, send only its high-severity findings to your inbox as readable one-line messages through Amazon EventBridge and Amazon SNS, add an alert for root user console sign-ins, and run CloudFormation drift detection.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 30 minutes. Free during the GuardDuty 30-day free trial for accounts that have not used it before; EventBridge rules for AWS service events and a few SNS emails cost nothing or fractions of a cent. If your trial is used up, check the current GuardDuty pricing page before you enable it.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**.
- Check **CloudTrail > Trails**. The root sign-in alert relies on CloudTrail delivering events to EventBridge, which needs a trail. If you have none, choose **Create trail**, name `dop-trail`, let it create a new S3 bucket, and keep management events only. The first copy of management events in a trail has no CloudTrail charge; the S3 storage is tiny.

## Step 1: Enable GuardDuty

1. Open **GuardDuty > Get started > Enable GuardDuty**.
2. Don't generate sample findings yet. GuardDuty sends a new finding to EventBridge within about five minutes, but a repeated sample counts as an update, which is published on a slower schedule (six hours by default). Creating the rule first means the first samples reach it.

If GuardDuty was already on and you generated samples before, open **Settings** and set **Findings export options > Frequency for updated findings** to **15 minutes**.

## Step 2: Create the SNS topic

1. **SNS > Topics > Create topic**: Type **Standard**, Name `dop-security`. **Create topic**.
2. **Create subscription**: Protocol **Email**, your email address. Open the email and choose **Confirm subscription**.

## Step 3: Create the high-severity rule with an input transformer

1. **EventBridge > Rules > Create rule**: name `dop-guardduty-high`, event bus **default**, **Rule with an event pattern**. **Next**.
2. Creation method **Custom pattern (JSON editor)**:

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": {
    "severity": [{ "numeric": [">=", 7] }]
  }
}
```

GuardDuty severity is a number: 7.0 to 8.9 is High and 9.0 and above is Critical, so this matches both.

3. **Next**. Target **AWS service > SNS topic > dop-security**.
4. Expand **Additional settings**, **Configure target input > Input transformer > Configure input transformer**.
5. Target input transformer, **Input path**:

```json
{
  "type": "$.detail.type",
  "severity": "$.detail.severity",
  "account": "$.detail.accountId",
  "region": "$.region"
}
```

6. **Template** (keep the double quotes, so SNS sends plain text):

```
"GuardDuty finding <type> with severity <severity> in account <account> (<region>)."
```

7. **Confirm**, **Next** through to **Create rule**. The console adds permission for EventBridge to publish to the topic.

## Step 4: Generate sample findings

Open **Settings**, section **Sample findings**, **Generate sample findings**. In **Findings** you see one sample of each finding type, prefixed `[SAMPLE]`, with Low, Medium, High and, for some types, Critical severity. CLI fallback:

```bash
D=$(aws guardduty list-detectors --query 'DetectorIds[0]' --output text)
aws guardduty create-sample-findings --detector-id "$D"
```

Within a few minutes you receive emails such as:

`GuardDuty finding CryptoCurrency:EC2/BitcoinTool.B with severity 8 in account 111122223333 (us-east-1).`

You only get emails for findings with severity 7 or more. Low and Medium samples do not match the pattern.

## Step 5: Alert on root console sign-ins

1. **EventBridge > Rules > Create rule**: name `dop-root-signin`, event bus **default**, **Rule with an event pattern**. **Next**.
2. Custom pattern:

```json
{
  "source": ["aws.signin"],
  "detail-type": ["AWS Console Sign In via CloudTrail"],
  "detail": {
    "userIdentity": { "type": ["Root"] }
  }
}
```

3. Target **SNS topic > dop-security**. Optionally add an input transformer with `"$.detail.sourceIPAddress"` and `"$.time"`. **Create rule**.

Create this rule in us-east-1: CloudTrail records root console sign-ins there in most cases, so a rule in another Region could miss them. If you want to test it, sign in once as the root user; otherwise it is enough that the rule is in place.

## Step 6: Run drift detection

1. Open **CloudFormation > Stacks** and select any stack you still have from earlier labs.
2. **Stack actions > Detect drift**. When it finishes, **Stack actions > View drift results**.
3. Note the **Drift status** (IN_SYNC or DRIFTED) and, for each drifted resource, the property that differs.

CLI fallback: `aws cloudformation detect-stack-drift --stack-name <stack-name>`, then `aws cloudformation describe-stack-drift-detection-status --stack-drift-detection-id <id>`. If you have no stacks, skip this step.

## Check your work

- Emails arrived for the high-severity sample findings only, each as one readable sentence.
- `dop-root-signin` exists in us-east-1 with the root sign-in pattern and `dop-security` as its target.
- You noted the drift status of a stack, or skipped it because you had none.

## Clean up

1. **GuardDuty > Findings**: select the sample findings, **Actions > Archive**.
2. If you do not want to keep GuardDuty after the trial: **Settings > Suspend GuardDuty** (stops monitoring and charges) or **Disable GuardDuty** (also deletes findings and settings).
3. Delete the EventBridge rules `dop-guardduty-high` and `dop-root-signin`.
4. Delete the SNS topic `dop-security`; its subscription goes with it.
5. If you created `dop-trail` for this lab, delete it in **CloudTrail > Trails**, then empty and delete its S3 bucket.
