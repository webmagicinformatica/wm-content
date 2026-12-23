# CloudWatch Logs for security: the agent, log groups, a central logging account and subscriptions

A web server shows a spike of failed SSH logins at 3 a.m. CloudTrail is silent, because nobody called an AWS API. The evidence is in `/var/log/secure` on the instance, and if the instance is terminated, that evidence is gone. Amazon CloudWatch Logs is where you collect operating system and application logs so they survive the instance and reach the people who watch for threats.

## The unified CloudWatch agent

The **CloudWatch agent** runs on EC2 instances and on on-premises servers (Linux and Windows). It reads log files and Windows event logs and sends them to CloudWatch Logs. It can also send system metrics such as memory and disk use.

- **Configuration file.** A JSON file lists which files to collect and where to send them: the file path, the log group name and the log stream name (often the instance ID). The setup wizard can build one for you, and you can store it in **Systems Manager Parameter Store** so every server uses the same version.
- **Permissions.** On EC2, attach an instance profile role with the AWS managed policy **CloudWatchAgentServerPolicy**. Never put access keys on an instance. On-premises servers need credentials for an IAM identity that has the same permissions; check the current documentation for the recommended setup.
- **Deployment at scale.** Use **Systems Manager**: Run Command with the `AWS-ConfigureAWSPackage` document installs the `AmazonCloudWatchAgent` package on many instances, and the agent then loads its configuration from Parameter Store. State Manager can keep it installed on new instances.

A minimal agent configuration that ships the Linux security log:

```json
{
  "logs": {
    "logs_collected": {
      "files": {
        "collect_list": [
          {
            "file_path": "/var/log/secure",
            "log_group_name": "/ec2/linux/secure",
            "log_stream_name": "{instance_id}",
            "retention_in_days": 90
          }
        ]
      }
    }
  }
}
```

## Log groups, retention and encryption

Logs are stored as **log events** in **log streams**, grouped into **log groups**. Security settings live on the log group:

- **Retention.** By default a log group keeps data forever. Set a retention period (from one day up to many years) that matches your policy. Long retention costs money; short retention may lose evidence.
- **Encryption.** CloudWatch Logs always encrypts data at rest. To control who can decrypt it, associate a **customer managed KMS key** with the log group. The key policy must allow the CloudWatch Logs service principal for your Region (`logs.us-east-1.amazonaws.com`) to use the key. If the key is disabled, the log group's data cannot be read or written.
- **Access.** IAM policies on `logs:` actions control who can read log groups. Restrict access to security log groups as tightly as the logs themselves.

## A central logging account

In a multi-account organization, security teams want logs from every account in one place that workload owners cannot change. Two approaches:

1. **Cross-account subscriptions (copy the data).** In the central account you create a **destination**, which points to an Amazon Kinesis Data Streams stream or an Amazon Data Firehose stream, with a destination policy that names the source accounts or the organization. In each source account, a **subscription filter** on the log group sends matching events to the destination ARN. You can also set an account-level subscription filter policy so new log groups are covered.
2. **CloudWatch cross-account observability (view in place).** You link source accounts to a **monitoring account**. Analysts in the monitoring account can search and query logs, metrics and traces from the linked accounts without copying them.

The first gives you an independent copy that survives if a source account is compromised. The second is simpler for day-to-day operations.

## Subscription filters

A **subscription filter** streams log events in near real time to:

- **Amazon Kinesis Data Streams** or a cross-account destination;
- **Amazon Data Firehose** (formerly Kinesis Data Firehose), for delivery to S3, Amazon OpenSearch Service or a third-party SIEM;
- **AWS Lambda**, for custom processing or alerts;
- **Amazon OpenSearch Service**, set up from the console.

The filter pattern decides which events go; an empty pattern sends everything. A log group supports only a small number of subscription filters, so check the current quota.

## Metric filters and alarms

A **metric filter** turns matching log events into a CloudWatch metric. For example, the pattern `"Failed password"` on the secure log counts failed SSH logins. A **CloudWatch alarm** on that metric can notify an Amazon SNS topic when the count passes a threshold in five minutes.

## Worked example

A company runs 200 Linux instances across eight accounts. They store one agent configuration in Parameter Store and install the agent with Systems Manager. Every instance's `/var/log/secure` goes to the `/ec2/linux/secure` log group with 90-day retention and a KMS key. A subscription filter sends the group to a destination in the security account, where Firehose writes it to S3 and the SIEM. A metric filter on `Failed password` raises an alarm when more than 50 failures happen in five minutes.

## Try it

In CloudShell (us-east-1):

1. Create a log group with one-day retention:

```bash
aws logs create-log-group --log-group-name /lab/secure-demo
aws logs put-retention-policy --log-group-name /lab/secure-demo --retention-in-days 1
```

2. Add a metric filter that counts failed passwords:

```bash
aws logs put-metric-filter --log-group-name /lab/secure-demo \
  --filter-name failed-ssh --filter-pattern '"Failed password"' \
  --metric-transformations metricName=FailedSSH,metricNamespace=Lab,metricValue=1
```

3. Check it with `aws logs describe-metric-filters --log-group-name /lab/secure-demo`.
4. Clean up: `aws logs delete-log-group --log-group-name /lab/secure-demo` (this also deletes the metric filter).

## Exam tips

- Logs missing from an instance? Check the **instance profile** (CloudWatchAgentServerPolicy) and the agent configuration before anything else.
- "Deploy the agent to hundreds of instances with the least effort" points to **Systems Manager** with the configuration in **Parameter Store**.
- A log group with a **KMS key** needs a key policy that allows the CloudWatch Logs service principal.
- Centralising logs from many accounts in near real time: **cross-account subscription** to a destination backed by Kinesis Data Streams or Firehose.
- Alerting on a log pattern: **metric filter plus alarm**, not a subscription.

## Key terms

- **Log group / log stream**: a container with shared settings / the sequence of events from one source.
- **CloudWatch agent**: software that ships log files and metrics from servers.
- **Subscription filter**: streams matching log events to another service.
- **Destination**: a cross-account target in the receiving account.
- **Metric filter**: turns log patterns into metrics you can alarm on.
