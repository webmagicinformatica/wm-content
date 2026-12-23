# CloudWatch alarms: states, evaluation, missing data, composite alarms and actions

Your phone buzzes at night: CPU high. By the time you open a laptop the alarm is back to OK. It happens again an hour later. Either the alarm is tuned badly, or nobody decided what it should do on its own. Amazon CloudWatch alarms have a handful of settings that decide exactly this.

## How an alarm works

A **metric alarm** watches one metric (or a metric math expression) and compares it with a **threshold**. It is always in one of three **states**:

| State | Meaning |
|---|---|
| `OK` | The metric is within the threshold |
| `ALARM` | The metric has breached the threshold for long enough |
| `INSUFFICIENT_DATA` | Not enough data yet: a new alarm, a stopped instance, or missing data |

An alarm acts only when its **state changes**, not every minute it stays in ALARM.

## Evaluation: period, evaluation periods, datapoints to alarm

- **Period**: the length of each data point the alarm looks at, such as 60 or 300 seconds. High-resolution metrics allow 10 or 30 seconds.
- **Evaluation periods (N)**: how many recent periods the alarm considers.
- **Datapoints to alarm (M)**: how many of those N must breach to go to ALARM.

An "M out of N" alarm such as 3 out of 5 ignores one short spike but still catches a problem that keeps coming back. A 1 out of 1 alarm on a 1-minute period fires on every blip.

## Treating missing data

Metrics sometimes have gaps: a stopped instance, a custom metric that only reports on errors, a delay. You choose how gaps count:

- `missing` (default): gaps are ignored; if all data is missing, the state becomes INSUFFICIENT_DATA
- `notBreaching`: gaps count as good, useful for metrics that only appear when something goes wrong
- `breaching`: gaps count as bad, useful when silence itself is a problem, such as a heartbeat
- `ignore`: keep the current state

Many "false alarms" and "alarms that never clear" come down to this one setting.

## Alarm actions

Each state can have actions:

- **Amazon SNS** notifications to email, SMS, chat tools, queues or Lambda functions
- **EC2 actions** on a per-instance metric: stop, terminate, reboot or **recover** (move the instance to new hardware when a system status check fails, keeping its instance ID, private IP and EBS volumes)
- **Auto Scaling** policies
- **Systems Manager** OpsItems in OpsCenter
- Lambda functions as a direct action

Every state change is also an event in **Amazon EventBridge** (`CloudWatch Alarm State Change`). A rule can send it to targets that alarms can't call directly, such as Step Functions or a Systems Manager Automation runbook, or reshape it first.

## Composite alarms

A **composite alarm** combines other alarms with a rule using `AND`, `OR` and `NOT`, for example:

```
ALARM("HighCPU") AND ALARM("HighLatency")
```

Typical uses:

- Fire one alert when several symptoms agree, instead of five separate alerts.
- **Actions suppression**: keep child alarms quiet while a parent alarm, such as a known maintenance window or an outage of a dependency, is in ALARM.

Composite alarms send notifications and create OpsItems or incidents; they do not run EC2 or Auto Scaling actions.

## Other alarm types

- **Anomaly detection alarms** fire when a metric leaves its learned band.
- **Metric math alarms** use an expression, such as an error rate.
- **Logs** become alarms through a metric filter that turns log lines into a metric.

## Worked example

Create an alarm that recovers an instance when its system status check fails twice in a row:

```bash
aws cloudwatch put-metric-alarm \
  --alarm-name web-1-auto-recover \
  --namespace AWS/EC2 --metric-name StatusCheckFailed_System \
  --dimensions Name=InstanceId,Value=i-0123456789abcdef0 \
  --statistic Maximum --period 60 \
  --evaluation-periods 2 --datapoints-to-alarm 2 \
  --threshold 1 --comparison-operator GreaterThanOrEqualToThreshold \
  --alarm-actions arn:aws:automate:us-east-1:ec2:recover
```

## Troubleshooting

| Problem | Check |
|---|---|
| Never fires | Threshold and comparison, the statistic, the dimensions (alarm on the right instance?), the period |
| Never clears | Missing data treatment set to `breaching`, or the metric stopped reporting |
| Fires on every spike | 1 out of 1 evaluation; use M out of N or a longer period |
| No notification | Unconfirmed SNS subscription, topic policy, or KMS key on an encrypted topic |
| Stuck in INSUFFICIENT_DATA | Metric not published, wrong namespace or dimensions |

## Try it

1. Create an SNS topic and confirm an email subscription.
2. Create an alarm on a test instance's `CPUUtilization` above 50% for 1 out of 1 five-minute periods (or one-minute periods if detailed monitoring is on), notifying the topic.
3. Raise CPU on the instance and watch the alarm history.
4. Clean up: delete the alarm and the topic, and terminate the instance.

## Exam tips

- Use M out of N datapoints to stop flapping alarms; use composite alarms to cut alert noise.
- `notBreaching` suits metrics that only exist when something fails; `breaching` suits heartbeats.
- EC2 recover keeps the instance ID, private IP and EBS volumes; it needs a system status check alarm.
- Route alarm state changes through EventBridge for targets an alarm can't call directly.

## Key terms

- **Datapoints to alarm**: how many breaching periods out of the evaluation periods move an alarm to ALARM.
- **Composite alarm**: an alarm whose state comes from a rule over other alarms.
- **Actions suppression**: holding back a composite alarm's actions while a suppressor alarm is active.
- **EC2 recover action**: moves an impaired instance to new hardware, keeping its identity.
