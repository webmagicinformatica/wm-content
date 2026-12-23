# Aggregating over time: the _over_time functions and subqueries

A disk latency gauge looks calm on today's graph, but a colleague says it spiked sometime in the last hour. You don't want to scroll and squint. You want one number: the highest value in that hour. Or you want to know how often a target was up yesterday. These are questions about **time**, and PromQL answers them with the `_over_time` functions.

## Over time vs over dimensions

PromQL has two different ways to summarise data, and they are easy to mix up:

- **Aggregation over dimensions** (`sum`, `avg`, `max` with `by` or `without`) combines **many series** at one instant into fewer series.
- **Aggregation over time** (`avg_over_time`, `max_over_time` and the rest) takes a **range vector** and reduces the samples of **each series separately** to one value. The number of series stays the same.

So `max_over_time(node_load1[1h])` returns one result per series of `node_load1`: the highest value that series had in the last hour. It does not compare series with each other.

## The _over_time functions

Each function takes a range vector, such as `metric[1h]`, and returns an instant vector.

| Function | Returns, for each series |
|---|---|
| `avg_over_time` | The average of the samples in the range |
| `min_over_time`, `max_over_time` | The smallest or largest sample |
| `sum_over_time` | The sum of all sample values |
| `count_over_time` | How many samples there are |
| `last_over_time` | The most recent sample |
| `quantile_over_time(φ, ...)` | The φ quantile (0 to 1) of the samples |
| `stddev_over_time`, `stdvar_over_time` | Standard deviation or variance of the samples |
| `present_over_time` | The value 1 for any series with a sample in the range |

These functions treat every sample equally, so they suit **gauges**: temperatures, queue lengths, memory in use. For counters, use `rate` or `increase` instead, because a counter's raw values only ever go up and reset to zero on restart.

### Two useful patterns with up

The `up` metric is 1 when a scrape succeeds and 0 when it fails. That makes two simple checks possible:

- `count_over_time(up[1h])` counts the scrapes of each target in the last hour. With a 15-second scrape interval you expect about 240.
- `avg_over_time(up[1d])` gives the fraction of successful scrapes in the last day. A value of 0.99 means 99% of scrapes worked, which is a simple measure of availability.

## Combining time and dimensions

You can use both kinds of aggregation in one query. Work from the inside out:

```promql
max by (job) (max_over_time(node_load1[1h]))
```

`max_over_time` first finds each series' peak in the last hour. `max by (job)` then takes the highest of those peaks in each job. The answer is "the worst load any instance of each job had in the last hour".

## Subqueries

The `_over_time` functions need a range vector, and a plain selector like `node_load1[1h]` gives you one. But what if you want the peak of a **rate**? `rate(x[5m])` returns an instant vector, so you cannot write `max_over_time(rate(x[5m]))` and get the last hour.

A **subquery** solves this. Its syntax is `expression[range:resolution]`:

```promql
max_over_time(rate(http_requests_total[5m])[1h:1m])
```

Prometheus evaluates the inner expression, `rate(http_requests_total[5m])`, once every minute (the resolution) across the last hour (the range). The results form a range vector of 60 points per series, and `max_over_time` returns the largest one. The answer is "the highest 5-minute request rate in the last hour".

Notes on the syntax:

- The colon is what makes it a subquery. `[1h]` is a normal range selector; `[1h:1m]` is a subquery.
- The resolution is optional. `[1h:]` uses the global evaluation interval.
- The inner expression can be any query that returns an instant vector.

### Subqueries cost more

A subquery runs its inner query at every step. A one-hour range at one-minute resolution runs it 60 times, and a dashboard that refreshes runs the whole thing again each time. Use subqueries for one-off investigations. For anything you query often, a dashboard panel or an alert, write the inner expression as a **recording rule** and apply `max_over_time` to the recorded series. That is cheaper and gives the same answer.

## Worked example

```promql
# Peak load of each series in the last 30 minutes
max_over_time(node_load1[30m])

# Fraction of successful scrapes per target over a day
avg_over_time(up[1d])

# Highest 1-minute receive rate in the last 15 minutes, checked every 30s
max_over_time(rate(node_network_receive_bytes_total[1m])[15m:30s])
```

## Try it

1. Open the Query page of any Prometheus server.
2. Run `count_over_time(up[10m])` and work out your scrape interval from the result.
3. Run `avg_over_time(up[1h])` and check that healthy targets return 1.
4. Run `max_over_time(rate(prometheus_http_requests_total[5m])[30m:1m])` and compare it with `rate(prometheus_http_requests_total[5m])`.

Nothing is created, so there is nothing to clean up.

## Exam tips

- `_over_time` functions work on each series separately across time; `sum`, `avg` and `max` with `by` work across series at one instant.
- Subquery syntax is `expr[range:resolution]`; the colon makes it a subquery, and the resolution defaults to the global evaluation interval.
- Use `_over_time` on gauges; use `rate` or `increase` on counters.
- Prefer recording rules over subqueries for queries that run often.
- `avg_over_time(up[1d])` is the fraction of successful scrapes.

## Key terms

- **Range vector**: a set of series, each with the samples from a time range.
- **_over_time function**: reduces each series' samples in a range to one value.
- **Subquery**: `expr[range:resolution]`, which runs an instant query at steps to build a range vector.
- **Resolution**: the step between the evaluations of a subquery.
