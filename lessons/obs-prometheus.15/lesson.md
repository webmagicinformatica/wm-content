# rate, irate and increase for counters

A dashboard panel shows `http_requests_total` for a web service: a line climbing steadily to 4.8 million, then dropping to zero at 14:10 and climbing again. Did traffic collapse at 14:10? No: the process restarted and its counter started from zero. The raw value of a counter tells you very little. What you want is how fast it is going up, and PromQL has three functions for that.

## Why you never use a raw counter

A **counter** only goes up, and it resets to zero when the process restarts. Its current value means "how much since this process started", which depends on when it last restarted. Two instances that serve the same traffic can show very different totals. So you almost always look at how a counter **changes** over a window, with `rate`, `irate` or `increase`.

## rate: the average per-second increase

```promql
rate(http_requests_total[5m])
```

`rate` takes a range vector and returns, for each series, the **average per-second increase** over the window. Three things make it the default choice:

- **Counter resets are handled.** Any drop in value is treated as a reset, and the counting continues from the new value, so a restart does not produce a negative rate or a huge dip.
- **It extrapolates** to the edges of the window, which allows for missed scrapes and for samples that do not line up exactly with the window's start and end.
- **It is smooth.** Using every sample in the window averages out short spikes, which is what you want for alerts and for slow-moving counters.

The result is in "per second": `3.2` means 3.2 requests per second on average over the last five minutes.

## irate: the instant rate

```promql
irate(http_requests_total[5m])
```

`irate` uses only the **last two samples** in the window. The window only says how far back to look for them. The result reacts at once to changes, so it suits graphs of **volatile, fast-moving counters** where you want to see every spike, zoomed in to a short time range.

It is a poor fit for alerts. A brief dip can make an alert expression false for one evaluation, which resets the alert's `for` timer. And when a graph is zoomed out, each point shows only one short interval, so spikes between points are hidden. The Prometheus documentation recommends `rate` for alerts and slow-moving counters.

## increase: the total over a window

```promql
increase(http_requests_total[1h])
```

`increase` returns how much the counter went up over the whole window, in the counter's own units: "requests in the last hour". It is `rate` multiplied by the number of seconds in the window, so it has the same reset handling and the same extrapolation.

Extrapolation is why increase is often **not a whole number**. Even if exactly 59 requests arrived, the samples rarely sit exactly at the window's edges, so Prometheus scales the change it saw to the full window and may return `59.67`. That is expected, not a bug. Use `rate` in recording rules, so values stay consistently per second, and `increase` where a human reads a total.

## Choosing the window

- The window must contain **at least two samples**, or `rate` returns nothing for that series.
- A common rule of thumb is a window of **at least four times the scrape interval**: `[1m]` for a 15-second interval, `[2m]` or more for 30 seconds. This leaves room for a missed scrape. Grafana's `$__rate_interval` variable is built on the same idea.
- Longer windows give smoother, slower-reacting results; shorter windows give noisier, faster ones.

## Rate first, then sum

When you aggregate, **take the rate first, then sum**:

```promql
sum by (job) (rate(http_requests_total[5m]))
```

The opposite, `rate(sum(http_requests_total)[5m:])`, adds the raw counters together first. When one instance restarts, its counter drops to zero, the sum drops too, and `rate` sees a reset that never really happened, giving a wrong result. The same rule applies to `irate` and `increase`.

## Counting resets

```promql
resets(http_requests_total[1h])
```

`resets` counts how many times each counter went down within the window. A value above zero means the process restarted, which is a useful clue when you investigate crashes.

## Worked example

A counter is scraped every 15 seconds. Over a few minutes it reads `100`, `150`, `20`, `60`. The drop from 150 to 20 is a restart.

1. `rate` and `increase` treat the drop as a reset. The increase they see is 50 (100 to 150), plus 20 (0 to 20 after the restart), plus 40 (20 to 60): a total of 110, not -40.
2. `increase` then extrapolates that 110 to the full window, so the result will be a little higher than 110.
3. `rate` divides by the window's length in seconds.
4. `resets(...)` for the same window returns `1`.

## Try it

1. Open the Prometheus Query page and graph `prometheus_http_requests_total`. Note that the lines only go up.
2. Graph `rate(prometheus_http_requests_total[5m])`, then `irate(prometheus_http_requests_total[5m])`, and compare how spiky they are.
3. Run `increase(prometheus_http_requests_total[5m])` in the Table tab and look for fractional values.
4. Run `sum by (handler) (rate(prometheus_http_requests_total[5m]))` to see the rate per handler.

Nothing is created, so there is nothing to clean up.

## Exam tips

- `rate`, `irate` and `increase` are for counters; all three handle counter resets.
- `irate` uses the last two samples; use `rate` for alerts.
- `increase` equals `rate` times the window in seconds, and extrapolation makes it fractional.
- Always rate first, then aggregate: `sum(rate(x[5m]))`, never a rate of a sum.
- A window too short to hold two samples returns no result.

## Key terms

- **Counter**: a metric that only increases, and resets to zero on restart.
- **Counter reset**: a drop in a counter's value, treated as a restart.
- **Extrapolation**: scaling the observed change to cover the whole window.
- **rate**: average per-second increase over a window.
- **irate**: per-second increase between the last two samples.
- **increase**: total increase over a window.
