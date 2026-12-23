# Final review: monitoring, incident response and security (Domains 4 to 6)

This review covers the last three domains in one pass: monitoring and logging, incident and event response, and security and compliance. Together they are almost half of the exam. Each point below is a fact to recall at once, with the trap that catches people.

## Domain 4: Monitoring and Logging (15%)

### Metrics

- Metrics live in **namespaces** and are identified by **dimensions**; a metric with different dimensions is a different metric.
- The **CloudWatch agent** collects memory, disk and custom metrics, and logs, from EC2 and on-premises servers. *Trap: memory and disk usage are not default EC2 metrics.*
- **Alarms** have states OK, ALARM and INSUFFICIENT_DATA; set **missing data** handling (missing, notBreaching, breaching, ignore) on purpose.
- **Composite alarms** combine alarms to reduce noise; **anomaly detection** builds a band from history instead of a fixed threshold.
- **Metric streams** send metrics continuously through Firehose to S3 or partners; **Contributor Insights** finds the top contributors, such as the busiest IP addresses.

### Logs

- Set **retention** on every log group (the default is never expire) and encrypt with **KMS**.
- **Metric filters** turn matching log lines into metrics. **Subscription filters** stream log events to **Kinesis Data Streams, Amazon Data Firehose, Lambda or OpenSearch**.
- **Cross-account centralisation**: subscription filters to a destination in a central account, or CloudWatch **cross-account observability**.
- Query with **Logs Insights**; for logs in S3, use **Athena**.
- **CloudTrail**: an organization trail to a central bucket, **log file validation**, and Athena (or CloudWatch Logs Insights) for SQL queries. CloudTrail Lake closed to new customers on 31 May 2026.

## Domain 5: Incident and Event Response (14%)

### Events

- **AWS Health** events in EventBridge, with the **organizational view** across accounts.
- **CloudTrail API calls** appear in EventBridge as "AWS API Call via CloudTrail" events, for management events in that Region.
- **Dead-letter queues** for failed EventBridge targets, SQS consumers and asynchronous Lambda invocations; **SNS fan-out** to SQS queues.
- **Step Functions** for multi-step responses with retries and approvals.

### Remediation and troubleshooting

- **AWS Config automatic remediation** runs an Automation runbook on noncompliant resources; **conformance packs** bundle rules and remediations across an organization.
- **Failed deployments**: read CodeDeploy lifecycle event logs, CloudFormation stack events (the first failure is the cause), and ECS service events.
- **ECS and EKS**: tasks stopping (check the stopped reason, image pull permissions and health checks), pods pending (resources, node groups).
- **OpsCenter** OpsItems collect operational issues with related resources and runbooks; **CloudWatch investigations** suggest likely causes.
- *Trap: Incident Manager is closed to new customers; for new designs, use OpsCenter, CloudWatch and partner tools.*

## Domain 6: Security and Compliance (17%)

### Identity

- **IAM Identity Center** with **permission sets** for human access across accounts.
- **Policy evaluation**: an explicit **deny** always wins; otherwise access needs an allow, and nothing above it (SCP, RCP, permissions boundary, session policy) may block it.
- **SCPs** set the maximum for accounts; **permissions boundaries** set the maximum for a role or user; **session policies** limit a single session.
- **Cross-account roles** with trust policies and **external IDs** for third parties.
- **ABAC**: grant access by matching tags on principals and resources.
- **Secrets Manager** rotation with Lambda; *trap: Parameter Store doesn't rotate secrets by itself.*

### Security services

| Service | What it does |
|---|---|
| **Security Hub** | Central findings and security checks, with central configuration across accounts |
| **GuardDuty** | Threat detection from logs and runtime activity |
| **Inspector** | Vulnerabilities in EC2, ECR images, Lambda and code |
| **Macie** | Sensitive data in S3 |
| **Detective** | Investigation of findings and root cause |
| **IAM Access Analyzer** | External access, unused access and policy checks |
| **AWS WAF** and **Network Firewall** | Web and network filtering |
| **KMS** and **ACM** | Encryption keys and certificates |

Run them through a **delegated administrator** account for the whole organization.

### Common threats and detectors

- **Exposed access keys**: GuardDuty findings and AWS Health notices; deactivate the key and rotate.
- **Public buckets**: S3 Block Public Access, Access Analyzer, Config rules.
- **Insecure traffic**: Config rules and `aws:SecureTransport` conditions in bucket policies.
- **Drift**: CloudFormation drift detection and AWS Config.
- **Anomalous API calls**: GuardDuty, and CloudTrail Insights for unusual call volumes.

## Exam tips

- Metric filter for counting, subscription filter for streaming: the most common swap in answers.
- Explicit deny wins over every allow, wherever it is.
- "Find, evaluate and fix" usually means a detector (GuardDuty or Config), an EventBridge rule, and an automated response (Automation or Lambda).

## Key terms

- **Dimension**: a name and value pair that identifies a metric.
- **Composite alarm**: an alarm whose state depends on other alarms.
- **Permission set**: an Identity Center template of permissions for an account.
- **Delegated administrator**: a member account that runs a service for the whole organization.
