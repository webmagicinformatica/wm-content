# Lab: Time in PromQL: offset, @, staleness and the HTTP API

**Goal:** control the time a query looks at: compare now with the past using `offset` and `@`, watch staleness end a series the moment its target fails, recover the last value with `last_over_time`, and run instant and range queries from the command line with the HTTP API and `promtool`.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker and Docker Compose v2). No cost beyond your Codespace hours. About 20 minutes.

**Before you start:** continue in your `pca-lab` folder with the stack running, including `node-exporter-2` from the file-discovery lab (`docker compose ps`). It should have been running for at least 15 minutes, so there is history to look back at. Watch the lesson "Time in PromQL: offset, @, the lookback window and staleness" first.

## 1. Now versus then

1. In the Prometheus UI (port 9090), open **Query** and run each of these in the **Table** tab:

   ```promql
   node_load1
   ```

   ```promql
   node_load1 offset 10m
   ```

   ```promql
   node_load1 - node_load1 offset 10m
   ```

   The first shows the current one-minute load for both node exporters; the second the value 10 minutes before the evaluation time; the third how much it changed. `offset` moves only the selector it follows.
2. Fix a query to an exact moment with `@`. Get the Unix time of five minutes ago in a terminal:

   ```bash
   echo $(( $(date +%s) - 300 ))
   ```

   Then query with that number (replace `1798000000` with yours):

   ```promql
   node_load1 @ 1798000000
   ```

   It returns the values as they were at that second, whatever the time on the page. `@` also accepts `start()` and `end()`, which in a range query (a graph) pin every step to the first or last point; that's useful to rank series by their value at the end of a graph with `topk(3, node_load1 @ end())`.

## 2. Staleness

3. Save the time in a variable (step 6 uses it), then stop the second node exporter, wait 25 seconds and query:

   ```bash
   STOP=$(date +%s)
   docker compose stop node-exporter-2
   sleep 25
   ```

   ```promql
   up{job="node"}
   ```

   ```promql
   node_load1
   ```

   `up` still has two series, and `node-exporter-2:9100` is `0`: the target is configured but its scrape fails. `node_load1` now has only one series. When a scrape fails or a series is missing from a scrape, Prometheus writes a **staleness marker**, so the series ends at once instead of repeating its last value for the five-minute lookback window.
4. Recover the last value seen and when it was taken:

   ```promql
   last_over_time(node_load1{instance="node-exporter-2:9100"}[10m])
   ```

   ```promql
   time() - max_over_time(timestamp(node_load1{instance="node-exporter-2:9100"})[10m:10s])
   ```

   The first returns the last load the exporter reported; the second how many seconds ago that sample was taken (it grows each time you run it): `timestamp()` must be applied straight to a selector, so a subquery collects the sample times over the last 10 minutes and `max_over_time` takes the latest. Range functions read raw samples, so they still see data from before the marker.

## 3. The HTTP API and promtool

5. Run an instant query from the terminal. `-G` with `--data-urlencode` takes care of the braces and quotes:

   ```bash
   curl -sG localhost:9090/api/v1/query --data-urlencode 'query=up{job="node"}' | jq '.data.result[] | {instance: .metric.instance, value: .value[1]}'
   ```

   It prints each target's `up` value: `"1"` and `"0"`. If `jq` is missing, install it with `sudo apt-get install -y jq`, or drop the `| jq ...` part to see the raw JSON (`"resultType":"vector"`).
6. Run a range query from 90 seconds before to 90 seconds after you stopped the exporter, with a 30-second step, with `curl` and with `promtool` (in the same terminal, so `STOP` is still set):

   ```bash
   curl -sG localhost:9090/api/v1/query_range --data-urlencode 'query=up{instance="node-exporter-2:9100"}' \
     --data-urlencode "start=$((STOP-90))" --data-urlencode "end=$((STOP+90))" --data-urlencode step=30s | jq -c '.data.result[].values'
   docker compose exec prometheus promtool query range --start=$((STOP-90)) --end=$((STOP+90)) --step=30s http://localhost:9090 'up{instance="node-exporter-2:9100"}'
   ```

   Both show the same points, `"resultType":"matrix"` in the API: `1` before you stopped the exporter and `0` after. A graph in the UI is exactly this call: one evaluation per step.
7. Start the exporter again:

   ```bash
   docker compose start node-exporter-2
   ```

## Check your work

- `node_load1 - node_load1 offset 10m` returned a difference per node exporter.
- With `node-exporter-2` stopped, `up` showed `0` for it while `node_load1` had no series for it.
- The range query showed the change from `1` to `0`.

## Clean up

`node-exporter-2` is running again (`docker compose ps`). Nothing else was changed. When you finish for the day, run `docker compose down` and stop the Codespace at github.com/codespaces.

## Troubleshooting

- **`node_load1 offset 10m` returns nothing.** The stack hasn't been running for 10 minutes since its last start. Use `offset 2m`, or wait.
- **`curl` returns `bad_data` or `parse error`.** Use `-G` with `--data-urlencode`; without it the shell or curl mangles the braces and quotes.
- **`up` shows only one series after the stop.** The `node` job lost `node-exporter-2` from its targets file. Check `prometheus/targets/nodes.json` still lists it.
