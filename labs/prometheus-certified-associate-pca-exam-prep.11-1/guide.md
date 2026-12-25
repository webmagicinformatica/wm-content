# Lab: Try Prometheus 3: native histograms, the OTLP receiver and UTF-8 names

**Goal:** use three things that changed in Prometheus 3: scrape a native histogram and query it without `_bucket` series, send an OpenTelemetry metric straight to Prometheus over OTLP and see how its dotted names are translated, and write a selector in the quoted UTF-8 syntax. Then remove the lab: this is the last lab of the course.

**Where and cost:** your `pca-lab` Codespace (or your own computer with Docker and Docker Compose v2). No cost beyond your Codespace hours. About 20 minutes.

**Before you start:** continue in your `pca-lab` folder from the lab "Build a Grafana dashboard and SLO rules", with the stack running (`docker compose ps`). Watch the lesson "What changed in Prometheus 3 (and what older study material says)" first.

## 1. Native histograms

1. In `prometheus/prometheus.yml`, add `scrape_native_histograms: true` to the `prometheus` job only. The job now reads (keep every other job and block as it is):

   ```yaml
     - job_name: prometheus
       scrape_native_histograms: true
       static_configs:
         - targets: ["localhost:9090"]
   ```

   Native histograms are stable in Prometheus 3, but scraping them is off by default. With it on, Prometheus asks the target for the protobuf format, which carries them.
2. In `compose.yaml`, add `--web.enable-otlp-receiver` to the `prometheus` service's `command` list (you use it in part 2). The list now reads:

   ```yaml
       command:
         - --config.file=/etc/prometheus/prometheus.yml
         - --storage.tsdb.path=/prometheus
         - --web.enable-lifecycle
         - --web.enable-otlp-receiver
   ```

3. Check the configuration, recreate Prometheus and send it some queries so its HTTP histogram has data:

   ```bash
   docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml
   docker compose up -d prometheus
   for i in $(seq 60); do curl -s 'localhost:9090/api/v1/query?query=up' > /dev/null; sleep 1; done
   ```

4. In the Prometheus UI (port 9090), run each of these:

   ```promql
   prometheus_http_request_duration_seconds{handler="/api/v1/query"}
   ```

   One series with no `le` label. Its value is a whole histogram: a count, a sum and many small buckets whose boundaries grow exponentially. The UI draws it as a small bar chart.

   ```promql
   histogram_quantile(0.9, sum(rate(prometheus_http_request_duration_seconds{handler="/api/v1/query"}[1m])))
   ```

   The 90th percentile, with no `by (le)`: the buckets are inside the sample.

   ```promql
   histogram_count(rate(prometheus_http_request_duration_seconds{handler="/api/v1/query"}[1m]))
   ```

   ```promql
   histogram_avg(rate(prometheus_http_request_duration_seconds{handler="/api/v1/query"}[1m]))
   ```

   Requests per second and the average duration, the jobs `_count` and `_sum` used to do. The classic `_bucket`, `_count` and `_sum` series for this job stop getting new samples, unless you also set `always_scrape_classic_histograms: true`. Native histograms are more precise and much cheaper: one series instead of one per bucket.

## 2. OTLP in, Prometheus names out

5. Send one OpenTelemetry counter, `orders.placed` from the service `checkout`, to Prometheus's OTLP endpoint as OTLP/JSON:

   ```bash
   NOW=$(date +%s%N)
   cat > otlp.json <<EOF
   {"resourceMetrics":[{"resource":{"attributes":[{"key":"service.name","value":{"stringValue":"checkout"}}]},
     "scopeMetrics":[{"metrics":[{"name":"orders.placed","unit":"1","sum":{"aggregationTemporality":2,"isMonotonic":true,
     "dataPoints":[{"asInt":"42","timeUnixNano":"$NOW","attributes":[{"key":"payment.method","value":{"stringValue":"card"}}]}]}}]}]}]}
   EOF
   curl -s -o /dev/null -w '%{http_code}\n' -H 'Content-Type: application/json' --data @otlp.json localhost:9090/api/v1/otlp/v1/metrics
   ```

   It prints `200`. This is a **push** into Prometheus: applications or an OpenTelemetry Collector send metrics with OTLP instead of being scraped.
6. Query it:

   ```promql
   orders_placed_total
   ```

   You see `orders_placed_total{job="checkout", payment_method="card"} 42`. With the default translation strategy (`UnderscoreEscapingWithSuffixes`), dots became underscores, the monotonic sum got `_total`, and the `service.name` resource attribute became `job`. The `otlp` section of `prometheus.yml` can change this, for example to keep the dotted names.

## 3. UTF-8 names and the quoted syntax

7. Prometheus 3 accepts any UTF-8 character in metric and label names. Names that aren't classic must be written inside the braces, in quotes. Run:

   ```promql
   {"up", job="node"}
   ```

   It returns the same series as `up{job="node"}`: a quoted name inside the braces is the metric name. You would write `{"orders.placed"}` for a metric stored with its dots. Also look at the new UI itself: the Query page's **Explain** tab breaks down a query, and the old UI is gone unless you start Prometheus with `--enable-feature=old-ui`.

## Check your work

- `prometheus_http_request_duration_seconds{handler="/api/v1/query"}` returned one native histogram series, and `histogram_quantile` worked on it without `le`.
- The OTLP push returned `200` and `orders_placed_total` has `job="checkout"`.
- `{"up", job="node"}` returned the node `up` series.

## Clean up

This is the last lab of the course, so remove everything:

```bash
docker compose down -v
```

This stops and removes the containers and their volumes. If you want to keep your `pca-lab` files, download the folder first (right-click it in the Explorer, then **Download**). Then go to github.com/codespaces, open the **...** menu next to the Codespace and choose **Delete**, so it stops using your free monthly hours and storage.

## Troubleshooting

- **The histogram query shows `_bucket` series or `NaN`.** Prometheus hasn't scraped the native histogram yet, or the 1-minute window has only one sample. Wait 30 seconds, send more queries and run it again. Check the job has `scrape_native_histograms: true` under **Status > Configuration**.
- **The OTLP push returns `404`.** Prometheus wasn't started with `--web.enable-otlp-receiver`. Check the `command` list and run `docker compose up -d prometheus` again.
- **`orders_placed_total` is missing.** The timestamp must be recent: create `otlp.json` again so `NOW` is the current time, and push again.
