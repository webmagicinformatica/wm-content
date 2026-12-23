# Binary operators: arithmetic, comparison and the bool modifier

You have a counter of failed requests and a counter of all requests. Neither one tells you what you really want to know: what share of requests is failing. For that you need to divide one by the other. Memory is the same: the node exporter reports bytes available and bytes in total, and you want a percentage used. PromQL's binary operators do this arithmetic, and they can also filter series by comparing values.

## Arithmetic operators

PromQL has six arithmetic operators:

| Operator | Meaning |
|---|---|
| `+` `-` | Addition and subtraction |
| `*` `/` | Multiplication and division |
| `%` | Modulo (the remainder) |
| `^` | Power |

There is also `atan2`, a trigonometric binary operator, which you will rarely need.

They work between three kinds of operands:

- **Scalar and scalar**: `2 * 3` returns the scalar 6.
- **Vector and scalar**: the operation is applied to every sample. `node_memory_MemTotal_bytes / 1024 / 1024 / 1024` turns every series into gibibytes.
- **Vector and vector**: series from the left side are paired with series from the right side, and the operation runs on each pair.

When arithmetic runs on vectors, the **metric name is dropped** from the result, because the result is no longer the original metric.

## One-to-one matching

When both sides are vectors, Prometheus pairs series by their labels. By default it uses **one-to-one** matching: a left series pairs with the right series that has **exactly the same labels** (ignoring the metric name). Series without a partner are left out of the result, silently.

Example: memory used, as a percentage.

```promql
100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)
```

Both metrics come from the same exporter, so each instance has one series of each, with the same `instance` and `job` labels. They pair up row by row, and you get one percentage per instance.

The error ratio is the other classic example:

```promql
sum(rate(http_errors_total[5m])) / sum(rate(http_requests_total[5m]))
```

Each `sum` returns one series with no labels, so the two sides match. To get a ratio per job, aggregate both sides the same way: `sum by (job) (...) / sum by (job) (...)`. If the two sides end up with different labels, nothing matches and the result is empty. Matching series with different labels uses `on`, `ignoring` and the group modifiers, which are a topic of their own.

## Comparison operators

PromQL has six comparison operators: `==`, `!=`, `>`, `<`, `>=` and `<=`.

Between a vector and a scalar, or between two vectors, a comparison **filters** by default. It keeps the series where the comparison is true, with their original values, and drops the rest:

```promql
node_filesystem_avail_bytes < 1e9
```

returns only the filesystems with less than 1 GB free, and their values are still the free bytes. This is exactly what an alert expression needs: if any series survive, the alert has something to fire for.

`up == 0` is the most common filter of all: it returns only the targets whose last scrape failed.

## The bool modifier

Sometimes you want every series, with a 0 or 1 that says whether the condition is true. Add `bool` after the operator:

```promql
up == bool 0
```

returns every target, with 1 for those that are down and 0 for those that are up. With `bool`, the metric name is dropped. This is useful for counting (`sum(up == bool 0)` counts down targets as a number, even when it is 0) and for graphs that should keep a line for every series.

Between two scalars, a comparison must use `bool`: `2 > bool 1` returns 1.

## Operator precedence

When an expression has several operators, Prometheus applies them in this order, from highest to lowest:

1. `^`
2. `*`, `/`, `%`, `atan2`
3. `+`, `-`
4. `==`, `!=`, `<=`, `<`, `>=`, `>`
5. `and`, `unless`
6. `or`

Operators at the same level are applied from left to right, except `^`, which is applied from right to left. So `1 - a / b` divides first and then subtracts, which is what the memory example relies on. When in doubt, add brackets: they cost nothing and make the query easier to read.

## Worked example

```promql
# Memory used percent per instance
100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)

# Only instances above 80% (filter)
100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) > 80

# Every instance, 1 if above 80% and 0 if not
100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) > bool 80
```

The second query may return nothing at all on a quiet system. That is correct: no instance matched the filter.

## Try it

1. Open the Query page of a Prometheus server that scrapes a node exporter.
2. Run the memory used percent query above.
3. Add `> 10`, then change it to `> bool 10`, and compare the number of results.
4. Run `up == 0` and then `up == bool 0`.

Nothing is created, so there is nothing to clean up.

## Exam tips

- Comparison operators filter by default; `bool` returns 0 or 1 for every series instead.
- Between two scalars, a comparison needs `bool`.
- One-to-one matching pairs series with exactly the same labels; unmatched series disappear from the result.
- Arithmetic between vectors drops the metric name.
- Precedence: `^`, then `* / % atan2`, then `+ -`, then comparisons, then `and`/`unless`, then `or`.

## Key terms

- **Binary operator**: an operator with a left and a right operand, such as `/` or `>`.
- **Scalar**: a single number with no labels.
- **One-to-one matching**: pairing each left series with the right series that has the same labels.
- **bool modifier**: makes a comparison return 0 or 1 instead of filtering.
