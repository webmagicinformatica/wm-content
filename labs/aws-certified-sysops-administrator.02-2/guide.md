# Lab: A metric filter on log errors and a Logs Insights query

**Goal:** turn error lines in a log group into a CloudWatch metric, and search the log group with Logs Insights.

**Where and cost:** your own AWS account, us-east-1, mostly in AWS CloudShell. About 20 minutes. A few log events, one metric filter and one small query cost well under a US cent.

**Before you start:** open CloudShell in **US East (N. Virginia)**. Nothing from the previous lab is needed.

## 1. Create a log group and a stream

```bash
aws logs create-log-group --log-group-name /lab/app
aws logs put-retention-policy --log-group-name /lab/app --retention-in-days 1
aws logs create-log-stream --log-group-name /lab/app --log-stream-name web-1
```

No output means success. In the console, **CloudWatch > Logs > Log groups** now lists `/lab/app` with a retention of 1 day.

## 2. Put some log events

Timestamps are in milliseconds:

```bash
NOW=$(date +%s000)
aws logs put-log-events --log-group-name /lab/app --log-stream-name web-1 \
  --log-events \
  timestamp=$NOW,message="INFO request ok path=/" \
  timestamp=$NOW,message="ERROR payment failed order=1001" \
  timestamp=$NOW,message="INFO request ok path=/cart"
```

The output shows `nextSequenceToken` or is empty; both are fine. Open the log group in the console and check the three events are in stream `web-1`.

## 3. Create the metric filter

Console path: open `/lab/app`, then **Metric filters > Create metric filter**.

1. **Filter pattern:** `ERROR`. Choose **Next**.
2. **Filter name:** `app-errors`. **Metric namespace:** `Lab`. **Metric name:** `AppErrors`. **Metric value:** `1`. **Default value:** `0`. Choose **Next**, then **Create metric filter**.

CLI fallback:

```bash
aws logs put-metric-filter --log-group-name /lab/app \
  --filter-name app-errors --filter-pattern ERROR \
  --metric-transformations metricName=AppErrors,metricNamespace=Lab,metricValue=1,defaultValue=0
```

## 4. Send more errors and see the metric

The filter only counts events that arrive after it exists, so put a few new errors:

```bash
for i in 1 2 3; do
  aws logs put-log-events --log-group-name /lab/app --log-stream-name web-1 \
    --log-events timestamp=$(date +%s000),message="ERROR timeout calling inventory"
  sleep 2
done
```

Open **CloudWatch > Metrics > All metrics > Lab > Metrics with no dimensions > AppErrors**. Set the statistic to **Sum** and the period to **1 minute**. Data points appear after a minute or two.

## 5. Query with Logs Insights

1. Open **CloudWatch > Logs > Logs Insights**.
2. Select the log group `/lab/app` and a time range of **1 hour**.
3. Run:

```
fields @timestamp, @message
| filter @message like /ERROR/
| stats count() as errors by bin(5m)
```

The result table shows the number of ERROR lines in each 5-minute bin. Try changing the query to `| sort @timestamp desc | limit 5` after the filter line to list the latest errors.

## Check your work

- `AppErrors` in the **Lab** namespace shows data points with a Sum of at least 3.
- The Logs Insights query returns a count of ERROR lines.

## Clean up

```bash
aws logs delete-metric-filter --log-group-name /lab/app --filter-name app-errors
aws logs delete-log-group --log-group-name /lab/app
```

The `AppErrors` metric stops receiving data and expires on its own; there is nothing else to delete.
