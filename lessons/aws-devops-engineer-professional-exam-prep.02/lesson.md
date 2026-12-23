# Picking the right AWS service: the DOP-C02 service-matching drill

Many questions on this exam come down to one decision: which AWS service or feature does this scenario need? The wrong answers are usually real services that do something close, but not quite right. This drill pairs common scenarios with the service the exam expects, and names the distractor next to it.

## Pipelines and builds

| Scenario | Answer | Common distractor |
|---|---|---|
| Run a pipeline only for changes to one folder or branch pattern | **CodePipeline V2** triggers with file path and branch filters | A Lambda function that filters webhooks |
| Connect to GitHub, GitLab or Bitbucket | **AWS CodeConnections** (formerly CodeStar Connections) | Personal access tokens in plain text |
| Deploy artifacts to another account | A **customer managed KMS key** shared with the other account, plus a cross-account role | The default AWS managed S3 key (can't be shared) |
| Build without a pipeline, on each push | **CodeBuild webhooks** | A full pipeline for a single build |

## Deployments

| Scenario | Answer | Distractor |
|---|---|---|
| Shift Lambda traffic 10% then 100% with automatic rollback on alarms | **CodeDeploy** with a canary configuration and **CloudWatch alarms** | Weighted Route 53 records |
| Blue/green or canary for ECS services | **ECS native blue/green, linear or canary deployments** (or CodeDeploy) | Rebuilding the cluster |
| Replace every EC2 instance with a new AMI safely | **Auto Scaling instance refresh** (with checkpoints) or Beanstalk **immutable** | Rebooting instances in place |
| Stop a failing ECS rolling deployment automatically | **Deployment circuit breaker** with rollback | A manual alarm check |

## Infrastructure as code and configuration

| Scenario | Answer | Distractor |
|---|---|---|
| Install packages on an instance when the stack launches, and signal success | **cfn-init** and **cfn-signal** with a **CreationPolicy** | User data without signalling |
| Run logic CloudFormation can't do (call an API, look up a value) | A **custom resource** backed by Lambda | A macro (it changes templates, not resources) |
| Deploy one template to many accounts and Regions | **StackSets** (service-managed, automatic deployment) | One pipeline per account |
| Let teams launch approved stacks without broad IAM rights | **Service Catalog** with a **launch constraint** | Granting AdministratorAccess |
| Keep a server setting applied | **State Manager** | AWS Config (it evaluates, doesn't configure) |
| Turn a feature on without redeploying | **AppConfig** | Parameter Store polled by hand |

Answers that suggest **AWS OpsWorks** are out of date: it ended in May 2024.

## Resilience

| Scenario | Answer | Distractor |
|---|---|---|
| Survive an Availability Zone failure | **Multi-AZ** (Auto Scaling across AZs, RDS Multi-AZ) | A second Region |
| Multi-Region writes with low latency | **DynamoDB global tables** | Aurora Global Database (one writer Region) |
| Regional read replicas with fast cross-Region failover for SQL | **Aurora Global Database** | RDS snapshots copied nightly |
| Lowest cost DR, hours of RTO acceptable | **Backup and restore** | Warm standby |
| Minutes of RTO, smaller copy always running | **Warm standby** | Pilot light (needs scaling up first) |
| Controlled Region failover with readiness checks | **Application Recovery Controller** | Manual DNS edits |
| Replicate on-premises or EC2 servers for DR | **Elastic Disaster Recovery** | Copying AMIs by hand |

## Monitoring and logs

| Scenario | Answer | Distractor |
|---|---|---|
| Count error lines in a log as a metric | **Metric filter** | A subscription filter |
| Stream log events to Kinesis, Firehose, Lambda or OpenSearch | **Subscription filter** | Exporting to S3 every hour |
| Send all metrics to a partner tool continuously | **Metric streams** through Firehose | GetMetricData polling |
| Alarm on unusual values without a fixed threshold | **Anomaly detection** | A static alarm |
| Ad hoc log queries | **Logs Insights**; Athena for logs in S3 | Downloading logs |
| Trace requests across services | **X-Ray** or **OpenTelemetry** with CloudWatch Application Signals | Log searches by hand |

## Events and response

| Scenario | Answer | Distractor |
|---|---|---|
| React to API calls or service events | **EventBridge** rule | Polling CloudTrail |
| Fan out one message to many subscribers | **SNS** (often with SQS queues) | One SQS queue |
| Buffer work and retry, with a dead-letter queue | **SQS** | SNS alone |
| Ordered, replayable streams at high volume | **Kinesis Data Streams** | SNS |
| Fix noncompliant resources automatically | **AWS Config remediation** with an Automation runbook | A nightly script |
| Track and work operational issues | **OpsCenter** OpsItems | Email threads |

## Security

| Scenario | Answer | Distractor |
|---|---|---|
| Maximum permissions for every account in an OU | **SCP** | IAM policies in each account |
| Let developers create roles without escalating privileges | **Permissions boundary** | An SCP (applies to the whole account) |
| One view of findings and security checks | **Security Hub** | Reading each service separately |
| Threat detection from logs | **GuardDuty** | Inspector (vulnerabilities, not threats) |
| Software vulnerabilities in EC2, ECR images, Lambda and code | **Inspector** | GuardDuty |
| Sensitive data in S3 | **Macie** | Inspector |
| Investigate a finding's root cause | **Detective** | CloudTrail by hand |
| Find resources shared outside the account and unused access | **IAM Access Analyzer** | Trusted Advisor |

## Reading the constraint words

- **Least operational overhead**: managed service or built-in feature over custom code.
- **Most cost-effective**: no unused standby capacity; pay per use.
- **Minimal downtime**: blue/green, canary or multi-site rather than in-place.
- **Fewest changes**: the option that fits the current setup.

## Exam tips

- When two answers both work, compare them on the constraint words, not on which service you know better.
- A service that "evaluates" (AWS Config, Inspector, Access Analyzer) doesn't fix anything by itself.
- Watch for legacy services (OpsWorks, CodeGuru Security, Incident Manager for new customers) in answers.

## Key terms

- **Distractor**: a wrong answer that sounds right because it names a related service.
- **Constraint words**: phrases in the question that decide between workable answers.
- **Evaluate vs enforce**: checking a resource against a rule, compared with preventing or fixing it.
