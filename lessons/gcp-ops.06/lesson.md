# Cloud Monitoring metrics: custom, log-based and Managed Service for Prometheus

Your checkout service logs every failed payment, a Kubernetes cluster runs a Prometheus exporter, and some services report their own business numbers. You want all of it on one chart, with alerts. Cloud Monitoring can hold every one of these signals, as long as you know which kind of metric to create.

## What a metric is made of

Every point in Cloud Monitoring belongs to a **time series**, and a time series is described by three things:

- **Metric type**: what is measured, for example `run.googleapis.com/request_count`.
- **Monitored resource**: where it was measured, for example `cloud_run_revision`, with resource labels such as `service_name` and `revision_name`.
- **Metric labels**: extra dimensions, for example `response_code_class`.

Each metric also has a **kind** (gauge for a value at a moment, delta for a change over an interval, cumulative for a running total) and a **value type** (integer, double, boolean or distribution). A **distribution** holds a histogram of values, which is how latency is stored so you can chart percentiles.

**System metrics** come from Google Cloud services automatically: Cloud Run requests and latency, Compute Engine CPU, Cloud SQL connections, load balancer traffic. You don't install anything, and most Google Cloud system metrics have no charge.

## Custom metrics from your code

When you need a number only your application knows, such as orders placed or items in a queue, you write a custom metric:

- **OpenTelemetry**: instrument the code with the OpenTelemetry SDK and send metrics to Cloud Monitoring through a Google Cloud exporter or an OpenTelemetry Collector. This is the portable choice.
- **Cloud Monitoring API**: write time series directly to `custom.googleapis.com/...` metric types with the client libraries.

Custom metrics are chargeable by the volume you send, so check the current pricing page.

**Cardinality** is the number of distinct time series a metric creates. Every unique combination of label values is a new series. A label for `region` with five values is fine. A label for `user_id` or `request_id` creates a series per user or request, which is slow to query, expensive, and runs into Cloud Monitoring's limits on labels and time series. Keep label values to small, known sets, and check the current quotas page for the limits.

## Log-based metrics

A **log-based metric** turns matching log entries into a metric, without changing any code. You give it a Logging query filter. There are two kinds:

| | Counter | Distribution |
|---|---|---|
| What it records | how many entries match | a number taken from each matching entry |
| Example | failed payments per minute | latency in milliseconds written in the log |
| Needs | a filter | a filter and a **value extractor** |

Both kinds can have **labels**, filled by a **label extractor**: a field such as `resource.labels.revision_name`, or a regular expression over a field. User-defined log-based metrics appear as `logging.googleapis.com/user/<name>`. They count only entries that arrive after you create them; they don't fill in history.

```bash
gcloud logging metrics create payment_failures \
  --description="Failed payments" \
  --log-filter='resource.type="cloud_run_revision" AND jsonPayload.event="payment_failed"'
```

For a distribution metric or labels, create the metric in the console (**Logging > Log-based Metrics > Create metric**) or pass a full definition with `--config-from-file`.

## Google Cloud Managed Service for Prometheus

**Managed Service for Prometheus** stores Prometheus metrics in the same backend as Cloud Monitoring, so you keep Prometheus exporters and PromQL without running Prometheus storage yourself.

- **Managed collection** on GKE: Google runs the collectors. It is turned on by default for recent GKE clusters; check the documentation for your version. You tell it what to scrape with a `PodMonitoring` resource.
- **Self-deployed collection**: you run Google's drop-in Prometheus binary, which suits clusters outside Google Cloud and hybrid or multicloud setups.
- **Other sources**: the Ops Agent on Compute Engine and the OpenTelemetry Collector can also send Prometheus metrics.

```yaml
apiVersion: monitoring.googleapis.com/v1
kind: PodMonitoring
metadata:
  name: web-app
  namespace: default
spec:
  selector:
    matchLabels:
      app: web-app
  endpoints:
  - port: metrics
    interval: 30s
```

Every pod labelled `app: web-app` is scraped on its `metrics` port every 30 seconds. You then query the data with **PromQL** in Cloud Monitoring, or from Grafana.

## Networking and service mesh metrics

- **Load balancers** report request counts, latencies and backend errors as system metrics.
- **Cloud NAT, Cloud VPN and Cloud Interconnect** report traffic, drops and tunnel or link state.
- **Network Intelligence Center** adds views such as the Performance Dashboard for latency and packet loss between regions.
- **Cloud Service Mesh** reports per-service request counts, error rates and latency between services, without code changes, and you can define SLOs on them.

VPC Flow Logs are logs, not metrics; you can build log-based metrics from them when you need a number.

## Worked example: one log line becomes a chart

A Cloud Run service writes a request log entry for every request, with `httpRequest.status`. You create a counter log-based metric `server_errors` with the filter `resource.type="cloud_run_revision" AND httpRequest.status>=500` and a label `revision` extracted from `resource.labels.revision_name`. Each new 500 response adds one to the count. In Metrics Explorer, you chart `logging/user/server_errors` grouped by `revision`, and a bad new revision stands out at once.

## Try it

This uses Cloud Shell in any project where you can create log-based metrics, and costs nothing at this volume.

1. Create a counter metric on a test log:

```bash
gcloud logging metrics create demo_errors \
  --description="Demo error count" \
  --log-filter='logName:"logs/demo-app" AND severity>=ERROR'
```

2. Write a few matching entries:

```bash
for i in 1 2 3; do gcloud logging write demo-app "payment failed" --severity=ERROR; done
```

3. Wait two or three minutes. Open **Monitoring > Metrics explorer**, search for `demo_errors` and chart it.
4. Clean up:

```bash
gcloud logging metrics delete demo_errors --quiet
```

## Exam tips

- A count of matching log entries is a **counter** log-based metric; a number pulled out of each entry needs a **distribution** with a value extractor.
- Log-based metrics only count entries from the moment they exist. To analyse past logs, query the logs instead.
- When a scenario has existing Prometheus exporters and PromQL dashboards on GKE, the low-effort answer is **Managed Service for Prometheus** with managed collection.
- High-cardinality labels such as user IDs are a cost and performance problem; put such details in logs or traces instead.
- For Prometheus metrics from clusters outside Google Cloud, think **self-deployed collection**.

## Key terms

- **Time series**: the points for one metric type, one resource and one set of label values.
- **Cardinality**: how many distinct time series a metric produces.
- **Log-based metric**: a metric built from Logging entries that match a filter.
- **Label extractor**: the rule that fills a metric label from a log field.
- **Managed Service for Prometheus**: Google Cloud's managed storage and collection for Prometheus metrics, queried with PromQL.
- **PodMonitoring**: the Kubernetes resource that tells managed collection which pods to scrape.
