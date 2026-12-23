# PromQL basics: instant vectors, range vectors, scalars and strings

You type `http_requests_total` into the Prometheus query page and get a neat table of numbers. You add `[5m]` and the table fills with long lists of values and timestamps. You switch to the graph, and Prometheus refuses to draw it. Nothing is broken. You have just met two of the four result types that every PromQL expression produces, and the rule about which ones can be graphed.

## The four result types

Every PromQL expression evaluates to exactly one of four types:

| Type | What it holds | Example |
|---|---|---|
| Instant vector | One sample per series, all at the same timestamp | `http_requests_total` |
| Range vector | A window of samples per series | `http_requests_total[5m]` |
| Scalar | One plain floating point number | `42`, `time()` |
| String | A plain text value; currently unused as a query result | `"hello"` |

A **vector** here simply means "a set of time series". The word in front tells you how many samples each series carries.

- An **instant vector** has one sample per series: the value at the evaluation time. Most functions and all operators work on instant vectors.
- A **range vector** has a list of samples per series, covering a time window that you write in square brackets after a selector, such as `[5m]`.
- A **scalar** has no labels at all. `time()` returns one, and so does a number you type.
- A **string** is rarely seen. Some functions take string arguments, such as the label names in `label_replace`, but a query almost never returns one.

## Instant queries and range queries

Prometheus can run an expression in two ways:

- An **instant query** evaluates the expression once, at one point in time. The Table tab of the Query page runs an instant query. Any of the four types can be the result.
- A **range query** evaluates the same expression many times, once per step between a start and an end time. The Graph tab, Grafana panels and the `/api/v1/query_range` endpoint use range queries. Each step gives one point on each line.

A range query accepts only expressions that return an **instant vector** or a **scalar**. That is the rule that stopped the graph earlier. A range vector already holds many points per series at every step, so there is no single value to draw. If you try, Prometheus returns an error saying a range vector is an invalid expression type for a range query.

## Functions turn ranges into instants

A range vector is rarely the final answer. It is the input to a function that summarises the window into one value per series:

- `rate(http_requests_total[5m])` gives the per-second rate of increase over the last five minutes.
- `avg_over_time(node_load1[10m])` gives the average of each series over ten minutes.

Both return an instant vector, so you can graph them, aggregate them with `sum` and compare them with operators. The function reference on prometheus.io lists the argument type of every function, so you can check whether it wants an instant vector or a range vector.

Two small helpers convert between the other types: `scalar(v)` turns a single-element instant vector into a scalar, and `vector(s)` turns a scalar into an instant vector with no labels.

## Durations

The time inside the brackets is a duration: a number followed by a unit.

| Unit | Meaning |
|---|---|
| `ms` | milliseconds |
| `s` | seconds |
| `m` | minutes |
| `h` | hours |
| `d` | days (24 hours) |
| `w` | weeks (7 days) |
| `y` | years (365 days) |

You can combine units, such as `1h30m`, but they must go from the longest unit to the shortest, and each unit may appear only once. A fractional value with a unit, such as `1.5h`, is not valid: write `90m` or `1h30m` instead. The same durations appear in `offset`, in subqueries and in rule settings.

## Worked example

Take a counter of HTTP requests served by a small web service with two instances.

```promql
# Instant vector: one sample per series, the latest value
http_requests_total{job="web"}

# Range vector: the last five minutes of samples per series
http_requests_total{job="web"}[5m]

# Instant vector again: one per-second rate per series
rate(http_requests_total{job="web"}[5m])
```

1. The first query returns two rows, one per instance, each with a single value such as `18234`.
2. The second returns the same two series, but each row lists every sample from the last five minutes with its timestamp. With a 15-second scrape interval that is about 20 values per series.
3. The third reduces each window to one number, such as `3.2` requests per second. This one you can graph.

## Try it

1. Open the Prometheus Query page and run `up` in the Table tab. Count the series: each has one value.
2. Run `up[1m]`. Each series now lists several values with `@` and a timestamp after each.
3. Switch to the Graph tab with `up[1m]` still in the box and read the error.
4. Run `rate(prometheus_http_requests_total[5m])` in the Graph tab. It draws, because the result is an instant vector.
5. Run `time()` in the Table tab and note that the result is a scalar with no labels.

Nothing is created, so there is nothing to clean up.

## Exam tips

- Only instant vectors and scalars can be graphed or returned by a range query; a bare range vector cannot.
- Functions such as `rate`, `increase` and the `_over_time` family take a range vector and return an instant vector.
- A selector with `[5m]` is a range vector selector; without brackets it is an instant vector selector.
- Durations combine from longest to shortest unit (`1h30m`); `1.5h` is invalid.
- A scalar has no labels; `time()` is a common source of one.

## Key terms

- **Instant vector**: a set of series with one sample each, all at the same timestamp.
- **Range vector**: a set of series with a window of samples each.
- **Scalar**: a single floating point number with no labels.
- **String**: a plain text value; currently unused as a query result.
- **Instant query**: an evaluation at one point in time.
- **Range query**: the same expression evaluated at many steps, used for graphs.
