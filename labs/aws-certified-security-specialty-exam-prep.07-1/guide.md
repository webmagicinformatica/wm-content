# Lab: Turn on GuardDuty, generate sample findings and email the high ones

**Goal**: turn on Amazon GuardDuty, create sample findings, and build an Amazon EventBridge rule that emails you a readable one-line message for every finding with severity 7 or more.

**Where and cost**: your own AWS account, in the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 20 minutes. GuardDuty starts a 30-day free trial the first time you enable it in an account and Region; after the trial it is charged by usage, so the clean-up step matters. EventBridge rules for AWS service events on the default bus and a few SNS emails cost nothing or very little; check the current pricing pages if you are unsure.

**Before you start**

- Sign in as an IAM user or role with administrator access (not the root user).
- Set the Region selector (top right) to **US East (N. Virginia)**.
- Have an email inbox you can open during the lab.

## Step 1: Enable GuardDuty

1. Open the **GuardDuty** console. If GuardDuty is new to this account, choose **Get started**, then **Enable GuardDuty**. If it is already enabled, skip to the next numbered step.
2. In the left menu choose **Usage** (or **Free trial** in some console layouts) and note the date your trial ends.
3. Choose **Settings**. Under **Findings export options**, set **Frequency for updated findings** to **Update EventBridge and S3 every 15 minutes**, and save. This makes repeated sample findings reach EventBridge sooner.

CloudShell fallback (open CloudShell from the icon in the top bar):

```bash
aws guardduty create-detector --enable --finding-publishing-frequency FIFTEEN_MINUTES
DETECTOR=$(aws guardduty list-detectors --query 'DetectorIds[0]' --output text)
echo "$DETECTOR"
```

The first command prints a `DetectorId` (or an error saying a detector already exists, which is fine). The last command prints the detector ID, a long string of letters and digits. If GuardDuty was already enabled, set the frequency with `aws guardduty update-detector --detector-id "$DETECTOR" --finding-publishing-frequency FIFTEEN_MINUTES`.

## Step 2: Generate sample findings and filter them

1. In **Settings**, scroll to **Sample findings** and choose **Generate sample findings**.
2. Choose **Findings** in the left menu. After a few seconds you see a long list of findings whose titles start with `[SAMPLE]`.
3. In the filter bar, choose **Severity**, then **High**. Only high-severity samples remain.
4. Open one finding. Read the **finding type** (the threat purpose comes first, for example `UnauthorizedAccess` or `Backdoor`), the **severity** number, the **resource** and the **actor**.

CloudShell check:

```bash
aws guardduty list-findings --detector-id "$DETECTOR" \
  --finding-criteria '{"Criterion":{"severity":{"Gte":7}}}' \
  --query 'length(FindingIds)'
```

Expected output: a number greater than zero, the count of findings with severity 7 or more.

## Step 3: Create the SNS topic and confirm your email

1. Open the **Amazon SNS** console and choose **Topics**, then **Create topic**.
2. **Type**: Standard. **Name**: `scs-lab-alerts`. Leave encryption off for this lab (an encrypted topic would need a customer managed key whose policy allows EventBridge). Choose **Create topic**.
3. On the topic page choose **Create subscription**. **Protocol**: Email. **Endpoint**: your email address. Choose **Create subscription**.
4. Open the email from AWS Notifications and choose **Confirm subscription**. The subscription status changes from *Pending confirmation* to *Confirmed*.

CloudShell fallback (replace the address with your own):

```bash
TOPIC=$(aws sns create-topic --name scs-lab-alerts --query TopicArn --output text)
aws sns subscribe --topic-arn "$TOPIC" --protocol email --notification-endpoint you@example.com
```

The second command prints `"SubscriptionArn": "pending confirmation"` until you confirm the email.

## Step 4: Create the EventBridge rule with an input transformer

1. Open the **Amazon EventBridge** console and choose **Rules**, then **Create rule**.
2. **Name**: `scs-guardduty-high`. **Event bus**: default. **Rule type**: Rule with an event pattern. Choose **Next**.
3. **Event source**: AWS events or EventBridge partner events. Under **Creation method** choose **Custom pattern (JSON editor)** and paste:

   ```json
   {
     "source": ["aws.guardduty"],
     "detail-type": ["GuardDuty Finding"],
     "detail": { "severity": [{ "numeric": [">=", 7] }] }
   }
   ```

   Choose **Next**.
4. **Target types**: AWS service. **Select a target**: SNS topic. **Topic**: `scs-lab-alerts`.
5. Expand **Additional settings**. For **Configure target input** choose **Input transformer**, then **Configure input transformer**.
6. In **Target input transformer**, **Input path**:

   ```json
   {"type": "$.detail.type", "severity": "$.detail.severity", "account": "$.detail.accountId", "region": "$.region"}
   ```

   **Template**:

   ```text
   "GuardDuty finding <type> with severity <severity> in account <account>, Region <region>."
   ```

   Choose **Confirm**, then **Next**, **Next**, and **Create rule**.

The console adds a statement to the topic's access policy that lets EventBridge publish. If you create the rule from the CLI instead, you must add that permission yourself.

## Step 5: Generate sample findings again and check your inbox

1. Back in GuardDuty, **Settings**, choose **Generate sample findings** again.
2. Wait a few minutes. Within about 15 minutes you should receive several emails, each one a single sentence such as *GuardDuty finding Backdoor:EC2/C&CActivity.B with severity 8 in account 111122223333, Region us-east-1.*
3. If nothing arrives, open the rule in EventBridge and choose the **Monitoring** tab. `MatchedEvents` above zero with `FailedInvocations` above zero means the topic policy is the problem; no matched events means the pattern or the Region is wrong.

## Check your work

- The sample findings appear in GuardDuty, and the **Severity: High** filter shows several of them.
- An email with a finding type arrives from the `scs-lab-alerts` topic, as one readable sentence rather than raw JSON.

## Clean up

1. Delete the EventBridge rule: **Rules**, select `scs-guardduty-high`, **Delete**.
2. If you are doing the next lab (root sign-in alarm) now, keep the `scs-lab-alerts` topic; that lab deletes it at the end. Otherwise delete the SNS topic: **Topics**, select `scs-lab-alerts`, **Delete**.
3. Suspend or disable GuardDuty before the trial ends if you don't want to pay. In **Settings**, **Suspend GuardDuty** stops monitoring and charges but keeps findings; **Disable GuardDuty** deletes its findings and settings. CLI: `aws guardduty delete-detector --detector-id "$DETECTOR"` disables it.
