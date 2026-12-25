# Lab: PromQL drill on the shop's traffic

**Goal**: write the queries an on-call engineer uses every day on real traffic: select series with matchers, turn a counter into a rate, aggregate by label, compute an error ratio and a 95th percentile latency, and find the busiest series.

**Where and cost**: the `obs-lab` stack in your Codespace or on your computer. About 30 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder with the stack running. Let the load generator run for at least 5 minutes before Step 3, so 5-minute windows have data.

Run every query on the Prometheus **Query** page (port 9090). Use the **Table** tab to read values and the **Graph** tab to see them over time. If you prefer the terminal, this helper prints the same results:

```bash
q() { curl -s localhost:9090/api/v1/query --data-urlencode "query=$1" | jq -c '.data.result[] | [.metric, .value[1]]'; }
q 'up'
```

## Step 1: Select series with matchers

1. All checkout series of the shop service, with exact matchers:

```promql
shop_requests_total{service="shop", route="/checkout"}
```

You get one series per status code (`200`, `500`, and `503` if the inventory service was ever down). The values are counts since the process started, so on their own they only grow.

2. Every 5xx series in either service, with a regex matcher. `=~` matches the whole label value against the regular expression:

```promql
shop_requests_total{code=~"5.."}
```

3. Everything except the home page, with a negative regex:

```promql
shop_requests_total{route!~"/"}
```

Only `/checkout` and `/reserve` remain. `!~` drops series whose value matches.

## Step 2: Turn a counter into a rate

A raw counter is hard to read. `rate()` gives the per-second increase over a window, and handles counter resets when a container restarts.

```promql
rate(shop_requests_total{service="shop"}[1m])
```

Each series is now requests per second; the home page and checkout are each about 1.4 per second, because the load generator calls both in a loop. Switch to **Graph** and change `[1m]` to `[5m]`: the line is smoother, because each point averages over a longer window. Note that `rate()` drops the metric name from the result.

`increase()` is the same calculation expressed as a count over the window:

```promql
increase(shop_requests_total{code="500"}[10m])
```

It answers "how many checkouts failed in the last 10 minutes". The result can have decimals, because Prometheus extrapolates to the window edges.

## Step 3: Aggregate by label

Traffic per service and status code, summing away the instance and route labels:

```promql
sum by (service, code) (rate(shop_requests_total[5m]))
```

`by (service, code)` keeps only those labels. The opposite style, `without`, names the labels to drop and keeps the rest:

```promql
sum without (instance, route, app, env) (rate(shop_requests_total[5m]))
```

Both give the same values here; the `without` version also keeps the `job` label, because you didn't name it. Use `by` when you know exactly what you want to keep, and `without` when you want to keep every label except a few.

## Step 4: Compute the error ratio per service

Divide the rate of 5xx responses by the rate of all responses. The two sides match series by their remaining labels, here `service`:

```promql
sum by (service) (rate(shop_requests_total{code=~"5.."}[5m]))
/
sum by (service) (rate(shop_requests_total[5m]))
```

Both services show about 2% (`0.02`). That hides something: half of the shop's requests are home-page calls, which never fail. Look at checkout alone:

```promql
sum by (service) (rate(shop_requests_total{route="/checkout", code=~"5.."}[5m]))
/
sum by (service) (rate(shop_requests_total{route="/checkout"}[5m]))
```

Checkout fails about 4% of the time, twice the inventory's rate, because a checkout fails when the shop fails **or** when its inventory call fails. Averaging over every route can hide the request users care about, and splitting by route is the first sign of a dependency problem you can read from metrics alone. Multiply by 100 to show a percentage:

```promql
100 * sum by (service) (rate(shop_requests_total{code=~"5.."}[5m])) / sum by (service) (rate(shop_requests_total[5m]))
```

## Step 5: Compute the 95th percentile latency

`histogram_quantile()` estimates a percentile from bucket counters. Take the rate of the buckets first, then sum them, keeping the `le` label it needs:

```promql
histogram_quantile(0.95, sum by (service, le) (rate(shop_request_duration_seconds_bucket[5m])))
```

You get one value per service, in seconds. The shop's p95 is usually around 0.25 seconds and the inventory's around 0.1 seconds. The answer is an estimate inside the bucket where the 95th percentile falls, so it lands near bucket edges (0.1, 0.25, 0.5).

Common errors to try once, so you recognise them:

- Remove `le` from `by (service, le)`: the result is empty (`NaN` or nothing), because the function can't find the buckets.
- Remove `rate(...)` and use the raw buckets: the result describes all requests since the process started, not the last 5 minutes.

The average latency, for comparison:

```promql
sum by (service) (rate(shop_request_duration_seconds_sum[5m])) / sum by (service) (rate(shop_request_duration_seconds_count[5m]))
```

The average is lower than the p95: the few slow requests barely move an average, which is why latency targets use percentiles.

## Step 6: Find the busiest series

```promql
topk(3, rate(shop_requests_total[5m]))
```

The three series with the highest request rate, with all their labels. `bottomk` does the opposite. Both pick series at each step of a graph, so on the **Graph** tab the set can change over time.

## Check your work

You have working queries for:

- requests per second per service (Step 3),
- the error ratio per service (Step 4),
- the 95th percentile latency per service (Step 5),

and you can explain in one sentence what each part of them does. Keep these three queries: the next lab turns them into recording rules.

## Clean up

Nothing to clean up: queries change nothing. Keep the `obs-lab` folder running for the next lab, or run `docker compose down` and stop the Codespace if you stop for the day.
