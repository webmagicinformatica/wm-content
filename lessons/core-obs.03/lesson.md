# Logs that help: structure, levels and retention

A customer says their payment failed at about ten past ten. You open the logs and find thousands of lines from that minute, each one written differently: some with the order number at the start, some at the end, some without it. Finding the one line that explains this customer's failure takes half an hour. Good logs make that search take seconds.

## Logs and events

A **log** is a timestamped record of a discrete event: something that happened at one moment. An **event** can be anything worth recording: a deploy, a user login, a failed payment, a configuration change.

Logs and metrics answer different questions:

| | Metric | Log |
|---|---|---|
| What it holds | A number over time, already aggregated | One record per event, with full detail |
| Example | 37 failed payments in the last five minutes | Payment for order 1234 failed: card declined |
| Size | Small, the same whatever the traffic | Grows with every request |
| Best for | Trends, dashboards, alerts | Explaining one specific event |

## Structured logs

A free-text log line is easy to write and hard to search:

```text
2026-03-14 10:02:17 ERROR payment failed for order 1234 (card declined)
```

A **structured log** writes the same event as key-value fields, usually JSON:

```json
{"timestamp": "2026-03-14T10:02:17.481Z", "level": "ERROR", "service": "payment", "message": "payment failed", "order_id": "1234", "reason": "card_declined", "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736"}
```

Now a log tool can filter on exact fields (`order_id = 1234`, `reason = card_declined`) instead of guessing at text patterns. You can count by `reason`, group by `service`, and every team writes the same field names. Most logging libraries can write JSON with a setting; add the fields you need as named values instead of joining them into the message.

## Log levels

Levels let you separate the important from the noisy and choose how much to keep:

- **DEBUG**: detail for developers while diagnosing, such as each step of a calculation. Usually off in production, or sampled.
- **INFO**: normal, useful events, such as "order placed" or "service started".
- **WARN**: something unexpected that the service handled, such as a retry that succeeded.
- **ERROR**: an operation failed and someone may need to act, such as a payment that could not be completed.

Keep the levels honest. If every handled retry is an ERROR, nobody looks at ERROR any more.

## Retention and cost

Logs are high volume: every request can write several lines, and you pay to send, index and store all of them. Keep what you need:

- Set a retention period per level or per source, for example a short one for DEBUG and a longer one for ERROR and audit logs.
- Sample noisy logs: keep one in a hundred DEBUG lines, but every ERROR.
- Never log secrets, passwords or full card numbers. Personal data in logs also has legal limits in many countries.

## Logs, metrics and traces together

A metrics system such as Prometheus does not store logs. Log storage is the job of tools such as Grafana Loki or Elasticsearch. When you need to alert on how often something appears in the logs, turn the pattern into a metric: count the event with a counter in your code, or use your log tool's ability to compute a rate from a log query.

To link logs with traces, put the request's **trace id** in every log line written while handling that request. Then you can open a slow trace and see exactly its log lines, or go from an error line to the full trace.

## Worked example

The structured line above can be searched precisely. In Grafana Loki, a LogQL query that finds every declined card payment looks like this:

```text
{service="payment"} | json | level="ERROR" | reason="card_declined"
```

The part in braces picks the log stream, `json` parses each line into fields, and the filters keep only matching lines. Searching for the `trace_id` value instead returns every line from that one request, across every service that logged it.

## Try it

1. Take one log line your application writes today, or the free-text line above.
2. Rewrite it as JSON with `timestamp`, `level`, `service`, `message` and at least two fields for the details.
3. Add a `trace_id` field and decide which level it belongs at.
4. Write down how long you would keep it, and why.

## Exam tips

- A log is a record of one discrete event; a metric is an aggregated number over time.
- Prometheus stores metrics only. Logs live in tools such as Loki or Elasticsearch.
- To alert on a log pattern, turn it into a metric (a counter) and alert on its rate.
- A trace id in each log line is what joins logs to traces.

## Key terms

- **Log**: a timestamped record of a discrete event.
- **Event**: anything that happened at a point in time, such as a deploy or an error.
- **Structured log**: a log written as named fields, usually JSON.
- **Log level**: how important a log line is: DEBUG, INFO, WARN or ERROR.
- **Retention**: how long logs are kept before they are deleted.
- **Sampling**: keeping only a share of noisy log lines.
