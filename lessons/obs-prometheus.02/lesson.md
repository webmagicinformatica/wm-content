# The Prometheus data model: metric names, labels, samples and series

You graph "HTTP requests" and see six lines instead of one. Nothing is wrong. Prometheus stores a separate time series for every combination of labels, and your metric has six. Once you can read a series identifier, results like this stop being a surprise, and you can predict what a query will return.

## Time series, samples and labels

Everything Prometheus stores is a **time series**: a stream of values over time that belong to the same thing being measured.

A time series is identified by two things together:

- its **metric name**, such as `http_requests_total`, which says what is measured;
- its **labels**, a set of key-value pairs such as `method="GET"` and `code="200"`, which say which instance of it this is.

Each point in a series is a **sample**. A sample has:

- a **value**: a 64-bit floating-point number (float64), or, for native histograms, a whole histogram;
- a **timestamp** with millisecond precision.

Prometheus writes a series in this notation:

```text
<metric name>{<label name>="<label value>", ...}
```

For example:

```text
http_requests_total{job="api", instance="10.0.0.5:8080", method="GET", code="200"}
```

This is the same notation you type in PromQL to select the series.

## The metric name is a label

Inside Prometheus, the metric name is stored as a label called `__name__`. These two selectors mean exactly the same thing:

```promql
http_requests_total{method="GET"}
{__name__="http_requests_total", method="GET"}
```

The second form is useful when you want to match names with a pattern, such as `{__name__=~"node_cpu.*"}`, or when you count series per metric name.

## Naming rules

| Item | Traditional rule | Notes |
|---|---|---|
| Metric name | `[a-zA-Z_:][a-zA-Z0-9_:]*` | Colons are reserved for recording rule names |
| Label name | `[a-zA-Z_][a-zA-Z0-9_]*` | Names starting with `__` are reserved for internal use |
| Label value | Any Unicode text | A label with an empty value is the same as no label |

Prometheus 3 also accepts UTF-8 metric and label names, for example names with dots that come from OpenTelemetry. In PromQL you quote them inside the braces:

```promql
{"http.server.request.duration", "http.route"="/cart"}
```

Sticking to the traditional characters keeps your metrics easy to query from every tool, so prefer them for metrics you create.

Labels that begin with two underscores, such as `__address__` or `__meta_kubernetes_pod_name`, are internal. They exist during service discovery and relabeling and are removed before the series is stored, except `__name__`.

## Labels added at scrape time

When Prometheus scrapes a target, it attaches two **target labels** to every series it collects:

- `job`: the `job_name` of the scrape configuration, such as `api` or `node`;
- `instance`: the `host:port` the target was scraped from, such as `10.0.0.5:8080`.

So the application exposes `http_requests_total{method="GET", code="200"}`, and the stored series also carries `job` and `instance`. These two labels let you tell identical metrics from different machines apart.

## Any label change is a new series

The full label set, including the name, is the identity. Change one label value and you have a different series:

```text
http_requests_total{job="api", instance="10.0.0.5:8080", method="GET",  code="200"}
http_requests_total{job="api", instance="10.0.0.5:8080", method="POST", code="200"}
http_requests_total{job="api", instance="10.0.0.5:8080", method="GET",  code="500"}
```

These are three separate series, each with its own samples. On a graph they are three lines. Adding a new label to a metric also creates new series, and the old ones simply stop receiving samples.

## Worked example

A small web service runs on two instances. It counts requests by `method` (GET or POST) and `code` (200 or 500). How many series does `http_requests_total` have?

- 2 instances x 2 methods x 2 codes = **8 series**, all with `job="api"`.

If you query `http_requests_total{method="GET"}`, you get 4 of them: both instances, both codes. If you query `http_requests_total{instance="10.0.0.5:8080", method="GET", code="200"}`, you get exactly one, because you named every label.

## Try it

1. Start Prometheus: `docker run -d --name prom -p 9090:9090 prom/prometheus:v3.17.0`.
2. On the **Query** page, run `prometheus_http_requests_total` and read the labels of each result row. Note `job` and `instance`.
3. Run `{__name__="prometheus_http_requests_total"}` and check you get the same series.
4. Run `count(prometheus_http_requests_total)` to count them.
5. Clean up: `docker rm -f prom`.

## Exam tips

- A series is identified by its metric name **and** its full set of labels. Change any label value and it is a different series.
- The metric name is the label `__name__`; `x{a="b"}` and `{__name__="x", a="b"}` select the same series.
- Prometheus adds `job` and `instance` at scrape time.
- A sample is a float64 value with a millisecond timestamp. Labels starting with `__` are internal.
- Colons in metric names are reserved for recording rules.

## Key terms

- **Time series**: a stream of timestamped samples identified by a metric name and labels.
- **Sample**: one value with one timestamp.
- **Label**: a key-value pair that adds a dimension to a metric.
- **Target labels**: `job` and `instance`, added at scrape time.
- **`__name__`**: the internal label that holds the metric name.
