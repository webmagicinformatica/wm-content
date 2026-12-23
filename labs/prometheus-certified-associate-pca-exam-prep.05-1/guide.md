# Lab: Select series and calculate rates in the Prometheus UI

**Goal:** practise label matchers, range vectors, `rate`, `irate`, `increase`, `offset` and `predict_linear` on real data from your lab, and explain what each result means.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker). About 15 minutes. Free: it uses only your Codespace's free monthly hours.

**Before you start:** you need the lab from the file-based discovery lab: Prometheus, `node-exporter`, `node-exporter-2` and Grafana, with both node exporters UP. You change no files in this lab.

## 1. Start the lab and open the Query page

1. Continue in your `pca-lab` Codespace from the previous lab. In the terminal, run:

   ```bash
   cd pca-lab
   docker compose up -d
   docker compose ps
   ```

   All four services should show a status of `running` (or `Up`).
2. Open port **9090** (in a Codespace, use the **Ports** tab and the globe icon). The **Query** page opens.
3. Check **Status > Target health**: the `prometheus` job and both targets of the `node` job are UP. If you just started the lab, wait two or three minutes so there is some history to query.

## 2. Count series with each matcher

1. On the **Query** page, select the **Table** tab, type the query below and select **Execute**:

   ```promql
   node_cpu_seconds_total{mode="idle"}
   ```

   You see one row per CPU per node exporter. To count them, run:

   ```promql
   count(node_cpu_seconds_total{mode="idle"})
   ```

2. Run the count again with each of these selectors and write down the numbers:

   ```promql
   count(node_cpu_seconds_total{mode!="idle"})
   count(node_cpu_seconds_total{mode=~"user|system"})
   ```

   On a 2-core Codespace, expect 4 for `idle` (2 CPUs times 2 exporters), 8 for `user|system` (2 modes times 2 CPUs times 2 exporters), and 28 for all other modes (7 modes times 2 CPUs times 2 exporters). Your numbers depend on the CPU count, but the `idle` and `mode!="idle"` counts always add up to the total from `count(node_cpu_seconds_total)`.
3. Run `count(node_cpu_seconds_total{mode=~"us"})`. It returns no data: regex matchers are fully anchored, so `us` does not match `user`. Change it to `mode=~"us.*"` and you get the `user` series back.

## 3. Read a range vector

1. In the **Table** tab, run:

   ```promql
   node_network_receive_bytes_total{device="eth0"}[1m]
   ```

2. Each row lists several values, each followed by `@` and a Unix timestamp. With the 10-second scrape interval from the first lab, you see about six samples per series, 10 seconds apart.
3. Select the **Graph** tab with the same query. Prometheus shows an error: a range vector cannot be graphed.

## 4. Compare rate and irate

1. Open a second terminal (in a Codespace: the **+** in the terminal panel) and start a traffic loop against the first node exporter:

   ```bash
   while true; do curl -s localhost:9100/metrics > /dev/null; sleep 0.2; done
   ```

   It prints nothing. Leave it running.
2. On the **Query** page, select the **Graph** tab and run:

   ```promql
   rate(node_network_receive_bytes_total{device="eth0"}[1m])
   ```

3. Select **Add query** and enter in the second box:

   ```promql
   irate(node_network_receive_bytes_total{device="eth0"}[1m])
   ```

   Select **Execute**, and set the time range to **15m**.
4. Compare the two panels. The `node-exporter` line rises once the loop starts. The `rate` line is smooth, because it averages every sample in the minute. The `irate` line is spikier, because it uses only the last two samples.
5. Stop the loop with **Ctrl+C**, wait a minute and execute again: `irate` drops at once, `rate` slopes down over about a minute.

## 5. Explain a fractional increase

1. In the **Table** tab, run:

   ```promql
   increase(prometheus_http_requests_total[5m])
   ```

2. Many values have decimals, such as `12.24`, although requests are whole numbers. `increase` takes the change between the first and last samples in the window and **extrapolates** it to the full 5 minutes, because the samples do not sit exactly at the window's edges.

## 6. Compare now with ten minutes ago

1. In the **Graph** tab, run `rate(prometheus_http_requests_total[5m])` in the first box and this in the second:

   ```promql
   rate(prometheus_http_requests_total[5m] offset 10m)
   ```

2. The second panel shows the same lines shifted 10 minutes to the right: each point is the rate as it was 10 minutes earlier. If Prometheus has been running for less than 10 minutes, the start of the second panel is empty, because there is no older data.
3. Note that `offset` goes right after the selector's range, inside `rate(...)`.

## 7. Forecast free disk space

1. In the **Table** tab, run:

   ```promql
   predict_linear(node_filesystem_avail_bytes{mountpoint="/etc/hostname"}[30m], 3600) / 1e9
   ```

   Why `/etc/hostname` and not `/`? The node exporter runs in a container, whose own `/` is an `overlay` filesystem, and the exporter skips `overlay` by default. Docker mounts the file `/etc/hostname` into the container from the Docker host's disk, so that mount point reports the free space of the real disk. (If the query returns nothing, run `node_filesystem_avail_bytes` to see which mount points your exporter reports, and use one of them.)
2. Each node exporter returns one value: the free space that the trend predicts for one hour from now, in GB (bytes divided by 1e9). If you changed the relabeling less than 30 minutes ago, you also see extra rows without the `owner` label: they are the same exporters' older series, still inside the 30-minute window. Compare it with `node_filesystem_avail_bytes{mountpoint="/etc/hostname"} / 1e9`. On a quiet Codespace the two are almost the same, because the line is nearly flat.

## Check your work

- You have a series count for `mode="idle"`, `mode!="idle"` and `mode=~"user|system"`, and you can explain why `mode=~"us"` returned nothing.
- You had `rate` and `irate` graphs side by side and can say why `irate` is spikier.
- You can explain that `increase` is fractional because of extrapolation to the window's edges.
- You can say what the `offset 10m` line shows, and you read a `predict_linear` forecast in GB.

## Clean up

- Stop the traffic loop with **Ctrl+C** if it is still running.
- Keep the lab and the `pca-lab` folder: the next section uses them. If you finish for the day, run `docker compose down` and stop the Codespace at github.com/codespaces so it doesn't use your free monthly hours.
