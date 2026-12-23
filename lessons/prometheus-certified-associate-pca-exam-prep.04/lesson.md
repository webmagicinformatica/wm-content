# What changed in Prometheus 3 (and what older study material says)

You find a good PromQL tutorial, follow it step by step, and the screens don't match: there is no **Targets** page, a query that used `holt_winters` fails, and a subquery returns fewer points than the article promised. The tutorial was written for Prometheus 2.x. Prometheus 3.0 was the first major release in seven years, and most study material online still describes 2.x. This page lists the changes that matter for configuration and queries, and what stayed the same.

## The new web UI

Prometheus 3 ships a rewritten web UI with a cleaner, more modern look. Some pages have new names:

| Prometheus 2.x | Prometheus 3 |
|---|---|
| Graph | **Query** |
| Status > Targets | **Status > Target health** |
| Status > Service Discovery | **Status > Service discovery** |

The page that shows whether each scrape target is UP is now called **Target health**. If you need the old interface for a while, start Prometheus with `--enable-feature=old-ui`.

## UTF-8 metric and label names

Prometheus 3 accepts any valid UTF-8 characters in metric and label names by default. Names such as `http.server.duration`, common in OpenTelemetry, no longer need to be rewritten. In PromQL, a name that doesn't follow the old rules is quoted inside the braces:

```promql
{"http.server.duration", "service.name"="checkout"}
```

Traditional names such as `http_requests_total` work as before. To keep the old, stricter validation, set `metric_name_validation_scheme: legacy` globally or per scrape job.

## OpenTelemetry and remote write

- **OTLP receiver**: Prometheus can receive OpenTelemetry metrics over OTLP (the OpenTelemetry protocol) on `/api/v1/otlp/v1/metrics`. Turn it on with `--web.enable-otlp-receiver`.
- **Remote write 2.0**: a newer version of the remote write protocol, with native support for metadata, exemplars, created timestamps and native histograms. Check the remote write specification for its current status.

## Native histograms

Native histograms store a whole histogram, with automatic, sparse buckets, in one series instead of one series per bucket. They are a stable feature since Prometheus 3.8. Scraping them is still opt-in: set `scrape_native_histograms: true` in the global block or in a scrape job. Older material tells you to use `--enable-feature=native-histograms`; that flag no longer does anything in current releases.

## Query behaviour

These changes can alter the result of the same query:

- **Left-open range selectors.** In Prometheus 3, range selectors and the lookback window are left-open and right-closed. A sample that sits exactly on the start of a `[5m]` window is not included. In 2.x, both ends were included. A subquery such as `foo[1m:1m]` may now return only one point; widen it to `foo[2m:1m]`.
- **`holt_winters` renamed.** The function is now `double_exponential_smoothing`, and it sits behind `--enable-feature=promql-experimental-functions`.
- **Regular expressions.** The `.` pattern now also matches a newline character.
- **`le` and `quantile` values.** These label values are normalised to a float format, so a bucket scraped as `le="1"` is stored as `le="1.0"`. Queries and dashboards that select `le="1"` need updating.

Here is how older queries look in their Prometheus 3 form:

```promql
# a UTF-8 metric name goes first, in quotes
{"http.server.duration", "service.name"="checkout"}

# was holt_winters(node_load1[10m], 0.5, 0.5); needs the experimental functions flag
double_exponential_smoothing(node_load1[10m], 0.5, 0.5)

# was max_over_time(up[1m:1m]); that subquery may now return a single point
max_over_time(up[2m:1m])
```

## Changes in configuration and defaults

- **Scrape protocol negotiation.** If a target returns no `Content-Type` header, or one Prometheus doesn't recognise, the scrape now fails. Set `fallback_scrape_protocol` in the scrape job to tell Prometheus what to assume.
- **Feature flags made default.** The `@` modifier and negative offsets are always on. Agent mode is now the `--agent` flag, and the remote write receiver is `--web.enable-remote-write-receiver`.
- **Alertmanager API.** Prometheus 3 no longer supports the Alertmanager v1 API. Use `api_version: v2` and Alertmanager 0.16.0 or later.
- **Logs** use a new format (`time=... level=... msg=...`), which matters if you parse them.
- **Storage.** A Prometheus 3 database can be read by Prometheus 2.55 or later, which matters if you need to roll back.

## A worked example: reading an old answer

An older practice question says: "Open **Status > Targets** to see which endpoints are down." In Prometheus 3, the same information is on **Status > Target health**. The idea being tested, that every target has a health state from its last scrape and that `up` is 0 when it fails, has not changed. Translate the page name and answer the question.

Another old question asks which samples `rate(x[5m])` uses. The answer is "the samples in the last 5 minutes" in both versions. Only the edge case, a sample exactly 5 minutes old, differs.

## What stayed the same

Almost everything the exam tests works the same way in 2.x and 3.x: the data model and labels, the exposition format, PromQL functions and operators, recording and alerting rules, and Alertmanager routing and grouping. When older material and current behaviour differ, learn the current behaviour and keep the 2.x name in mind so you recognise it in a question.

## Try it

1. In a Prometheus 3 server, open the menu and find **Query**, **Alerts** and **Status > Target health**.
2. Run `up` on the **Query** page.
3. Run `double_exponential_smoothing(up[10m], 0.5, 0.5)` and read the error: the function stays disabled unless the server runs with `--enable-feature=promql-experimental-functions`.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- The page that lists scrape targets is **Target health** in Prometheus 3, **Targets** in 2.x.
- Range selectors are **left-open** in Prometheus 3: a sample exactly at the start of the window is excluded.
- `holt_winters` is now `double_exponential_smoothing`, behind an experimental feature flag.
- UTF-8 names are quoted in PromQL: `{"my.metric"}`.
- The core of PromQL, rules and Alertmanager is unchanged, so most 2.x material is still valid.

## Key terms

- **OTLP**: the OpenTelemetry protocol, used to send telemetry such as metrics.
- **Native histogram**: a histogram stored as one series with automatic buckets.
- **Left-open window**: a time range that excludes its start point and includes its end point.
- **Feature flag**: an `--enable-feature` value that turns on experimental or optional behaviour.
