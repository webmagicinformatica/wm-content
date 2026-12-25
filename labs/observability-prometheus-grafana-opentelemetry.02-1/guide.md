# Lab: Read the shop's metrics and logs like an on-call engineer

**Goal**: read the shop's raw signals the way you would during an incident: find the RED metrics on its `/metrics` page and the USE metrics on the node exporter, filter its JSON logs for errors, and watch a counter climb when the shop starts failing more.

**Where and cost**: the `obs-lab` stack from the previous lab, in your Codespace or on your computer. About 20 minutes. No cost within the free hours.

**Before you start**

Continue in your `obs-lab` folder. If the stack is stopped, start it with `docker compose up -d --build` and wait until `docker compose ps` shows every service running.

## Step 1: Find the RED metrics on the shop's metrics page

RED stands for Rate, Errors and Duration. The shop exposes all three through two metrics.

1. Read the request counter:

```bash
curl -s localhost:8080/metrics | grep shop_requests_total
```

Each line is one combination of labels; the client lists them in alphabetical order. `code="200"` with `route="/checkout"` counts successful checkouts, `code="500"` failed ones. **Rate** and **Errors** both come from this counter: the rate of all requests, and the rate of the ones with a 5xx code.

2. Read the duration histogram for the checkout route:

```bash
curl -s localhost:8080/metrics | grep 'shop_request_duration_seconds_.*route="/checkout"'
```

You see three kinds of line:

- `_bucket{le="0.1",...}`: how many requests took **0.1 seconds or less**. Each bucket includes the smaller ones, so the numbers only grow from top to bottom, and `le="+Inf"` counts every request.
- `_sum`: the total seconds spent on all requests.
- `_count`: the number of requests (the same as the `+Inf` bucket).

**Duration** comes from these lines: `_sum` divided by `_count` is the average, and the buckets give percentiles later with PromQL.

3. Write down one bucket where most requests land. With the default settings, most checkouts finish in under 0.1 seconds and a few take more than 0.5 seconds (the app is slow on purpose for about 1 request in 20).

## Step 2: Find the USE metrics on the node exporter

USE stands for Utilization, Saturation and Errors of a resource. The node exporter describes the machine Docker runs on.

```bash
curl -s localhost:9100/metrics | grep -E '^node_(load1 |memory_MemAvailable_bytes |cpu_seconds_total\{cpu="0",mode="idle"\})'
```

- `node_cpu_seconds_total` is a counter of CPU time per mode; idle time that grows more slowly means higher **utilization**.
- `node_load1`, the one-minute load average, is a sign of **saturation** when it is higher than the number of CPUs.
- `node_memory_MemAvailable_bytes` is a gauge: it goes up and down.

## Step 3: Filter the JSON logs for errors

The shop writes one JSON object per request. Structured lines are easy to filter.

1. Show the last few log lines with no container prefix:

```bash
docker compose logs shop --no-log-prefix --tail 5
```

2. Keep only error lines with `grep`:

```bash
docker compose logs shop --no-log-prefix | grep '"level": "ERROR"' | tail -n 3
```

3. Do the same with `jq`, which reads the fields instead of matching text. `fromjson?` skips the few start-up lines that aren't JSON:

```bash
docker compose logs shop --no-log-prefix | jq -cR 'fromjson? | select(.status >= 500) | {ts, route, status, duration_ms}' | tail -n 3
```

Each result shows when a checkout failed and how long it took. A log line tells you about **one** request; the counter in Step 1 tells you **how many**.

`jq` is installed in Codespaces. On your own computer, install it from your package manager (for example `sudo apt-get install jq` or `brew install jq`), or use the `grep` command above.

## Step 4: Make the shop fail more and watch the counter

1. Open `compose.yaml` and add an `ERROR_RATE` line to the `shop` service, so its `environment` reads:

```yaml
    environment:
      ROLE: shop
      ERROR_RATE: "0.3"
```

2. Recreate only the shop container:

```bash
docker compose up -d shop
```

3. Read the 500 counter three times, 10 seconds apart:

```bash
for i in 1 2 3; do curl -s localhost:8080/metrics | grep 'shop_requests_total{code="500"'; sleep 10; done
```

The number grows each time. The first read may print nothing: recreating the container started a new process, so every counter started again from zero and no checkout had failed yet. Prometheus's `rate()` function handles such counter resets for you.

4. Check the logs agree:

```bash
docker compose logs shop --no-log-prefix --since 30s | jq -cR 'fromjson? | select(.status >= 500) | {ts, status}' | tail -n 5
```

## Step 5: Match each question to a signal

Write down which signal answers each question about the shop:

| Question | Signal | Where you saw it |
|---|---|---|
| How many checkouts failed in the last minute? | Metric (counter) | `shop_requests_total{code="500"}` |
| What exactly happened to the failed checkout at 10:02? | Log | the JSON line with its `status` and `duration_ms` |
| Was the time spent in the shop or in the inventory service? | Trace | not yet: you add traces with OpenTelemetry later |

## Check your work

- You can point to the counter, the histogram buckets, `_sum` and `_count` on the shop's `/metrics` page, and name the RED and USE metrics you found.
- Your `jq` command printed at least one error line with its `status` and `duration_ms`.
- The `shop_requests_total{code="500"...}` value grew after you set `ERROR_RATE` to `0.3`.

## Clean up

Put the shop back to normal for the next labs: remove the `ERROR_RATE: "0.3"` line from `compose.yaml` and run `docker compose up -d shop`. Keep the `obs-lab` folder. When you stop for the day, run `docker compose down` and stop the Codespace so it doesn't use your free hours.
