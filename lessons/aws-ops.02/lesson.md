# AWS CloudTrail: trails, organization trails, data events, integrity and CloudTrail Lake

Someone deleted a production database snapshot last night. Your manager asks three questions: who did it, from where, and can you prove the record wasn't changed afterwards? AWS CloudTrail answers the first two. How you set CloudTrail up decides whether you can answer the third.

## What CloudTrail records

CloudTrail records **API activity** in your AWS account: calls made from the console, the AWS CLI, SDKs and by AWS services acting for you. Each event says who made the call (the identity), when, from which source IP address, which API was called, on which resources, and whether it succeeded.

There are three ways to keep these events:

| Option | What you get | Good for |
|---|---|---|
| **Event history** | The last 90 days of management events, per Region, on by default, no setup | Quick look-ups during a recent incident |
| **Trail** | Events delivered as log files to an S3 bucket you choose, kept as long as you like; optional delivery to CloudWatch Logs | Long-term evidence, alerting, analysis with other tools |
| **CloudTrail Lake event data store** | Events stored in a managed data lake you query with SQL, with a retention period you choose | Investigations and audits without building your own pipeline |

Event history cannot be extended, filtered for data events or kept longer. If an incident is discovered after 90 days, only a trail or an event data store can help.

## Event types

- **Management events** (control plane): creating a bucket, changing a security group, attaching a policy, signing in to the console. Trails record these by default, split into read and write events.
- **Data events** (data plane): S3 object reads and writes (`GetObject`, `PutObject`, `DeleteObject`), Lambda function invocations, DynamoDB item activity and more. They are **off by default** because they are high volume and charged. Turn them on with event selectors, ideally only for the buckets or functions that matter.
- **Network activity events**: API calls made through **VPC endpoints** to supported AWS services, including calls that were denied. They help you see who is using your endpoints and whether a data perimeter is working.
- **Insights events**: CloudTrail learns the normal rate of API calls and errors, and records an event when the rate is unusual, such as a sudden burst of `DeleteObject` calls or access denied errors.

## Organization trails and a log archive account

In AWS Organizations you can create an **organization trail** from the management account or a delegated administrator account. It logs every member account, including accounts that join later. Member accounts can see the trail but cannot stop or delete it.

The usual design:

1. A dedicated **log archive account** owns one S3 bucket.
2. The organization trail is **multi-Region**, so activity in a Region you never use is still recorded. Attackers like unused Regions.
3. The bucket policy lets only the CloudTrail service write, using the `aws:SourceArn` condition for your trail.
4. Very few people can read the bucket, and nobody in the workload accounts can delete from it.

## Keeping the logs trustworthy

Four controls work together:

- **Log file validation.** CloudTrail writes a **digest file** every hour. It holds a SHA-256 hash of each log file delivered in that hour and is signed by CloudTrail. Each digest also refers to the previous one, forming a chain. `aws cloudtrail validate-logs` checks the chain and tells you whether any log file was changed or deleted after delivery. It proves integrity; it does not stop tampering.
- **SSE-KMS encryption.** Log files are encrypted with SSE-S3 by default. With a customer managed KMS key, the key policy decides who can decrypt, and every decrypt is itself logged.
- **A strict bucket policy**, plus MFA delete or tight IAM controls on who can delete objects.
- **S3 Object Lock** in compliance mode keeps log objects from being deleted or overwritten for the retention period, even by the root user.

## CloudTrail Lake

An **event data store** collects CloudTrail events (and can include events from other sources, such as AWS Config items or activity from non-AWS applications sent through an integration channel). You run **SQL queries** in the console or with the API, for example "all `DeleteSnapshot` calls in the last 30 days, by user". You choose the retention period when you create the store; check the current pricing page, because cost depends on ingestion and retention options.

**Availability**: since 31 May 2026, CloudTrail Lake no longer accepts new customers. Existing customers keep using it, and trails, Insights and aggregated events are not affected. In a new account, query trail logs with Amazon Athena, or use Amazon CloudWatch, which AWS recommends in place of Lake. The exam guide still lists CloudTrail Lake, so know what it does.

## Alerting with CloudWatch Logs

A trail can also send events to a **CloudWatch Logs log group** through an IAM role. There you create **metric filters**, for example for root user sign-ins or `ConsoleLogin` failures, and **alarms** that notify an Amazon SNS topic. For rule-based reactions to single events, Amazon EventBridge also receives CloudTrail management events.

## Worked example

A company has twelve accounts. They create an organization trail `org-trail` in the management account: multi-Region, management events, S3 data events only for the bucket that holds customer exports, log file validation on, SSE-KMS with a key in the log archive account, and delivery to a bucket with Object Lock. Three months later, an export file disappears. Event history has nothing that old, but the trail has the `DeleteObject` data event with the role session name and source IP. `validate-logs` confirms the logs for that week are intact, so the evidence holds.

## Try it

1. Open **CloudTrail > Event history** in us-east-1 and filter by **Event name** `ConsoleLogin`. Open one event and read `sourceIPAddress` and `userIdentity`.
2. In CloudShell, look up recent events from the CLI:

```bash
aws cloudtrail lookup-events --region us-east-1 \
  --lookup-attributes AttributeKey=EventName,AttributeValue=ConsoleLogin \
  --max-results 5
```

3. List any trails you already have and check their settings:

```bash
aws cloudtrail describe-trails --region us-east-1
```

Nothing is created in these steps, so there is nothing to clean up.

## Exam tips

- "Investigate something from four months ago" rules out Event history: it keeps only 90 days of management events.
- S3 object-level activity (who read or deleted a file) needs **data events**; they are not recorded by default.
- Log file validation **detects** changes using signed digest files; preventing deletion needs Object Lock, bucket policies and a separate log archive account.
- Use an **organization trail** delivered to a log archive account so member accounts cannot turn logging off.
- Unusual volumes of API calls or errors point to **CloudTrail Insights**.

## Key terms

- **Trail**: a configuration that delivers CloudTrail events to S3, and optionally CloudWatch Logs.
- **Management event / data event**: control-plane calls / high-volume resource operations such as S3 object access.
- **Organization trail**: one trail that logs every account in an organization.
- **Digest file**: an hourly signed file of log file hashes used by log file validation.
- **Event data store**: CloudTrail Lake storage you query with SQL.
