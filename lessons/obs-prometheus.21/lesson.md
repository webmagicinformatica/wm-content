# Set operators and missing data: and, or, unless and absent

You wrote an alert that fires when a batch job reports `job_success == 0`. One night the job does not run at all. It never reports anything, the metric disappears, and the alert stays silent, because a comparison on a series that does not exist returns nothing. PromQL has two tools for situations like this: the set operators, which combine whole groups of series, and `absent`, which turns "nothing" into a value you can alert on.

## Set operators work on series, not values

The arithmetic and comparison operators combine **values**. The three set operators combine **series**: they decide which series appear in the result, based on whether a series with matching labels exists on the other side.

| Expression | Result |
|---|---|
| `a and b` | Series of `a` that have a match in `b` (intersection) |
| `a or b` | All series of `a`, plus series of `b` with no match in `a` (union) |
| `a unless b` | Series of `a` that have no match in `b` (complement) |

In all three, the values come from the side the series came from. `and` and `unless` only ever return series of `a`, with `a`'s values; the values in `b` do not matter, only whether a match exists.

### How they match

By default, the set operators match on **all labels**, just like one-to-one matching (the metric name is ignored). Usually the two sides are different metrics with different labels, so you add `on(...)` or `ignoring(...)`:

```promql
# CPU busy rate, only for instances that also have high memory use
instance:cpu_busy:ratio > 0.8
  and on(instance)
instance:memory_used:ratio > 0.9
```

The set operators are many-to-many by nature, so they take no `group_left` or `group_right`.

### Typical uses

- **and** to combine conditions in one alert: fire only when error rate is high **and** traffic is above a minimum.
- **unless** to exclude: alert on targets that are down **unless** they are marked as in maintenance by another series.
- **or** to provide a fallback, or to join two lists of series into one result.

In precedence, `and` and `unless` bind tighter than `or`, and all three bind looser than comparisons.

## The problem of missing series

Prometheus stores only series that exist. If a target is removed from discovery, a job stops pushing, or a metric is renamed, its series simply stop. Any expression on them returns an empty result, and an alert on an empty result never fires.

`absent()` solves this:

- `absent(x)` returns **nothing** when `x` has at least one series.
- `absent(x)` returns **one series with the value 1** when `x` has no series at all.

The returned series takes its labels from the equality matchers in the selector, so `absent(up{job="api"})` returns `{job="api"} 1` when there is no `up` series for that job. That label makes the alert readable.

`absent_over_time(x[10m])` does the same over a range: it returns 1 only when `x` had **no samples at all** in the last 10 minutes. It suits metrics that arrive irregularly, such as those from batch jobs.

Note that `absent` answers "is there no series at all?". If one of five instances vanishes, the other four still exist, so `absent` returns nothing. To spot one missing instance, compare against the targets you expect, for example with `up == 0` or with `unless`.

## Worked example

```promql
# Alert when the api job's targets are down, or when the job has disappeared entirely
up{job="api"} == 0 or absent(up{job="api"})
```

Read it in two halves. `up{job="api"} == 0` returns the targets whose last scrape failed. If the job has vanished from discovery, that half is empty, and `absent(up{job="api"})` returns `{job="api"} 1`. The `or` joins them, so the alert expression has a result in both cases.

## Try it

1. On any Prometheus server, run `up` and note the `job` values.
2. Run `absent(up{job="nope"})`. You get one series, `{job="nope"}`, with the value 1.
3. Run `absent(up)`. You get an empty result, because `up` has series.
4. Run `up and on(job) up{job="prometheus"}` and then `up unless on(job) up{job="prometheus"}`, and compare which series each returns.

Nothing is created, so there is nothing to clean up.

## Exam tips

- `and` keeps left series that have a match; `unless` keeps left series that have none; `or` returns all left series plus unmatched right series.
- Set operators match on all labels by default, accept `on` and `ignoring`, and take no group modifiers.
- An alert on `x == 0` never fires when `x` is missing; add `absent(x)` (or `absent_over_time`) to catch it.
- `absent` returns 1 only when no series match at all, with labels taken from equality matchers.
- Precedence: `and` and `unless` before `or`.

## Key terms

- **Set operator**: `and`, `or` or `unless`, which choose series by whether a match exists on the other side.
- **absent()**: returns 1 when its argument has no series, and nothing otherwise.
- **absent_over_time()**: returns 1 when a range has no samples at all.
- **Missing series**: a series that stopped being reported, which makes queries on it return nothing.
