# Lab: EventBridge for operations: an input transformer, a dead-letter queue, an archive and a replay

## Goal

Route operational events with **Amazon EventBridge** so none are lost: an **input transformer** that sends only what the target needs, a **dead-letter queue** that catches events the target refuses, and an **archive** from which you **replay** past events after fixing the target.

## Where and cost

- Your own AWS account: AWS CloudShell and the EventBridge console in us-east-1.
- About 35 minutes.
- Cost: nothing in practice. A few dozen custom events, an archive of a few KB and two SQS queues, inside the free allowances or a fraction of a cent.

## Before you start

- Watch the lessons "Amazon EventBridge: event buses, rules, patterns, input transformers and troubleshooting" and "Operational events: AWS Health, CloudTrail and EventBridge with fan-out, queue and workflow patterns".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Use one CloudShell tab for the whole lab.

## Step 1: A bus, a target queue and a dead-letter queue

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws events create-event-bus --name dop-ops --query EventBusArn --output text
TQ=$(aws sqs create-queue --queue-name dop-ops-tickets --query QueueUrl --output text)
DLQ=$(aws sqs create-queue --queue-name dop-ops-dlq --query QueueUrl --output text)
TQ_ARN=arn:aws:sqs:us-east-1:$ACCOUNT:dop-ops-tickets; DLQ_ARN=arn:aws:sqs:us-east-1:$ACCOUNT:dop-ops-dlq
RULE_ARN=arn:aws:events:us-east-1:$ACCOUNT:rule/dop-ops/dop-deploy-failed
policy() { echo "{\"Policy\":\"{\\\"Version\\\":\\\"2012-10-17\\\",\\\"Statement\\\":[{\\\"Effect\\\":\\\"Allow\\\",\\\"Principal\\\":{\\\"Service\\\":\\\"events.amazonaws.com\\\"},\\\"Action\\\":\\\"sqs:SendMessage\\\",\\\"Resource\\\":\\\"$1\\\",\\\"Condition\\\":{\\\"ArnEquals\\\":{\\\"aws:SourceArn\\\":\\\"$RULE_ARN\\\"}}}]}\"}"; }
aws sqs set-queue-attributes --queue-url $DLQ --attributes "$(policy $DLQ_ARN)"
```

The DLQ policy lets this one rule (and nothing else) send to it. The ticket queue gets **no** policy yet: that is the bug you will fix later.

## Step 2: A rule with an input transformer and a DLQ

```bash
aws events put-rule --event-bus-name dop-ops --name dop-deploy-failed \
  --event-pattern '{"source":["dop.pipeline"],"detail-type":["Deployment State Change"],"detail":{"state":["FAILED"]}}' \
  --query RuleArn --output text
cat > targets.json <<JSON
[{"Id":"tickets","Arn":"$TQ_ARN",
  "InputTransformer":{"InputPathsMap":{"app":"$.detail.application","env":"$.detail.environment","id":"$.detail.deploymentId"},
    "InputTemplate":"{\"summary\":\"Deployment <id> of <app> failed in <env>\",\"priority\":\"P2\"}"},
  "DeadLetterConfig":{"Arn":"$DLQ_ARN"},
  "RetryPolicy":{"MaximumRetryAttempts":2,"MaximumEventAgeInSeconds":60}}]
JSON
aws events put-targets --event-bus-name dop-ops --rule dop-deploy-failed --targets file://targets.json \
  --query FailedEntryCount
```

Output: `0`. The rule matches only failed deployments. The input transformer turns a large event into a two-field ticket. The retry policy gives up after 2 retries or 60 seconds, then the DLQ receives the event.

## Step 3: An archive on the bus

```bash
aws events create-archive --archive-name dop-ops-archive \
  --event-source-arn arn:aws:events:us-east-1:$ACCOUNT:event-bus/dop-ops --retention-days 1 \
  --event-pattern '{"source":["dop.pipeline"]}' --query State --output text
sleep 60
```

The archive keeps every `dop.pipeline` event for a day. It needs a minute before it starts recording.

## Step 4: Send events while the target is broken

```bash
send() { aws events put-events --entries "[{\"EventBusName\":\"dop-ops\",\"Source\":\"dop.pipeline\",\"DetailType\":\"Deployment State Change\",\"Detail\":\"{\\\"application\\\":\\\"checkout\\\",\\\"environment\\\":\\\"prod\\\",\\\"deploymentId\\\":\\\"$1\\\",\\\"state\\\":\\\"$2\\\"}\"}]" --query FailedEntryCount --output text; }
send d-101 FAILED; send d-102 SUCCEEDED; send d-103 FAILED
sleep 90
echo "tickets: $(aws sqs get-queue-attributes --queue-url $TQ --attribute-names ApproximateNumberOfMessages --query Attributes.ApproximateNumberOfMessages --output text)"
aws sqs receive-message --queue-url $DLQ --max-number-of-messages 10 --message-attribute-names All \
  --query 'Messages[].MessageAttributes.ERROR_CODE.StringValue' --output text
```

`put-events` succeeds (`0` failed entries), but the ticket queue has `0` messages. The DLQ holds the two `FAILED` events (the `SUCCEEDED` one never matched), and their `ERROR_CODE` attribute (for example `SQS_PERMISSION_DENIED` or a similar code) says why: EventBridge could not write to the queue. Without the DLQ, these events would have been dropped silently after the retries.

## Step 5: Fix the target and replay

```bash
aws sqs set-queue-attributes --queue-url $TQ --attributes "$(policy $TQ_ARN)"
START=$(date -u -d '-15 minutes' +%Y-%m-%dT%H:%M:%SZ); END=$(date -u +%Y-%m-%dT%H:%M:%SZ)
aws events start-replay --replay-name dop-replay-$(date +%s) \
  --event-source-arn arn:aws:events:us-east-1:$ACCOUNT:archive/dop-ops-archive \
  --event-start-time $START --event-end-time $END \
  --destination "{\"Arn\":\"arn:aws:events:us-east-1:$ACCOUNT:event-bus/dop-ops\",\"FilterArns\":[\"$RULE_ARN\"]}" \
  --query State --output text
sleep 120
aws sqs receive-message --queue-url $TQ --max-number-of-messages 10 --query 'Messages[].Body' --output text
```

The replay state starts as `STARTING`; after a couple of minutes the ticket queue returns two bodies such as `{"summary":"Deployment d-101 of checkout failed in prod","priority":"P2"}`. The replay sent the archived events again, only to the rule you named, so other rules on the bus did not see duplicates. Consumers should still be idempotent, because replays and retries can deliver an event more than once.

## Check your work

- Only `FAILED` deployments matched, and the transformer produced short ticket bodies.
- While the queue policy was missing, the events went to the DLQ with an error code.
- After the fix, a replay from the archive delivered both tickets.

## Clean up

```bash
aws events remove-targets --event-bus-name dop-ops --rule dop-deploy-failed --ids tickets
aws events delete-rule --event-bus-name dop-ops --name dop-deploy-failed
aws events delete-archive --archive-name dop-ops-archive
aws events delete-event-bus --name dop-ops
aws sqs delete-queue --queue-url $TQ; aws sqs delete-queue --queue-url $DLQ
```

If `delete-archive` fails because a replay is still running, wait a minute and run it again.

## Troubleshooting

- **The DLQ is empty too:** the DLQ policy is missing or names another rule ARN; check `aws sqs get-queue-attributes --queue-url $DLQ --attribute-names Policy`.
- **The replay delivers nothing:** the events were sent before the archive started recording, or the time window misses them; send two new `FAILED` events, wait two minutes and replay again.
- **`ValidationException` on `put-targets`:** check that `targets.json` contains your account ID in both ARNs.
