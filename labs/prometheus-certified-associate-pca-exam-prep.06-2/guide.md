# Lab: PromQL drill: write the query for each question

**Goal:** practise the PromQL the exam asks you to read and write, on your own lab data: rewrite labels, rank and count values, fill in missing data, and combine series with set operators. Each task has a question, a hint, and the answer to check yourself against.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker and Docker Compose v2). No cost beyond your Codespace hours. About 25 minutes.

**Before you start:** continue in your `pca-lab` folder from the lab "Aggregate and combine series with PromQL", with the stack running, including `node-exporter-2` (`docker compose ps`). Watch the lessons "Vector matching" and "Set operators and missing data" first. Work in the Prometheus UI (port 9090), **Query** page, **Table** tab. Try each question before you read its answer.

## 1. Labels

1. **Add a label `host` that holds the part of `instance` before the colon, for every `up` series.**
   Hint: `label_replace(vector, dst, replacement, src, regex)`.

   ```promql
   label_replace(up, "host", "$1", "instance", "(.*):.*")
   ```

   Each series keeps its labels and gains `host`, such as `host="node-exporter-2"`. The regex must match the whole value; `$1` is the first group.
2. **Make one label `target` that joins `job` and `instance` with a slash.**

   ```promql
   label_join(up, "target", "/", "job", "instance")
   ```

   You see `target="node/node-exporter:9100"` and so on.

## 2. Ranking and counting

3. **Which two node exporter CPU modes spent the most CPU time per second over the last 5 minutes, across all CPUs and both nodes?**
   Hint: aggregate first, then rank.

   ```promql
   topk(2, sum by (mode) (rate(node_cpu_seconds_total[5m])))
   ```

   Two series, usually `idle` (time not used) and one of `user` or `system`; add `{mode!="idle"}` to rank only real use. `topk` keeps the original labels of the series it picks; `bottomk` is the opposite.
4. **How many targets are up and how many are down, as two numbers?**

   ```promql
   count_values("state", up)
   ```

   One series per distinct value: `{state="1"}` with the count of healthy targets (and `{state="0"}` if any are down). `count_values` turns sample values into a label.
5. **What is the median one-minute load across the node exporters?**

   ```promql
   quantile(0.5, node_load1)
   ```

   One value. `quantile` here is an aggregation across series, which is different from `histogram_quantile` on buckets.
6. **List the jobs by number of targets, largest first.**

   ```promql
   sort_desc(count by (job) (up))
   ```

   The Table tab keeps this order (`node` with 2 first). Graphs ignore sort order.

## 3. Missing data

7. **Show the number of `pushgateway` targets that are up, and 0 if there are none.**
   Hint: an aggregation over nothing returns nothing, not 0.

   ```promql
   sum(up{job="pushgateway"}) or vector(0)
   ```

   You see `0`: there is no such job yet. Without `or vector(0)` the result is empty and a dashboard panel shows "No data".
8. **Write an expression that returns 1 when no `pushgateway` job has reported for 5 minutes (an alert condition).**

   ```promql
   absent_over_time(up{job="pushgateway"}[5m])
   ```

   It returns `{job="pushgateway"} 1`: the labels come from the equality matchers in the selector. When the series exists, the result is empty, so an alert with this expression is inactive.

## 4. Set operators

9. **Show the `up` series of every target except the node exporters.**

   ```promql
   up unless up{job="node"}
   ```

   Only `prometheus`'s series. `unless` drops series from the left that have an exact label match on the right.
10. **Show the node exporters whose load is above 0 and that are up, matching only on `instance`.**

    ```promql
    node_load1 > 0 and on(instance) up == 1
    ```

    The result keeps the left side's series (`node_load1`). `and` keeps left-side series that have a match on the right; `on(instance)` limits the match to that label. If a load is exactly `0`, that node drops out; that is the filter working.
11. **Show `node_load1` for every node, or `up` for targets that have no load metric.**

    ```promql
    node_load1 or on(instance) up
    ```

    Two `node_load1` series plus `up` for `localhost:9090` (Prometheus has no `node_load1`). `or` adds right-side series whose `instance` isn't already present.

## Check your work

You wrote, or could explain, each of the eleven queries and its result. For exam practice, cover the answers and write them again tomorrow.

## Clean up

Nothing was changed. When you finish for the day, run `docker compose down` and stop the Codespace at github.com/codespaces.

## Troubleshooting

- **`label_replace` adds an empty `host`.** The regex didn't match the whole value. Check the parentheses and `.*` on both sides of the colon.
- **Question 7 already returns a number.** You did the Pushgateway lab first; the job exists. Use a made-up job name such as `job="batch"` instead.
- **`vector(0)` shows with no labels.** That's expected: `vector()` makes a series with no labels.
