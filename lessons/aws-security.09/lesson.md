# Governance and auditing on AWS: CloudTrail, AWS Config, CloudWatch and access reports

On Monday morning a storage bucket is gone, a security group allows traffic from anywhere, and the website feels slow. Three questions follow: who deleted the bucket, when did the security group change, and is the slowness getting worse? AWS has a different service for each question, and knowing which is which is one of the most useful skills in cloud governance.

## AWS CloudTrail: who did what

**AWS CloudTrail** records API activity in your account: who made a call, which action, on which resource, when, and from which IP address. Every action in the console, the CLI or an SDK is an API call, so CloudTrail sees them all.

- **Event history** shows the last **90 days** of management events in each Region by default, at no extra charge.
- To keep logs longer, create a **trail** that delivers log files to an **Amazon S3** bucket (and optionally to Amazon CloudWatch Logs).
- A trail in a locked-down S3 bucket (ideally in a separate logging account) keeps the record even if someone later tries to cover their tracks.
- Think of it as the building's visitor book.

## AWS Config: what changed

**AWS Config** records the configuration of your resources and how it changes over time. You can see what a security group looked like last Tuesday and what it looks like now.

- **Config rules** evaluate resources against the settings you want, for example "S3 buckets must not allow public access", and flag non-compliant ones.
- Think of it as before-and-after photos of every room.

## Amazon CloudWatch: how it is running

**Amazon CloudWatch** collects **metrics** (CPU use, request counts, latency), **logs** (through CloudWatch Logs) and raises **alarms** when a metric crosses a threshold. It is for performance and operational health.

- Think of it as the thermostat display: it shows the current state and alerts you when it moves out of range.

## Access reports

| Report | What it shows |
|---|---|
| **IAM credential report** | Every IAM user in the account and the state of their passwords, access keys and MFA |
| **IAM last accessed information** | Which services a user, group or role has used, and when, so you can remove unused permissions |
| **IAM Access Analyzer** | Findings for resources shared outside your account or organisation, and unused access |

## Other logs worth knowing

- **VPC Flow Logs**: information about IP traffic to and from network interfaces in a VPC.
- **Amazon S3 server access logs**: details of requests made to a bucket.
- **Load balancer access logs**: details of requests sent to an Elastic Load Balancing load balancer.

## The quick map

| Question | Service |
|---|---|
| Who made this API call? | AWS CloudTrail |
| How was this resource configured, and is it compliant? | AWS Config |
| How is it performing? Alert me when it goes wrong | Amazon CloudWatch |
| Which users have no MFA or old keys? | IAM credential report |

## Worked example: Monday morning

1. In **CloudTrail** event history the team filters on the `DeleteBucket` event name and finds that the user Alice deleted the bucket at 10:02 from a known office IP address.
2. In **AWS Config** they open the security group's timeline and see the rule allowing traffic from anywhere was added on Sunday night. A Config rule now flags it as non-compliant.
3. In **CloudWatch** they look at the latency graph and set an alarm to notify them if it crosses their threshold.
4. Finally they download the **IAM credential report** and find two users without MFA.

## Try it

1. In the AWS Management Console open **CloudTrail**, then **Event history**. Filter by **Event name** for a recent action you took, such as `ConsoleLogin`.
2. Open **IAM**, choose **Credential report** and download it. Open the CSV and look at the MFA column.
3. Open **CloudWatch** and look at the default metrics for any service you use. Nothing was created, so there is nothing to clean up. (If you enable AWS Config to explore it, it records resources and can cost money; turn recording off afterwards.)

## Exam tips

- "Who did this, and when?" or "audit API calls" points to **AWS CloudTrail**.
- "Track configuration changes" or "check resources against rules" points to **AWS Config**.
- "Monitor performance, collect logs, alarm on a metric" points to **Amazon CloudWatch**.
- "List all users and the status of their credentials" points to the **IAM credential report**.
- CloudTrail event history keeps 90 days of management events; create a trail to keep logs longer in Amazon S3.

## Key terms

- **API call**: a request to an AWS service; every console click becomes one.
- **Trail**: a CloudTrail configuration that delivers events to an S3 bucket.
- **Config rule**: a check that evaluates whether resources have the configuration you want.
- **Metric**: a time-ordered set of measurements, such as CPU use.
- **Alarm**: a CloudWatch watch on a metric that acts when it crosses a threshold.
- **Credential report**: a downloadable list of IAM users and their credential status.
