# PromQL exam drill: read a query, predict the result

PromQL is the largest domain of the Prometheus Certified Associate exam, and most of its questions look the same: a query you have never seen, and four possible results or four possible fixes. You don't have time to puzzle over each one. What helps is a fixed way to read any query, plus a list of the mistakes examiners like to hide in the options.

## A method for any query

Read a query **from the inside out**, in this order:

1. **Selectors**: which metric, which label matchers. Remember that regex matchers are fully anchored.
2. **Range**: is there a `[5m]`? Then it is a range vector, which only a function can consume. `[5m:1m]` is a subquery: a 5-minute range evaluated every minute.
3. **Functions, innermost first**: `rate()` and `increase()` need counters; `deriv()`, `delta()` and `predict_linear()` are for gauges.
4. **Aggregation**: `sum`, `avg`, `max` and friends, with `by` or `without`.
5. **Operators**: arithmetic, comparisons, `and` / `or` / `unless`, and the `bool` modifier.

At each step, write down the **result type** (instant vector, range vector, scalar) and the **labels** that survive.

## Predicting the labels of the result

| Part of the query | What happens to labels |
|---|---|
| Plain selector | All labels, including `__name__` (the metric name) |
| `rate()`, `deriv()`, most functions | Labels kept, metric name dropped |
| `sum by (job)` | Only `job` is kept |
| `sum without (instance)` | Every label except `instance` (and the metric name) is kept |
| Arithmetic, or comparison with `bool` | Metric name dropped |
| Comparison without `bool` (a filter) | Series that pass keep all labels and their original value |

Worked example:

```promql
sum by (job) (rate(http_requests_total{code=~"5.."}[5m])) > 1
```

Selector: series of `http_requests_total` with a three-character code starting with 5. Range `[5m]`: a range vector. `rate()`: an instant vector of per-second rates, no metric name. `sum by (job)`: one series per job, only the `job` label. `> 1`: a filter, so the result holds only the jobs with more than one 5xx error per second, each with its rate as the value. If no job is above 1, the result is empty, not zero.

## Eight drills

Each drill is a query with a mistake. Predict the result, then find the fix.

| # | Query | What goes wrong | Fix |
|---|---|---|---|
| 1 | `rate(node_memory_MemAvailable_bytes[5m])` | `rate()` on a gauge: every drop in memory is treated as a counter reset | `deriv(node_memory_MemAvailable_bytes[5m])` or `delta(...[1h])` |
| 2 | `rate(sum(http_requests_total)[5m:])` | Sum before rate: one instance restarting looks like a reset of the whole total | `sum(rate(http_requests_total[5m]))` |
| 3 | `histogram_quantile(0.95, sum by (job) (rate(x_bucket[5m])))` | `le` was aggregated away: the result is empty | `sum by (le, job)` |
| 4 | Alert: `irate(errors_total[5m]) > 10` | `irate()` uses only the last two samples, so the alert flaps | `rate(errors_total[5m]) > 10` |
| 5 | `http_requests_total{path=~"api"}` | Regex is fully anchored: matches only the exact path `api` | `path=~"/api.*"` |
| 6 | `up == 0` read as "0 or 1 for every target" | A comparison filters: only down targets are returned | `up == bool 0` for 0 or 1 per target |
| 7 | `sum without (instance) (rate(x[5m]))` expected to return one series per instance | `without` removes `instance` and keeps every other label | `sum by (instance) (...)` |
| 8 | `rate(x[5m]) offset 1h` | Parse error: `offset` must follow a selector or subquery | `rate(x[5m] offset 1h)` |

## Syntax details that show up in questions

- `offset` and `@` attach to a **selector or subquery**, never to a function call: `rate(x[5m] offset 1h)`.
- `by` and `without` can go **before or after** the parentheses: `sum by (job) (x)` and `sum(x) by (job)` are the same.
- A subquery is written `<instant query>[<range>:<resolution>]`, such as `max_over_time(rate(x[1m])[15m:30s])`. Leaving out the resolution, `[15m:]`, uses the global evaluation interval.
- `bool` goes right after the comparison operator: `x > bool 5`. Without it, comparisons between vectors filter.
- A range vector can't be graphed or used directly in arithmetic. Only functions such as `rate()` or `avg_over_time()` take it.

## Eliminating wrong options

Multiple-choice options are usually built from the mistakes above. Check each option quickly:

- **Wrong metric type for the function**: `rate()` on a gauge, `deriv()` on a counter.
- **Aggregation before `rate()`**: any `rate(sum(...))` is suspect.
- **A missing `le`** in a `histogram_quantile` aggregation.
- **A regex that assumes partial matching.**
- **Units**: `rate()` is per second, so per-minute questions need `* 60` or `increase(x[1m])`.
- **Wrong syntax position**: `offset` after a function, `bool` in the wrong place.

When two options remain, predict the labels of each result. Usually only one returns the labels the question asks for.

## Try it

1. Open the Query page of any Prometheus server.
2. Run `up == 0` and then `up == bool 0`, and compare the number of series and their labels.
3. Run `rate(up[5m]) offset 1h` and read the parse error, then run `rate(up[5m] offset 1h)`.
4. Run `sum without (instance) (up)` and `sum by (instance) (up)` and compare the labels.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- Read from the inside out: selectors, range, functions, aggregation, operators.
- Before you choose an option, predict the result type and its labels.
- Learn the eight mistakes above; most wrong options use one of them.
- Watch units: `rate()` is always per second.
- Don't spend long on one question: flag it, move on and come back. Check the official exam page for the current timing and question format.

## Key terms

- **Result type**: instant vector, range vector, scalar or string.
- **Fully anchored regex**: the pattern must match the whole label value.
- **Filtering comparison**: a comparison without `bool` that drops series that don't match.
- **Subquery**: an instant query evaluated over a range, written `[range:resolution]`.
