# Gauges over time: delta, deriv, predict_linear and changes

A server's root filesystem has 40 GB free. Is that fine? It depends. If free space has been flat for a month, yes. If it has fallen by 10 GB in the last hour, you have a problem before lunch. A gauge's current value is only half the story; the other half is how it is moving. PromQL has a small set of functions for exactly that.

## Gauges are not counters

A **gauge** is a value that goes up and down: free disk space, memory in use, queue length, temperature. Unlike a counter, its current value is meaningful on its own, so you can graph and alert on it directly.

When you want to know how a gauge **changes**, do not reach for `rate` or `increase`. Those functions are for counters: they treat every drop as a counter reset. On a gauge, a normal fall in value would be read as a restart, and the result would be nonsense. Use the gauge functions instead.

| Function | Returns | Use on |
|---|---|---|
| `delta(v[1h])` | last value minus first value in the window | gauges |
| `idelta(v[5m])` | difference between the last two samples | gauges |
| `deriv(v[10m])` | per-second slope, by linear regression | gauges |
| `predict_linear(v[6h], t)` | predicted value `t` seconds from now | gauges |
| `changes(v[1h])` | number of times the value changed | any series |
| `resets(v[1h])` | number of counter resets | counters |

## delta and idelta

```promql
delta(node_memory_MemAvailable_bytes[1h])
```

`delta` returns the difference between the first and last value in the window, extrapolated to cover the whole window, in the gauge's own units. A result of `-2e9` means available memory fell by about 2 GB over the hour. `idelta` does the same with only the last two samples, so it shows the most recent step.

`delta` only looks at the two ends. If memory rose and fell back during the hour, `delta` is close to zero.

## deriv: the slope

```promql
deriv(node_filesystem_avail_bytes{mountpoint="/"}[10m])
```

`deriv` fits a straight line through **every** sample in the window, using simple linear regression, and returns its slope **per second**. Because it uses all the samples, one odd value moves it less than it moves `delta`. A result of `-50000` means free space is falling by about 50 kB every second.

## predict_linear: the forecast

```promql
predict_linear(node_filesystem_avail_bytes{mountpoint="/"}[6h], 4 * 3600)
```

`predict_linear` fits the same kind of straight line and extends it into the future. The second argument is how many **seconds** ahead to look: `4 * 3600` is four hours. The result is the value the gauge would reach then if the trend continued.

That makes the classic "disk full in four hours" alert:

```promql
predict_linear(node_filesystem_avail_bytes{mountpoint="/"}[6h], 4 * 3600) < 0
```

It fires while there is still time to act, unlike a fixed threshold such as "less than 5% free", which can fire too late on a fast-filling disk or too early on a large, stable one.

### The straight-line assumption

`predict_linear` assumes the trend is a straight line. Real gauges often follow daily patterns: log files grow during business hours, and a cleanup job frees space at night. A short window captured during the busy hours predicts a full disk that never comes. Choose a window long enough to cover the pattern, and in an alert, add a `for` duration so a short burst does not page anyone.

## changes and resets

```promql
changes(process_start_time_seconds[1h])
```

`changes` counts how many times a value changed within the window. It works on any series: here, each restart writes a new start time, so a result of `3` means three restarts in the last hour. It also suits values that should rarely change, such as a configuration hash.

`resets` counts only **decreases** and is meant for counters: each drop is a counter reset. Using it on a gauge counts every normal fall.

## Worked example

Free space on `/` is `40e9` bytes, and over the last six hours it has fallen at a steady 1 GB per hour.

1. `delta(node_filesystem_avail_bytes{mountpoint="/"}[6h])` returns about `-6e9`: 6 GB less than six hours ago.
2. `deriv(...[6h])` returns about `-278` bytes per second (1 GB divided by 3,600 seconds).
3. `predict_linear(...[6h], 4 * 3600)` returns about `36e9`: in four hours, 36 GB will be left, so the alert stays quiet.
4. If a runaway log starts writing 10 GB per hour, the slope steepens and the forecast drops below zero long before the disk is full.

## Try it

1. Open the Prometheus Query page and graph `node_filesystem_avail_bytes{mountpoint="/"}` (it needs a node exporter target).
2. Graph `deriv(node_filesystem_avail_bytes{mountpoint="/"}[30m])` and read the slope in bytes per second.
3. Run `predict_linear(node_filesystem_avail_bytes{mountpoint="/"}[30m], 3600)` in the Table tab and divide by `1e9` to read the forecast in GB.
4. Run `changes(process_start_time_seconds[1h])` to count restarts per target.

Nothing is created, so there is nothing to clean up.

## Exam tips

- `rate`, `irate` and `increase` are for counters; `delta`, `idelta`, `deriv` and `predict_linear` are for gauges.
- `deriv` and `predict_linear` use linear regression over every sample in the window.
- The second argument of `predict_linear` is in seconds: `4 * 3600` for four hours.
- `predict_linear(...) < 0` is the standard "disk will fill" alert.
- `changes` counts value changes; `resets` counts counter resets.

## Key terms

- **Gauge**: a metric whose value can go up and down.
- **delta**: the change between the first and last value in a window.
- **deriv**: the per-second slope of a gauge, from linear regression.
- **predict_linear**: a forecast of a gauge's value a number of seconds ahead.
- **Linear regression**: fitting the best straight line through a set of points.
- **changes**: the number of times a series' value changed in a window.
