# Storing and analysing logs: KMS encryption, retention, S3 lifecycle, Athena and Amazon Quick Sight

An auditor asks three questions about your application logs: who can read them, how long do you keep them, and can anyone change them after they are written? Meanwhile, the finance team notices that CloudWatch Logs storage keeps growing, because every log group was created with the default setting of never expiring. Logs need a life plan: encrypted when written, kept as long as they are useful, moved to cheaper storage, protected from tampering, and still easy to query.

## Encrypting log groups with your own key

CloudWatch Logs always encrypts log data at rest. To control the key yourself, for audit or to be able to revoke access, associate a **customer managed AWS KMS key** with the log group:

```bash
aws logs associate-kms-key \
  --log-group-name /app/payments \
  --kms-key-id arn:aws:kms:us-east-1:111122223333:key/1234abcd-12ab-34cd-56ef-1234567890ab
```

The **key policy** must allow the CloudWatch Logs service principal for the Region (`logs.us-east-1.amazonaws.com`) to use the key for encryption and decryption, ideally with a condition on the encryption context so it can only be used for your log groups. If the key policy is missing that statement, the association fails; if the key is disabled later, the log data cannot be read.

## Retention and log classes

- New log groups keep data **forever** unless you set a **retention period**. Set one on every log group, for example 30 days for debug logs and longer for audit logs.
- The **Infrequent Access** log class costs less to ingest and suits logs you rarely query. It supports fewer features than the Standard class, so check the current documentation before choosing it.

## Long-term storage in S3

For years of retention at low cost, move logs to Amazon S3:

- **Export tasks** copy a log group's data for a time range to S3 in a batch. They are not real time.
- **Subscription filters with Amazon Data Firehose** stream logs to S3 continuously.

In S3, use **lifecycle rules** to move older objects to S3 Glacier storage classes and to delete them at the end of the retention period. For tamper-proof retention, turn on **S3 Object Lock** in compliance mode: nobody, including the root user, can delete or overwrite locked objects until the retention date passes.

## Who can read logs

- **IAM permissions** such as `logs:GetLogEvents`, `logs:FilterLogEvents` and `logs:StartQuery`, scoped to log group ARNs.
- **Resource policies** on CloudWatch Logs that let other services, such as Route 53 or EventBridge, write to log groups.
- **Data protection policies** on a log group find sensitive data, such as email addresses or card numbers, and **mask** it. Only principals with the `logs:Unmask` permission can see the original values.
- For logs in S3: bucket policies, KMS key policies and S3 Block Public Access.

## Querying logs

**CloudWatch Logs Insights** runs interactive queries over one or more log groups. Save queries you use often so the team can reuse them:

```
fields @timestamp, @message
| filter @message like /ERROR/
| stats count(*) by bin(5m)
```

Metric filters and subscription filters use the simpler **filter pattern syntax**: terms such as `ERROR`, JSON patterns such as `{ $.status = 500 }`, or space-delimited patterns for fixed-format lines.

**Amazon Athena** queries logs stored in S3 with SQL. Create tables for CloudTrail, ALB and VPC Flow Logs, and **partition** them, usually by date, so a query reads only the days it needs. **Partition projection** calculates partitions from a pattern in the table definition, so you do not have to add new partitions every day.

## Dashboards

- **CloudWatch dashboards** show operational metrics, alarms and Logs Insights results for the people running the system.
- **Amazon Quick Sight** (formerly Amazon QuickSight, now part of Amazon Quick Suite) builds business-style visualizations and reports over Athena queries, for trends over months.

## A worked example

Payment logs are written to `/app/payments`, encrypted with a customer managed key and a 30-day retention. A subscription filter sends them through Firehose to an S3 bucket with Object Lock. A lifecycle rule moves objects to S3 Glacier Flexible Retrieval after 90 days and deletes them after seven years. An Athena table with partition projection on date lets the security team query any day, and a Quick Sight dashboard over Athena shows monthly trends.

## Try it

1. Create a log group named `/lab/retention` in the CloudWatch console.
2. Choose **Actions > Edit retention setting** and set it to 7 days.
3. Run a Logs Insights query against it (it may return no results until you add events).
4. Clean up: delete the log group.

## Exam tips

- Encrypting a log group with your own key fails until the **key policy allows the CloudWatch Logs service principal**.
- Logs growing forever: set a **retention period**; long-term and cheap: export or stream to **S3 with lifecycle to Glacier**.
- Logs that must not be altered or deleted: **S3 Object Lock** in compliance mode.
- Hide personal data in logs: a CloudWatch Logs **data protection policy**.
- Fast, cheap Athena queries over years of logs: **partitioning** and **partition projection**.

## Key terms

- **Retention period**: how long CloudWatch Logs keeps a log group's events.
- **Data protection policy**: a log group policy that masks sensitive data.
- **Object Lock**: an S3 feature that blocks deletion or overwriting for a set time.
- **Partition projection**: Athena calculating partitions from a pattern instead of a catalog.
