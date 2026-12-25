# LogQL: filters, parsers and metric queries over logs

The checkout service is returning errors, and you want to know which route is failing and how often. The logs have the answer: every request writes a JSON line with the route, the status code and the duration. **LogQL**, Loki's query language, lets you find those lines, pull out their fields, and turn them into numbers for a chart or an alert. A LogQL query is a funnel: pick the shelf, skim for a word, then read the matching pages closely.

## The shape of a query

Every log query starts with a **stream selector** in curly braces, then an optional **pipeline** of stages separated by `|`:

```logql
{service_name="checkout", environment="production"} |= "error" | json | status >= 500
```

The selector uses **labels** to choose streams: `=`, `!=`, `=~` (regex) and `!~`. At least one matcher must select something specific, so Loki doesn't scan everything.

## Line filters: fastest, so first

Line filters test the raw text of each line:

| Filter | Keeps lines that |
|---|---|
| `\|= "error"` | contain the text |
| `!= "healthz"` | do not contain the text |
| `\|~ "timeout\|refused"` | match the regular expression |
| `!~ "DEBUG\|TRACE"` | do not match it |

Line filters are the cheapest stage. Put them straight after the selector, before any parser, so fewer lines need parsing.

## Parsers: turn text into fields

- `| json` extracts the fields of a JSON line as labels (nested keys are joined with `_`).
- `| logfmt` does the same for `key=value` lines.
- `| pattern "<ip> - - <_> \"<method> <path> <_>\" <status> <_>"` matches a fixed layout, where `<_>` skips a part.
- `| regexp "(?P<status>\\d{3})"` uses named capture groups, for anything else.

## Label filters and formatting

After parsing, filter on the extracted fields:

```logql
{service_name="checkout"} | json | status >= 500 | duration_ms > 500
```

Loki compares numbers as numbers and understands durations and byte sizes (`latency > 250ms`). Two formatting stages change what you see:

- `| line_format "{{.method}} {{.route}} {{.status}}"` rewrites the displayed line with a template;
- `| label_format code=status` renames or creates labels.

## Metric queries

Wrap a log query in a range function to count or measure lines over time:

- `count_over_time({...}[5m])`: lines per stream in each 5-minute window;
- `rate({...}[5m])`: lines per second;
- `bytes_over_time({...}[5m])`: bytes logged.

Then aggregate like PromQL:

```logql
sum by (route) (rate({service_name="checkout"} |= "error" | json [5m]))
```

For numbers inside the lines, **`unwrap`** turns a field into the sample value, and functions such as `quantile_over_time` work on it:

```logql
quantile_over_time(0.95, {service_name="checkout"} | json | unwrap duration_ms [5m]) by (route)
```

That is the 95th percentile of request duration per route, computed from logs.

## Alerting and recording rules

Loki's **ruler** evaluates LogQL rules in the same format as Prometheus rule files. Alert rules send to Alertmanager; recording rules write the results as metrics, for example to Prometheus with remote write.

```yaml
groups:
  - name: checkout-logs
    rules:
      - alert: CheckoutErrorLogs
        expr: sum(rate({service_name="checkout"} |= "error" [5m])) > 1
        for: 5m
        labels:
          severity: ticket
```

Prefer metric-based alerts when a metric exists; use log alerts for things only logs show.

## Exploring in Grafana

- **Explore** with the Loki data source has a query builder and a code editor with autocomplete for labels and functions.
- **Logs Drilldown** lets you browse logs without writing queries: pick a service, see volume by level, spot common patterns and drill into fields.

## Worked example: which route is failing?

Build the query one stage at a time, running it after each step. If a stage suddenly returns nothing, you know exactly which step to fix.

1. `{service_name="checkout"}`: all checkout lines.
2. `{service_name="checkout"} |= "error"`: only lines containing "error".
3. `... | json`: the `route`, `status` and `duration_ms` fields appear as labels.
4. `... | status >= 500`: only server errors.
5. `sum by (route) (rate({service_name="checkout"} |= "error" | json | status >= 500 [5m]))`: a chart with one line per route.

The chart shows `/checkout/pay` producing almost all the errors since 10:40, which tells you where to look next.

## Try it

1. In a Grafana with a Loki data source that receives logs, open **Explore** and run `{service_name=~".+"}` for the last 15 minutes to see which services exist.
2. Pick one and add `|= "error"`, then `| json` or `| logfmt`, and look at the extracted labels.
3. Turn it into `sum by (level) (count_over_time({service_name="<your service>"}[5m]))` and switch to the graph view.
4. Open **Logs Drilldown** for the same service and compare.

Nothing to clean up: you only ran queries.

## Common mistakes

- Parsing before filtering, which makes Loki parse every line.
- Very broad selectors, such as only `environment="production"`.
- Forgetting that extracted fields are strings until compared as numbers.
- Alerting on log lines when a metric already exists.
- Running a whole complex query at once and not knowing which stage removed every line. Build it one stage at a time.

## Key terms

- **Stream selector**: label matchers in curly braces.
- **Line filter**: `|=`, `!=`, `|~`, `!~` on raw text.
- **Parser**: `json`, `logfmt`, `pattern` or `regexp`, which extract fields.
- **Metric query**: a range function such as `rate` or `count_over_time` over logs.
- **unwrap**: uses a numeric field as the sample value.
