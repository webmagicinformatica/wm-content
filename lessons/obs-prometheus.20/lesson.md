# Vector matching: on, ignoring, group_left and group_right

You want the share of each path's requests that end in each status code. The errors come from a query with `path` and `status` labels. The totals come from a query with only `path`. You divide one by the other and get nothing back: no error, just an empty result. The two sides have different labels, so PromQL found no pairs. Vector matching is how you tell it which labels to pair on.

## Why one-to-one matching finds nothing

By default, a binary operator between two vectors pairs each left series with the right series that has **exactly the same labels** (the metric name is ignored). When one side has a label the other side lacks, no pair has the same labels, and every series is dropped.

Two keywords change which labels are compared. They go right after the operator:

- `on(label, ...)` compares **only** the listed labels.
- `ignoring(label, ...)` compares all labels **except** the listed ones.

```promql
sum by (instance, mode) (rate(node_cpu_seconds_total[5m]))
  / on(instance) group_left
sum by (instance) (rate(node_cpu_seconds_total[5m]))
```

Here the left side has `instance` and `mode`, and the right side has only `instance`. `on(instance)` tells Prometheus to pair on `instance` alone. The result is the share of CPU time spent in each mode on each instance.

## Many-to-one and one-to-many

In that query, several left series (one per mode) pair with the same right series. That is **many-to-one** matching, and Prometheus refuses it unless you say so explicitly with a group modifier:

- `group_left`: the **left** side is the "many" side. Each left series keeps its own labels, including the extra ones.
- `group_right`: the **right** side is the "many" side.

The side named by the modifier is the one with more series, and the result has one series per series on that side. Without a modifier you see an error such as `multiple matches for labels: many-to-one matching must be explicit (group_left/group_right)`.

Group modifiers work only with arithmetic and comparison operators. The set operators `and`, `or` and `unless` already match against every series on the other side.

## Worked example: ignoring with group_left

| Left: errors by path and status | value | Right: requests by path | value |
|---|---|---|---|
| `{path="/orders", status="500"}` | 2 | `{path="/orders"}` | 40 |
| `{path="/orders", status="503"}` | 1 | `{path="/login"}` | 10 |
| `{path="/login", status="500"}` | 1 | | |

```promql
sum by (path, status) (rate(http_requests_total{status=~"5.."}[5m]))
  / ignoring(status) group_left
sum by (path) (rate(http_requests_total[5m]))
```

`ignoring(status)` compares every label except `status`, which leaves `path`. Both `/orders` error series pair with the one `/orders` total, so `group_left` is needed. The result keeps the left labels: `{path="/orders", status="500"}` 0.05, `{path="/orders", status="503"}` 0.025 and `{path="/login", status="500"}` 0.1.

## Copying labels from an info metric

Many exporters publish an **info metric**: a series with the value 1 whose labels carry descriptive data, such as a version or a host name. The node exporter's `node_uname_info` and Prometheus's own `prometheus_build_info` are examples. Because the value is 1, multiplying by it does not change your numbers, and `group_left` can copy labels from it:

```promql
up * on(instance) group_left(nodename) node_uname_info
```

The labels listed inside `group_left(...)` are copied from the "one" side into the result. Every `up` series of a node exporter target now also carries `nodename`. Targets with no matching `node_uname_info` series are dropped. The same pattern works for versions: `x * on(instance) group_left(version) build_info`.

### The info() function

Prometheus 3 adds an experimental `info()` function as a shortcut for this join with `target_info`, the info metric that OpenTelemetry sources use. It matches on the `instance` and `job` labels and adds the data labels for you. It works only when Prometheus runs with `--enable-feature=promql-experimental-functions`, and its behaviour may change, so check the current documentation before you rely on it.

## Fixing "many-to-many matching not allowed"

The other error you will see says `many-to-many matching not allowed: matching labels must be unique on one side`. It means that, on the labels you match on, **both** sides have more than one series. PromQL cannot pick pairs, so it refuses.

Ways to fix it:

- **Aggregate first.** Reduce each side to the labels you need with `sum by (...)` or `max by (...)` before the operator. This is often the cleanest fix.
- **Match on more labels.** Add labels to `on(...)`, or remove them from `ignoring(...)`, until one side is unique.
- **Check the info metric.** An info metric with two series per instance (for example when two jobs scrape the same host) causes it; match on `instance` and `job`, or aggregate the info metric with `max by (instance, nodename)`.

## Try it

1. On a Prometheus server that scrapes a node exporter, run `node_uname_info` and note its labels.
2. Run `up * on(instance) group_left(nodename) node_uname_info` and check that `nodename` appears.
3. Remove `group_left(nodename)` and read the result: with one series on each side the query still works, but in one-to-one matching with `on(instance)` the result keeps only the `instance` label, and `nodename` is not copied.
4. Run the CPU mode share query above.

Nothing is created, so there is nothing to clean up.

## Exam tips

- `on(...)` matches only on the listed labels; `ignoring(...)` matches on all labels except the listed ones.
- `group_left` means the left side has more series; `group_right` means the right side does. The "many" side keeps its extra labels.
- Labels listed in `group_left(...)` are copied from the "one" side, which is how you join info metrics.
- "many-to-many matching not allowed" means neither side is unique on the matching labels: aggregate first or match on more labels.
- Group modifiers apply to arithmetic and comparison operators only, not to `and`, `or` and `unless`.

## Key terms

- **Vector matching**: how a binary operator pairs series from its two sides.
- **Many-to-one matching**: several left series pair with one right series; needs `group_left`.
- **Info metric**: a series with the value 1 whose labels hold descriptive data.
- **Matching labels**: the labels compared when pairing, set by `on` or `ignoring`.
