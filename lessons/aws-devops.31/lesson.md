# Root cause analysis on AWS: Systems Manager OpsCenter, CloudWatch investigations and AWS Health

At 14:10 the checkout error-rate alarm fires. Five engineers open five different dashboards, two start restarting services, and someone asks in the chat whether AWS is having an outage. An hour later the errors stop, and nobody can say exactly why. A structured investigation avoids this: answer one question at a time, keep everything about the incident in one place, find the real cause, and make sure it cannot happen the same way again.

## First question: is it us or AWS?

Before changing anything, check **AWS Health**. The **AWS Health Dashboard** shows events that affect your account's resources (your account health) as well as the general status of AWS services. If there is an event for the service and Region involved, your response is different: follow the event's guidance, shift traffic if you can, and avoid changes that make things worse. If there is no event, the cause is most likely in your own workload or its recent changes.

## Correlating signals

The cause usually shows up where several signals meet:

- **CloudWatch alarms and metrics**: what changed first, and by how much? Error rates, latency, throttling, saturation.
- **CloudWatch Logs Insights**: the error messages behind the numbers.
- **Traces** from AWS X-Ray or OpenTelemetry (the AWS Distro for OpenTelemetry is the recommended way to instrument now, as the X-Ray SDKs and daemon reach end of support): which downstream call is slow or failing.
- **Recent changes**: deployments, configuration changes in **AWS Config**, and API calls in **AWS CloudTrail**. Most incidents start shortly after a change.

## CloudWatch investigations

**CloudWatch investigations** is an AI-assisted investigation feature in CloudWatch. You start one from an alarm, a metric or the console. It gathers related telemetry, such as metrics, logs, recent deployments, CloudTrail changes and AWS Health events, shows its findings, and suggests **hypotheses** about the root cause for you to accept or discard. It can also produce an **incident report** from the investigation. Treat its suggestions as leads to verify, not as answers.

## Systems Manager OpsCenter

**OpsCenter** is where operational issues are tracked as **OpsItems**:

- OpsItems can be created automatically from **CloudWatch alarms** or **EventBridge rules**, or by hand.
- Each OpsItem shows **related resources**, their configuration and recent events.
- You can run **Automation runbooks** from an OpsItem to diagnose or fix the issue, and the result is recorded.
- **Deduplication** stops one noisy problem from creating hundreds of OpsItems.

**AWS Systems Manager Incident Manager** closed to new customers on 7 November 2025; existing accounts can keep using it. For new setups, AWS recommends OpsCenter for tracking, plus a partner paging and on-call tool such as PagerDuty for engaging people.

## Root cause analysis methods

- **Timeline**: what happened, minute by minute, from the first signal to full recovery. Include detection and response times.
- **Five whys**: ask "why?" repeatedly until you reach a cause you can fix with a process or design change, not just "a person made a mistake".
- **Contributing factors**: most incidents have several, such as a missing test, a missing alarm and an unclear runbook.
- **Post-incident review**: Amazon's format is called a **Correction of Error (COE)**. It is blameless and ends with **action items**, each with an owner and a date.

## Turning findings into automation

An investigation is only finished when the same failure cannot happen the same way. Typical actions:

- a new or better **alarm** that would have caught it earlier;
- a **runbook** (Systems Manager Automation) for the fix, attached to the OpsItem type;
- a **test** in the pipeline, or a fault injection experiment, that proves the fix holds.

## A worked example

1. **14:10** The checkout error-rate alarm fires and an EventBridge rule creates an OpsItem.
2. **14:12** The AWS Health Dashboard shows no events for the services involved.
3. **14:15** A CloudWatch investigation links a deployment at 14:02 to a rise in DynamoDB throttling on the orders table.
4. **14:25** Logs confirm that the new version reads the table twice per request. The team rolls back, and errors stop.
5. **Five whys**: the extra read was not caught because load tests do not cover checkout, and there is no alarm on table throttling.
6. **Actions**: add a throttling alarm, add a checkout load test to the pipeline, and attach a rollback runbook to the OpsItem type.

## Try it

1. In the Systems Manager console, open **OpsCenter** and create an OpsItem by hand with a title such as `Test incident`.
2. Add a related resource, such as a test S3 bucket ARN.
3. Look at the available runbooks and the operational data fields.
4. Clean up: set the OpsItem status to **Resolved**.

## Exam tips

- "Is the problem caused by AWS?" Check **AWS Health** events for the affected resources first.
- Track operational issues with related resources and runbooks: **OpsCenter OpsItems** created from alarms or EventBridge.
- AI-assisted root cause hypotheses from metrics, logs and changes: **CloudWatch investigations**.
- Incident Manager is closed to new customers; for new setups use **OpsCenter plus a partner paging tool**.
- Prevent recurrence with **alarms, runbooks and tests**, not just a fix.

## Key terms

- **OpsItem**: an OpsCenter record of an operational issue.
- **Hypothesis**: a possible root cause suggested during an investigation.
- **Five whys**: repeatedly asking "why" to reach a fixable cause.
- **Correction of Error (COE)**: a blameless post-incident review with action items.
