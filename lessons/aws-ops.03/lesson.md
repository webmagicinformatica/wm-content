# Amazon CloudWatch: metrics, alarms, logs and dashboards

A workload you can't see is a workload you can't run. **Amazon CloudWatch** collects metrics and logs from AWS services and your applications, alarms when something crosses a line, and can act automatically: notify people, add capacity or recover an instance.

## Metrics

A **metric** is a time series of values, identified by a **namespace** (such as `AWS/EC2`), a name and **dimensions** (such as `InstanceId`).

- **AWS service metrics**: most services publish them automatically, at no extra charge for the basic set.
- **Custom metrics**: your application publishes its own, such as orders per minute, with `PutMetricData` or the embedded metric format in logs.
- **Resolution**: standard metrics have one-minute granularity. EC2 sends five-minute data by default (basic monitoring); **detailed monitoring** sends one-minute data. **High-resolution** custom metrics go down to one second.
- **The CloudWatch agent**: the hypervisor can't see inside the guest operating system, so **memory use and disk space use** on EC2 need the agent. It also ships log files to CloudWatch Logs.

## Alarms

An **alarm** watches one metric (or a math expression) and is in one of three states: `OK`, `ALARM` or `INSUFFICIENT_DATA`. You set the threshold, the period and how many data points must breach, for example "CPU above 70% for 3 of 3 one-minute periods".

- **Anomaly detection** learns the normal pattern of a metric, including daily and weekly cycles, and alarms when the value leaves the expected band.
- **Composite alarms** combine other alarms with `AND`, `OR` and `NOT`, so you page people only when several signals agree.

Alarm **actions**:

| Action | Example |
|---|---|
| **Amazon SNS** notification | Email or page the on-call team |
| **EC2 Auto Scaling** policy | Add instances when CPU is high |
| **EC2 action** | Stop, terminate, reboot or **recover** an instance |
| **Systems Manager** | Create an OpsItem or incident |

Target tracking scaling policies create and manage their own CloudWatch alarms for you.

## CloudWatch Logs

- Log events go into **log streams** inside **log groups** (usually one group per application or Lambda function).
- **Retention**: logs are kept indefinitely by default. Set a retention period on every group, from one day to ten years, to control cost.
- **Metric filters** turn matching log lines (for example `ERROR`) into a metric you can alarm on.
- **Logs Insights** runs interactive queries across log groups:

```
fields @timestamp, @message
| filter @message like /ERROR/
| stats count(*) as errors by bin(5m)
```

- **Subscription filters** stream log events in near real time to AWS Lambda, Amazon Kinesis Data Streams, Amazon Data Firehose or Amazon OpenSearch Service, for processing or central storage. You can also export log groups to S3.

## Dashboards and cross-account observability

- **Dashboards** show graphs and alarm states on one screen, and can mix Regions and accounts.
- **Cross-account observability** links source accounts to a **monitoring account**, which can then search and graph their metrics, logs and traces in one place.

## Deeper insight

| Feature | What it gives you |
|---|---|
| **Container Insights** | Metrics and logs for Amazon ECS and Amazon EKS clusters, services and tasks or pods |
| **Lambda Insights** | System-level metrics for Lambda functions, such as memory and cold starts |
| **Application Signals** | Application performance monitoring: service latency, errors, dependencies and service level objectives (SLOs) |
| **AWS X-Ray** | Traces of single requests across services, to find the slow or failing step |

## Choosing metrics from requirements

Start from what the business needs, then pick the metric that shows it:

| Requirement | Metric | Notes |
|---|---|---|
| Pages load quickly | Latency (for example `TargetResponseTime` on an ALB) | Use a percentile such as p99; averages hide slow requests |
| Requests succeed | Error rate (`HTTPCode_Target_5XX_Count` against request count) | Metric math can turn counts into a rate |
| Background work keeps up | SQS `ApproximateNumberOfMessagesVisible` | Scale workers on backlog per instance |
| Instance stays up | `StatusCheckFailed_System` | Alarm action: recover the instance |

## Worked example

A web shop on EC2 behind an ALB, with order processing workers reading from SQS:

1. A **target tracking** policy keeps average CPU near 50%.
2. An alarm on ALB p99 latency and an alarm on 5XX rate feed a **composite alarm** that notifies an **SNS** topic.
3. The workers scale on SQS queue depth.
4. The **CloudWatch agent** sends memory, disk and application logs; a **metric filter** counts payment errors.
5. A **dashboard** shows all of it, and log groups keep 30 days.

## Try it

1. In the CloudWatch console, open **Metrics > All metrics** and browse the `EC2` or `Lambda` namespace.
2. Choose **Alarms > Create alarm**, pick a metric and look at the **Static** and **Anomaly detection** threshold types and the action options. Cancel.
3. Open **Logs > Log groups**, choose a group and look at **Edit retention setting** and the **Metric filters** tab.
4. If you created anything, delete it.

## Exam tips

- Associate-level questions about EC2 **memory** or **disk space** metrics point to the **CloudWatch agent**.
- "Recover an instance automatically on hardware failure" points to an alarm on the system status check with the **recover** action.
- "Scale workers by backlog" points to a scaling policy on **SQS queue depth**.
- "Reduce alarm noise" points to **composite alarms**; "metric with a daily pattern" points to **anomaly detection**.
- "Send logs to another service in near real time" points to a **subscription filter**.

## Key terms

- **Metric**: a time series of values.
- **Alarm**: watches a metric and acts on a state change.
- **Log group**: a set of log streams with shared settings.
- **Metric filter**: turns log patterns into a metric.
- **Percentile (p99)**: the value 99% of requests are below.
