# CloudWatch dashboards, cross-account observability and Amazon SNS notifications

Your company runs production in three accounts and two Regions. During an incident, people open six browser tabs and still miss the graph that matters. Amazon CloudWatch can put all of it on one screen, and Amazon SNS can make sure the right people hear about it.

## CloudWatch dashboards

A **dashboard** is a page of **widgets**: line and number graphs of metrics, alarm status, Logs Insights results, text and links.

- Dashboards are **global**: one dashboard can show metrics from several Regions side by side.
- **Automatic dashboards** appear for many services, a quick place to start.
- A dashboard is stored as JSON, so you can create it with `put-dashboard`, CloudFormation or the CDK and keep it in version control.
- **Variables** (a drop-down at the top) let one dashboard switch between, for example, instances or environments.
- You can **share** a dashboard with people who have no AWS account: publicly, with specific email addresses, or through single sign-on.

## Cross-account observability

With **CloudWatch cross-account observability**, you choose a **monitoring account** and link **source accounts** to it (the feature is built on the Observability Access Manager, OAM). In the monitoring account you can then:

- graph and alarm on metrics from every linked account
- query logs from linked accounts with Logs Insights
- see traces and service maps across accounts

You set it up with a **sink** in the monitoring account and a **link** in each source account, and with AWS Organizations you can link every account in an organization or OU at once. A dashboard in the monitoring account becomes a single pane of glass for many accounts and Regions.

## Amazon SNS for notifications

**Amazon Simple Notification Service (Amazon SNS)** is a publish/receive messaging service. A publisher sends a message to a **topic**, and SNS delivers a copy to every **subscription**:

| Protocol | Typical use |
|---|---|
| Email, Email-JSON | People |
| SMS | Urgent pages |
| HTTPS | Webhooks, chat tools, incident tools |
| Amazon SQS | A queue that processes alerts |
| AWS Lambda | Custom handling |
| Amazon Data Firehose | Archiving |

Email and HTTPS subscriptions must be **confirmed** before they receive messages. **Subscription filter policies** let one subscription receive only some messages.

Many services publish to SNS directly: CloudWatch alarms, AWS Budgets, EC2 Auto Scaling notifications, Amazon RDS event subscriptions, AWS Backup, S3 Event Notifications and AWS CloudFormation stack events.

A common pattern is one topic per severity: critical alarms page the on-call engineer by SMS, while warnings go only to a team chat and a queue for later review. The pager then rings only when a person is needed now.

## Topic policies and encryption

A topic has an **access policy**. For a service to publish, the policy must allow its service principal (for example `s3.amazonaws.com` or `events.amazonaws.com`), ideally restricted with `aws:SourceArn` or `aws:SourceAccount`.

If the topic is encrypted with a **customer managed KMS key**, the key policy must also allow the publishing service to use the key (`kms:GenerateDataKey*` and `kms:Decrypt`). The AWS managed key for SNS cannot be used by other services to publish, so encrypted topics that receive from CloudWatch, S3 or EventBridge need a customer managed key.

## Worked example

```bash
TOPIC=$(aws sns create-topic --name ops-alerts --query TopicArn --output text)
# In the SNS console: Topics > ops-alerts > Create subscription,
# Protocol: Email, Endpoint: ops-team@example.com. Confirm from the email, then:
aws sns publish --topic-arn "$TOPIC" --subject "Test" --message "Alert path works"
```

## Troubleshooting missing notifications

1. Is the subscription **confirmed**? Pending subscriptions get nothing.
2. Does the **topic policy** allow the publishing service or account?
3. Is the topic encrypted with a key whose **policy** doesn't allow the publisher?
4. Does a **filter policy** drop the message?
5. Did the alarm actually change state? Check its history.

## Try it

1. Create the topic and email subscription above and confirm it.
2. Create a dashboard with a metric widget from your Region and another from a second Region.
3. Add an alarm status widget for an alarm that notifies the topic.
4. Clean up: delete the dashboard, the alarm and the topic.

## Exam tips

- One dashboard can show several Regions; cross-account observability adds several accounts.
- Share dashboards with people outside AWS through sharing, not by creating IAM users.
- An unconfirmed subscription, a topic policy or a KMS key policy explains most "no notification" questions.
- Encrypted topics that receive from AWS services need a customer managed key.

## Key terms

- **Monitoring account**: the account that sees metrics, logs and traces from linked source accounts.
- **SNS topic**: a channel that publishers send to and subscriptions receive from.
- **Subscription confirmation**: the step that activates an email or HTTPS subscription.
- **Topic access policy**: the resource policy that decides who can publish to a topic.
