# Correlating signals: exemplars, trace IDs in logs and trace-to-logs links

The latency panel spikes at 10:42. You copy the time, open the trace search, guess a service and a duration, find a trace that looks right, copy its id, open the logs, paste it, fix the time range and finally read the error. It works, but it takes ten minutes during an incident. With the signals linked, the same path is three clicks: spike, trace, logs. Exemplars and trace ids are the cross-references of a well-made encyclopedia: every entry tells you where to read more.

## The goal

Start at a **metric spike**, jump to an **example trace** from that moment, then to **that request's logs**, without copying ids or time ranges. Three pieces make it work: exemplars on metrics, trace ids in logs, and links configured in Grafana's data sources.

## Exemplars: from a metric to a trace

An **exemplar** is a sample of one real request attached to a metric value: a trace id (and optionally a span id) with its value and timestamp. A histogram bucket that counts slow requests can carry the trace id of one of them.

To get exemplars into Prometheus:

- the application records them: Prometheus client libraries and the OpenTelemetry SDK can attach the current trace id when they record a histogram or counter value;
- the scrape uses the **OpenMetrics** format, which carries exemplars (or the data arrives over OTLP);
- Prometheus stores them only with **exemplar storage** turned on: `--enable-feature=exemplar-storage`.

In Grafana, a time series panel with exemplars turned on in the query options draws them as **dots** on the graph. Hover over a dot to see its trace id and value; click to open the trace in Tempo.

## Trace ids in logs: from a trace to its logs

With OpenTelemetry's **logging bridge**, every log record written inside a span carries `trace_id` and `span_id`. If you log JSON yourself, add the current ids as fields.

In Loki, the trace id belongs in **structured metadata** (or in the line), **not** in a label: every request has a new trace id, so a label would create a new stream per request. OTLP logs sent to Loki put `trace_id` in structured metadata automatically.

## Configuring the links in Grafana

| Data source | Setting | What it gives you |
|---|---|---|
| Prometheus | **Exemplars**: internal link to the Tempo data source, label `trace_id` | Exemplar dots that open the trace |
| Tempo | **Trace to logs**: the Loki data source, tag mapping (for example `service.name` to `service_name`), filter by trace id | A **Logs for this span** button in the trace view |
| Tempo | **Trace to metrics**: the Prometheus data source and queries | Links from a span to its service's metrics |
| Loki | **Derived fields**: match `trace_id` (from structured metadata or a regex on the line) and link to Tempo | A link next to each log line that opens its trace |
| Tempo | **Service graph**: the Prometheus data source with span metrics | A map of which services call which |

The service graph and span-metric panels come from span metrics, produced by Tempo's metrics-generator or the Collector's `spanmetrics` connector.

## Consistent resource attributes

Links work by matching values across signals. Use the same `service.name` and `deployment.environment.name` on metrics, logs and traces, ideally from the same OpenTelemetry resource. If traces say `checkout` and log labels say `checkout-svc`, "Logs for this span" finds nothing.

## The investigation loop

1. A latency or error panel shows a spike.
2. Click an **exemplar** dot at the spike: the trace opens in Tempo.
3. Read the waterfall: find the span where time or the error starts.
4. Click **Logs for this span**: Loki opens with that trace's lines, in the right time range.
5. Read the error message; go back to metrics to see how widespread it is.

## When links come up empty

- **Time range**: the logs query uses a window around the span; clock skew or a narrow window can miss lines.
- **Label names**: the tag mapping must match real Loki labels (`service_name`, not `service.name`).
- **Sampling**: an exemplar can point to a trace that tail sampling dropped. Prefer exemplars from traces you keep, or accept that a few will lead nowhere.
- **Missing ids**: logs written outside a span have no trace id.

## Worked example: a slow checkout

1. The `http_server_request_duration_seconds` panel for `checkout` jumps at 10:42, with an exemplar dot near the top.
2. Clicking it opens trace `4bf9...4736`. The waterfall shows `reserve stock` in the inventory service taking 2.8 seconds.
3. **Logs for this span** opens `{service_name="inventory"}` filtered to that trace id: "connection pool exhausted, waited 2.7s".
4. Back in metrics, the inventory pool-usage panel confirms it. Three clicks from symptom to cause.

## Try it

1. In a Grafana you can edit, open **Connections > Data sources**, then your Tempo data source, and find the **Trace to logs** section.
2. Open your Prometheus data source and find the **Exemplars** section.
3. Open your Loki data source and find **Derived fields**.
4. Note which links are already configured, and which labels they map.

Nothing to clean up unless you saved changes you don't want to keep.

## Common mistakes

- Putting `trace_id` in a Loki label.
- Forgetting `--enable-feature=exemplar-storage`, so exemplars are dropped.
- Different service names in different signals.
- Expecting every exemplar to lead to a stored trace when sampling is on.

## Key terms

- **Exemplar**: a trace id attached to a metric sample.
- **Derived field**: a Loki data source rule that turns a value into a link.
- **Trace to logs**: Tempo data source setting that links spans to Loki.
- **Service graph**: a map of service calls built from span metrics.
- **Correlation**: moving between signals for the same request.
