# Lab: Deploy a stack with CloudFormation and alarm on it with CloudWatch

**Goal:** deploy an Amazon SQS queue and an Amazon SNS topic from a CloudFormation template, alarm on the queue's depth with Amazon CloudWatch, trigger the alarm, and preview a template change with a change set before applying it.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region us-east-1. About 25 minutes, including a few minutes waiting for metrics. Cost: effectively nothing; a few SQS requests and one email, and CloudWatch alarms are prorated by the hour.

**Before you start:** sign in as your admin identity, switch the console to **US East (N. Virginia) us-east-1**, open AWS CloudShell from the console toolbar, and have an email inbox you can check.

## Part 1: Write the template

1. In CloudShell, create the template file:

```bash
cat > lab-stack.yaml <<'YAML'
AWSTemplateFormatVersion: "2010-09-09"
Description: Work queue and alert topic for the CloudWatch lab
Parameters:
  AlertEmail:
    Type: String
    Description: Email address that receives alarm messages
Resources:
  WorkQueue:
    Type: AWS::SQS::Queue
    Properties:
      QueueName: saa-lab-work
  AlertTopic:
    Type: AWS::SNS::Topic
    Properties:
      TopicName: saa-lab-alerts
  AlertEmailSubscription:
    Type: AWS::SNS::Subscription
    Properties:
      TopicArn: !Ref AlertTopic
      Protocol: email
      Endpoint: !Ref AlertEmail
Outputs:
  QueueUrl:
    Value: !Ref WorkQueue
  TopicArn:
    Value: !Ref AlertTopic
YAML
```

`Ref` on a queue returns its URL, and on a topic returns its ARN, so the outputs need no other functions.

## Part 2: Create the stack

2. Deploy it, using your own email address in place of `you@example.com`:

```bash
aws cloudformation deploy --template-file lab-stack.yaml \
  --stack-name saa-lab-monitor \
  --parameter-overrides AlertEmail=you@example.com
```

The command waits, then prints `Successfully created/updated stack - saa-lab-monitor`.

3. Open the **CloudFormation** console, choose **Stacks > saa-lab-monitor** and check that **Status** shows **CREATE_COMPLETE**. Open the **Resources** tab (three resources) and the **Outputs** tab (**QueueUrl** and **TopicArn**).
4. Open the email titled **AWS Notification - Subscription Confirmation** and choose **Confirm subscription**. In the **SNS** console, under **Subscriptions**, the email endpoint now shows **Confirmed**. Without this step, no alarm email is delivered.
5. Save the outputs in CloudShell for later steps:

```bash
OUT="aws cloudformation describe-stacks --stack-name saa-lab-monitor --output text --query"
QUEUE_URL=$($OUT "Stacks[0].Outputs[?OutputKey=='QueueUrl'].OutputValue")
TOPIC_ARN=$($OUT "Stacks[0].Outputs[?OutputKey=='TopicArn'].OutputValue")
echo $QUEUE_URL $TOPIC_ARN
```

The echo prints the queue URL and the topic ARN.

## Part 3: Create the alarm

6. Open the **CloudWatch** console and choose **Alarms > All alarms > Create alarm > Select metric**.
7. Choose **SQS > Queue Metrics**, tick **ApproximateNumberOfMessagesVisible** for **saa-lab-work**, and choose **Select metric**.
8. **Statistic:** Maximum. **Period:** 1 minute.
9. Under **Conditions**: **Threshold type:** Static, **Whenever ApproximateNumberOfMessagesVisible is...** **Greater**, **than...** `5`. Under **Additional configuration**, **Datapoints to alarm:** 1 out of 1. Choose **Next**.
10. **Alarm state trigger:** In alarm. **Send a notification to the following SNS topic:** Select an existing SNS topic, **saa-lab-alerts**. Choose **Next**.
11. **Alarm name:** `saa-lab-queue-depth`. Choose **Next**, then **Create alarm**. The alarm starts in **Insufficient data**.

A brand-new queue's metrics can take several minutes to appear in the metric list. If **saa-lab-work** isn't listed yet, use the CLI instead, which doesn't need existing data:

```bash
aws cloudwatch put-metric-alarm --alarm-name saa-lab-queue-depth \
  --namespace AWS/SQS --metric-name ApproximateNumberOfMessagesVisible \
  --dimensions Name=QueueName,Value=saa-lab-work \
  --statistic Maximum --period 60 --evaluation-periods 1 \
  --threshold 5 --comparison-operator GreaterThanThreshold \
  --alarm-actions "$TOPIC_ARN"
```

## Part 4: Trigger the alarm

12. Send ten messages to the queue. Nothing reads them, so they stay visible:

```bash
for i in $(seq 1 10); do
  aws sqs send-message --queue-url "$QUEUE_URL" --message-body "job $i" --query MessageId --output text
done
```

Ten message IDs are printed, one per line.

13. Wait a few minutes; SQS metrics reach CloudWatch with a short delay. Refresh **Alarms**: **saa-lab-queue-depth** turns to **In alarm**, and an email titled **ALARM: "saa-lab-queue-depth" in US East (N. Virginia)** arrives. You can check from CloudShell too:

```bash
aws cloudwatch describe-alarms --alarm-names saa-lab-queue-depth --query "MetricAlarms[0].StateValue" --output text
```

It prints `ALARM`.

## Part 5: Preview a change with a change set

14. Add a tag to the queue. Open `lab-stack.yaml` in an editor (`nano lab-stack.yaml`) and add these lines under `QueueName: saa-lab-work`, with `Tags` lined up under `QueueName`:

```yaml
      Tags:
        - Key: team
          Value: lab
```

15. Create a change set, without applying it, and list what would change:

```bash
aws cloudformation create-change-set --stack-name saa-lab-monitor \
  --change-set-name add-queue-tag --template-body file://lab-stack.yaml \
  --parameters ParameterKey=AlertEmail,UsePreviousValue=true
aws cloudformation wait change-set-create-complete \
  --stack-name saa-lab-monitor --change-set-name add-queue-tag
aws cloudformation describe-change-set --stack-name saa-lab-monitor \
  --change-set-name add-queue-tag --output table \
  --query "Changes[].ResourceChange.[Action,LogicalResourceId,Replacement]"
```

The table has one row: `Modify | WorkQueue | False`. Only the queue changes, and it is modified in place, not replaced.

16. In the CloudFormation console, open **saa-lab-monitor > Change sets > add-queue-tag** and read the same change. Choose **Execute change set** (keep the default rollback option) and confirm. The stack status moves to **UPDATE_COMPLETE**.

## Check your work

- The stack showed **CREATE_COMPLETE**, with the queue URL in its outputs.
- The alarm went to **In alarm** (`ALARM`), and you received the alarm email.
- The change set listed a **Modify** action on **WorkQueue**, with no replacement.

## Clean up

No later lab in this section needs these resources, so remove them all.

1. Delete the alarm: in CloudWatch, select **saa-lab-queue-depth** and choose **Actions > Delete**, or run:

```bash
aws cloudwatch delete-alarms --alarm-names saa-lab-queue-depth
```

2. Delete the stack, which deletes the queue (with its messages), the topic and the email subscription:

```bash
aws cloudformation delete-stack --stack-name saa-lab-monitor
aws cloudformation wait stack-delete-complete --stack-name saa-lab-monitor
```

The wait command returns with no output when the stack is gone. Cost: effectively nothing (alarms are prorated by the hour).
