# Analysing and correlating logs: CloudWatch Logs Insights, Athena, OpenSearch and Managed Grafana

A GuardDuty finding says the address `203.0.113.10` probed your instances. You now have questions. Did it reach anything? Did it make AWS API calls with stolen credentials? Has it been active for weeks? The logs that answer these questions sit in different places, and AWS gives you several tools to query them. Picking the right one saves time and money.

## CloudWatch Logs Insights

**CloudWatch Logs Insights** queries data already in **CloudWatch Logs**, such as flow logs, Lambda logs and the agent's operating system logs. It uses a pipe-based query language:

- `fields` chooses fields to show;
- `filter` keeps matching events;
- `stats` counts or aggregates, with `by` for grouping;
- `sort` and `limit` order and trim the result.

It discovers fields automatically for common AWS logs, including VPC flow logs (`srcAddr`, `dstPort`, `action`) and JSON logs. Rejected flows by source and port:

```
fields @timestamp, srcAddr, dstPort
| filter action = "REJECT"
| stats count(*) as attempts by srcAddr, dstPort
| sort attempts desc
| limit 20
```

Failed SSH logins from the agent's secure log:

```
fields @timestamp, @message
| filter @message like /Failed password/
| sort @timestamp desc
```

You pay for the data each query scans. It is the fastest choice for recent data that is already in CloudWatch Logs. You can query several log groups at once and save queries for the team.

## Amazon Athena over logs in S3

**Amazon Athena** runs standard SQL directly on files in **Amazon S3**: CloudTrail logs, ALB and CloudFront access logs, VPC flow logs and Security Lake tables. There are no servers; you pay for the data scanned.

- The CloudTrail console can create an Athena table for a trail's bucket for you.
- **Partition projection** tells Athena how partitions (such as Region and date) map to S3 paths. Athena then skips folders that do not match your `WHERE` clause, without a Glue crawler or manual partition updates. That cuts both time and cost.
- Columnar, compressed formats such as Parquet scan less data than raw JSON.

```sql
SELECT eventtime, eventname, useridentity.arn, awsregion
FROM cloudtrail_logs
WHERE sourceipaddress = '203.0.113.10'
  AND timestamp >= '2026/09/01'
ORDER BY eventtime DESC;
```

Here `timestamp` is a projected partition column; the filter on it limits the scan to recent folders.

Athena is the cost-effective choice for **months or years of logs in S3**, where keeping everything in CloudWatch Logs would be expensive.

## Amazon OpenSearch Service

**Amazon OpenSearch Service** indexes logs for fast full-text search, near real-time dashboards and correlation across sources, through **OpenSearch Dashboards**. Logs reach it through Amazon Data Firehose, OpenSearch Ingestion, or a CloudWatch Logs subscription. A **Lambda function** in the pipeline can parse and enrich records, for example adding the account name or a country for each IP address, before indexing.

It suits security operations teams that search interactively all day. It costs more to run than Athena because the cluster (or serverless capacity) runs all the time, and you manage index retention.

## Amazon Managed Grafana

**Amazon Managed Grafana** is a managed Grafana workspace for **dashboards**. It connects to many data sources, including CloudWatch, OpenSearch Service and Athena, so one dashboard can show rejected flows, API errors and WAF blocks side by side. Users sign in through IAM Identity Center or a SAML identity provider. Grafana visualises; the queries still run in the underlying services.

## Choosing the tool

| Need | Choose |
|---|---|
| Recent logs already in CloudWatch Logs, quick ad hoc query | CloudWatch Logs Insights |
| Months of logs in S3, lowest cost per query | Athena, with partition projection |
| Interactive search and correlation across many sources, near real time | OpenSearch Service |
| Shared dashboards over several data sources | Managed Grafana |

## Worked example

The analyst traces `203.0.113.10`:

1. **Logs Insights** over the last 24 hours of flow logs: 400 REJECT records on ports 22 and 3389, and no ACCEPT. The probe did not get in at the network layer.
2. **Athena** over 90 days of CloudTrail in S3: three `GetCallerIdentity` calls from that address a week ago, made with an access key belonging to a CI user. That is a credential leak.
3. A **Grafana** panel puts flow log rejections and CloudTrail calls from the IP on one timeline for the incident report.

## Try it

In the console (us-east-1), open **CloudWatch > Logs > Logs Insights**, choose any log group you have (for example a Lambda log group), and run:

```
fields @timestamp, @message
| sort @timestamp desc
| limit 20
```

Change the time range and note the "records scanned" figure under the results. Nothing is created, so there is nothing to clean up.

## Exam tips

- Months of CloudTrail or ALB logs in S3, at the lowest cost: **Athena**, ideally with **partition projection**.
- A quick query over logs already in CloudWatch Logs: **Logs Insights**, not exporting to S3 first.
- Full-text search and correlation dashboards for a SOC: **OpenSearch Service**, often fed by Firehose and enriched by Lambda.
- Managed Grafana **visualises** data; it does not store logs.

## Key terms

- **Logs Insights**: the query feature of CloudWatch Logs.
- **Partition projection**: Athena computes partitions from a path pattern instead of a catalog.
- **OpenSearch Dashboards**: the search and visualisation interface of OpenSearch Service.
- **Correlation**: linking events from different sources by a shared value, such as an IP address.
