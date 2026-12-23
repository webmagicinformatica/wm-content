# Troubleshooting monitoring: missing logs, silent alarms and broken agents

You set up a trail, a metric filter and an alarm for root sign-ins. A week later, someone uses the root user, and nothing happens. No email, no alarm, and when you look, perhaps no log either. Monitoring that fails silently is worse than none, because people trust it. The fix is to stop guessing and check the chain one link at a time.

## The chain idea

Every log, metric or alert travels through five links:

| Link | Question to ask | Typical failure |
|---|---|---|
| **Source** | Is the event produced at all? | Service or agent not running, wrong Region, feature not enabled |
| **Permission** | May the sender write to the destination? | Missing IAM role, bucket policy or KMS key policy |
| **Delivery** | Is it being sent and arriving? | Delivery errors, no network path, wrong log group or bucket |
| **Storage** | Is it stored where you look? | Different prefix, account or Region; retention deleted it |
| **Alert** | Does something act on it? | Filter doesn't match, alarm misconfigured, target can't receive |

Start at the source and move forward. The first link that fails is your problem.

## CloudWatch agent problems

The CloudWatch agent sends logs and extra metrics (memory, disk) from instances and servers. When nothing arrives:

1. **IAM role**: the instance profile needs permission to write logs and metrics. The AWS managed policy `CloudWatchAgentServerPolicy` covers this.
2. **Config file**: check that the file the agent loaded lists the right log file paths, log group names and Region. Load it again with:

   ```bash
   sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
     -a fetch-config -m ec2 -s \
     -c file:/opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json
   ```

3. **Status**: `sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -a status` shows whether it is `running` and which config it uses.
4. **The agent's own log**: `/opt/aws/amazon-cloudwatch-agent/logs/amazon-cloudwatch-agent.log` records access denied errors, unreadable files and connection failures.
5. **Network**: an instance in a private subnet needs a NAT gateway or VPC interface endpoints for CloudWatch Logs and CloudWatch.

Agent metrics appear in the `CWAgent` namespace by default, not under `AWS/EC2`.

## Missing CloudTrail or load balancer logs

For **CloudTrail**:

- `aws cloudtrail get-trail-status --name <trail>` shows `IsLogging`, `LatestDeliveryError` and `LatestCloudWatchLogsDeliveryError`. A stopped trail, or an error here, points straight at the broken link.
- The **bucket policy** must let `cloudtrail.amazonaws.com` check the bucket ACL and put objects, scoped to your trail with `aws:SourceArn`.
- If the trail uses **SSE-KMS**, the **key policy** must allow CloudTrail to use the key. Readers also need `kms:Decrypt` to open the log files.
- **Region**: a single-Region trail records only its own Region. Use a multi-Region trail.
- **CloudWatch Logs delivery** needs a role that CloudTrail can assume to write to the log group.

For **Application Load Balancer access logs**:

- Access logging is off by default; turn it on in the load balancer's attributes.
- The bucket must be in the **same Region** as the load balancer, and its bucket policy must allow Elastic Load Balancing to write (the exact principal depends on the Region; copy the policy from the current documentation).
- Access logs support S3-managed encryption (SSE-S3) on the bucket, not SSE-KMS. Check the current documentation for any change.

## Alarms that never fire

- **Wrong namespace or dimension**: an alarm must match the metric exactly. Metric filter metrics usually have **no dimensions**; an alarm that adds one watches a metric that doesn't exist.
- **Missing data treatment**: a metric filter only publishes when something matches. With missing data treated as `missing`, the alarm can sit in `INSUFFICIENT_DATA`. Choose `notBreaching` for "count of bad events" alarms, or set a default value of 0 on the filter.
- **Filter pattern doesn't match**: patterns are case-sensitive and JSON selectors must match the real field names. Test before you trust it:

  ```bash
  aws logs test-metric-filter \
    --filter-pattern '{ $.userIdentity.type = "Root" }' \
    --log-event-messages '{"userIdentity":{"type":"Root"},"eventName":"ConsoleLogin"}'
  ```

  A match is returned for the sample event; an empty list means the pattern is wrong.
- **No backfill**: a new metric filter only counts events that arrive after it was created.
- **Statistic and threshold**: `Sum` with threshold 1 for counts; `Average` can hide single events.
- **The action**: the SNS subscription may be unconfirmed, or an encrypted topic's key policy may block CloudWatch.

## EventBridge rules that don't match

- **Event pattern**: values are exact and case-sensitive, and every value must be in an array. Compare with a real event using `aws events test-event-pattern`.
- **Region**: rules match only events in their own Region. GuardDuty findings appear where they happen; IAM and other global service events appear in **us-east-1**.
- **Target permissions**: the SNS topic policy or Lambda resource policy must allow `events.amazonaws.com`, and encrypted targets need a key policy that allows it.
- **Rule metrics**: in CloudWatch, `MatchedEvents` greater than zero with `FailedInvocations` also greater than zero means the pattern works and the target is the problem. Add a dead-letter queue to the target to keep failed events.

## Worked example

Root sign-in alarms stay silent. You walk the chain:

1. Source: `get-trail-status` shows `IsLogging: true`.
2. Permission and delivery: `LatestCloudWatchLogsDeliveryError` is empty, and the log group has recent events.
3. Alert: `test-metric-filter` with a real root event returns a match. The alarm, though, has a dimension `InstanceId` that the filter never publishes.
4. You recreate the alarm without the dimension and set missing data to `notBreaching`. The next root sign-in sends an email.

## Try it

1. In AWS CloudShell (us-east-1), run `aws cloudtrail describe-trails` and then `aws cloudtrail get-trail-status --name <trail-name>` for one of your trails.
2. Run the `test-metric-filter` command above, then change `"Root"` to `"root"` and run it again. The second test returns no match.
3. Nothing to clean up; these commands only read.

## Exam tips

- Logs from an instance missing: check the **instance profile** first, then the agent config and its log.
- CloudTrail delivery failing after adding encryption: the **KMS key policy** doesn't allow CloudTrail.
- An alarm in `INSUFFICIENT_DATA` on a metric filter: **missing data treatment** or a **pattern that never matches**.
- An EventBridge rule in eu-west-1 never sees IAM events: they arrive in **us-east-1**.
- Rule matches but nothing arrives: the **target's resource policy** or key policy.

## Key terms

- **Monitoring chain**: source, permission, delivery, storage, alert.
- **Missing data treatment**: how an alarm treats periods with no data points.
- **Dead-letter queue**: an SQS queue that keeps events a target failed to receive.
