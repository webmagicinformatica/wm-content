# Lab: Aggregate and combine series with PromQL

**Goal:** practise aggregation with `by` and `without`, the `_over_time` functions and a subquery, arithmetic with comparison filters and `bool`, a `group_left` join, and `absent`, on the two node exporters in your lab.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker), about 15 minutes. It uses your free monthly Codespaces hours and costs nothing else.

## Before you start

Continue in your `pca-lab` folder from the file-based discovery lab: Prometheus, `node-exporter`, `node-exporter-2` (found through `prometheus/targets/nodes.json`, with the labels `env`, `team` and `owner`) and Grafana. No files change in this lab.

1. Open a terminal in `pca-lab` and start the stack if it is stopped:

   ```bash
   docker compose up -d
   docker compose ps
   ```

   Every service should show a status of `running` (or `Up`).
2. Open port 9090 (in a Codespace: the **Ports** tab, then the globe icon next to 9090). Go to **Status > Target health** and check that both `node-exporter:9100` and `node-exporter-2:9100` are **UP**.

Every query below goes in the **Query** page: paste it in the expression box, then select **Execute**. The **Table** tab shows the current values; the **Graph** tab shows them over time.

## Aggregate across labels with by and without

3. Run:

   ```promql
   sum by (mode) (rate(node_cpu_seconds_total[5m]))
   ```

   In **Table**, you get one row per CPU mode (`idle`, `user`, `system` and others), and each row has only the `mode` label.
4. Run the same aggregation with `without`:

   ```promql
   sum without (cpu) (rate(node_cpu_seconds_total[5m]))
   ```

   Now there is one row per instance and mode, and each row keeps `instance`, `job`, `mode`, `env`, `team` and `owner`. Only `cpu` was removed. Count the rows: about twice as many as in step 3, one set per exporter.
5. Calculate CPU busy percent per instance:

   ```promql
   100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])))
   ```

   You get two rows, one per `instance`, each a number between 0 and 100. Both exporters read the same host, so the values are close. Note them down.

## Aggregate over time and use a subquery

6. Run `max_over_time(node_load1[30m])`. You get one row per exporter, each the highest 1-minute load average in the last 30 minutes (or since the lab started, if that is shorter). Each row keeps the exporter's labels. If you changed the relabeling less than 30 minutes ago, you also see rows without `owner`: the same exporters' older series, still inside the window (the same happens in step 7).
7. Run a subquery:

   ```promql
   max_over_time(rate(node_network_receive_bytes_total[1m])[15m:30s])
   ```

   Prometheus works out the 1-minute receive rate every 30 seconds across the last 15 minutes and returns the highest one for each network device of each exporter. Compare it in the **Graph** tab with `rate(node_network_receive_bytes_total[1m])`: the subquery draws a stepped line that follows the recent peaks, while the plain rate moves up and down with each minute.

## Arithmetic, filters and bool

8. Compute memory used percent:

   ```promql
   100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)
   ```

   Two rows, one per exporter. The two metrics have the same labels, so they pair one-to-one, and the metric name is dropped.
9. Add a filter: append ` > 50` to the query and select **Execute**. You see only the rows above 50%. If memory use is lower, the result is empty, which is correct.
10. Change the filter to ` > bool 50`. Now both rows always return, with the value `1` (above 50%) or `0` (not above).

## Join a label from an info metric

11. Run `node_uname_info` and look at its labels, including `nodename` (the container's host name, a short ID).
12. Run the join:

    ```promql
    up * on(instance) group_left(nodename) node_uname_info
    ```

    You get two rows, one per node exporter, each with the value `1`, all the labels of `up`, plus `nodename`. The `prometheus` target has no `node_uname_info` series, so it is not in the result.

## Stop an exporter and see the difference

13. In the terminal, stop the second exporter:

    ```bash
    docker compose stop node-exporter-2
    ```

14. Wait about 20 seconds, then run `up == 0`. You get one row: `up{instance="node-exporter-2:9100", job="node", ...}` with the value `0`. **Status > Target health** shows that target as **DOWN** with a scrape error.
15. Run `absent(up{job="nope"})`. It returns `{job="nope"}` with the value `1`, because no series match. Then run `absent(up{job="node"})`: it returns nothing, because one `node` series still exists even though its value is 0.

CLI fallback: the same queries work through the HTTP API, for example:

```bash
curl -sG localhost:9090/api/v1/query --data-urlencode 'query=up == 0'
```

The JSON answer has `"status":"success"` and one result for `node-exporter-2:9100`.

## Check your work

- You have a CPU busy percentage for each of the two instances (step 5).
- The memory filter returned only rows above 50% with `> 50`, and both rows as 0 or 1 with `> bool 50`.
- The joined result from step 12 shows the `nodename` label on both node exporter rows.
- `up == 0` returned the stopped `node-exporter-2` (step 14).

## Clean up

Start the second exporter again:

```bash
docker compose start node-exporter-2
```

After about 10 seconds, `up == 0` returns an empty result and both node targets are **UP** again. Keep the lab for the next section. If you are finished for the day, run `docker compose down` and stop the Codespace at github.com/codespaces so it doesn't use your free monthly hours.
