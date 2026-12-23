# Amazon CloudWatch metrics: namespaces, dimensions, resolution, custom metrics and metric math

A web server feels slow, and someone asks you to prove it. You open Amazon CloudWatch, pick a graph, and the line looks flat. Is the server fine, or are you looking at the wrong statistic over the wrong period? Reading metrics well starts with knowing what a metric actually is.

## What a metric is

A **metric** is a time-ordered set of data points. Each data point has a timestamp, a value and a unit, such as Percent or Count. AWS services publish metrics for you: Amazon EC2 publishes `CPUUtilization`, Elastic Load Balancing publishes `RequestCount`, and so on.

Three labels identify a metric:

- **Namespace**: a container for related metrics. AWS services use names like `AWS/EC2`, `AWS/EBS` and `AWS/ApplicationELB`. Your own metrics go in a namespace you choose, such as `MyApp`. Names that start with `AWS/` are reserved.
- **Metric name**: for example `CPUUtilization`.
- **Dimensions**: name and value pairs that narrow the metric down, such as `InstanceId=i-0abc123example`. A metric with different dimensions is a different metric.

Metrics are Regional. A graph in US East (N. Virginia) does not show instances in Europe (Ireland) unless you add that Region to it.

## Statistics and periods

CloudWatch never shows you raw data points in a graph. It groups them into **periods** (for example 1 minute or 5 minutes) and applies a **statistic** to each group:

| Statistic | What it tells you | Good for |
|---|---|---|
| Average | The mean of the data points | Steady load, CPU |
| Sum | The total | Request counts, errors |
| Maximum / Minimum | The extreme value | Spikes, free space |
| SampleCount | How many data points | Checking data arrives |
| Percentiles (p90, p99) | The value below which that share of points falls | Latency |

A flat Average can hide short spikes that a Maximum or p99 would show. When a graph disagrees with what users feel, change the statistic and shorten the period before you decide anything.

### Basic and detailed monitoring on EC2

By default, EC2 sends metrics every 5 minutes (**basic monitoring**, no extra charge). **Detailed monitoring** sends them every minute, for a charge. Turn it on when you need faster alarms or Auto Scaling that reacts within a minute.

### What EC2 does not report

EC2 metrics come from the hypervisor, which cannot see inside the operating system. So there is no metric for **memory use** or **disk space use** by default. To collect those, you install the CloudWatch agent on the instance. This is one of the most common exam traps.

## Custom metrics and resolution

You can publish your own metrics with the `PutMetricData` API, the AWS CLI or an SDK. Each custom metric has a resolution:

- **Standard resolution**: one data point per minute is kept at 1-minute granularity.
- **High resolution**: data down to **1 second**, useful for very short spikes. Alarms on high-resolution metrics can use 10-second or 30-second periods.

Applications that already write structured logs can use the **embedded metric format (EMF)**: a JSON log line with a special structure that CloudWatch Logs turns into metrics automatically. This is common in AWS Lambda functions.

## Retention

CloudWatch keeps metric data for 15 months, rolling it up as it ages:

- Data points with a period under 60 seconds: 3 hours
- 1-minute data points: 15 days
- 5-minute data points: 63 days
- 1-hour data points: 15 months

So if you need second-by-second detail from last week, it is already gone. Export or record it elsewhere if you need it for longer.

## Metric math, search and anomaly detection

**Metric math** builds a new time series from existing ones. For example, an error rate from two Sum metrics: `100 * errors / requests`. You can graph the result and alarm on it.

**Search expressions** find metrics by pattern, so a graph keeps up as instances come and go, for example `SEARCH('{AWS/EC2,InstanceId} MetricName="CPUUtilization"', 'Average', 300)`.

**Anomaly detection** learns a metric's normal pattern, including daily and weekly cycles, and draws an expected band. You can alarm when the value leaves the band instead of crossing a fixed number.

## Worked example

Your team wants to track orders per minute from an application. Publish a custom metric from AWS CloudShell:

```bash
aws cloudwatch put-metric-data \
  --namespace MyApp \
  --metric-name OrdersPlaced \
  --dimensions Environment=test \
  --unit Count \
  --value 12
```

Then read it back as one-minute sums for the last hour:

```bash
aws cloudwatch get-metric-statistics \
  --namespace MyApp --metric-name OrdersPlaced \
  --dimensions Name=Environment,Value=test \
  --statistics Sum --period 60 \
  --start-time $(date -u -d '-1 hour' +%Y-%m-%dT%H:%M:%SZ) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%SZ)
```

A new metric can take a few minutes to appear in the console. Remember that `Environment=test` is part of the metric's identity: if you query without that dimension, you get nothing back.

## Try it

1. Open AWS CloudShell in your lab Region.
2. Run the `put-metric-data` command above three or four times with different values.
3. In the CloudWatch console, open **Metrics > All metrics**, choose the **MyApp** namespace and graph `OrdersPlaced`.
4. Switch the statistic between Sum and Average, and the period between 1 minute and 5 minutes, and watch the line change.
5. Clean up: nothing to delete. Custom metrics you stop publishing expire on their own after the retention periods above.

## Exam tips

- Memory and disk space use on EC2 need the CloudWatch agent; they are not default metrics.
- Basic monitoring is 5-minute data; detailed monitoring is 1-minute data for a charge.
- High-resolution custom metrics go down to 1 second; use them for very short spikes.
- A different dimension means a different metric: queries must match the dimensions exactly.
- Use Sum for counts, Average for steady load and percentiles for latency.

## Key terms

- **Namespace**: a container that groups related metrics.
- **Dimension**: a name and value pair that identifies a metric more precisely.
- **Period**: the length of time each graphed data point summarises.
- **Statistic**: how data points in a period are combined (Average, Sum, Maximum, percentile).
- **High-resolution metric**: a custom metric stored at down to 1-second granularity.
- **Metric math**: expressions that combine metrics into a new time series.
