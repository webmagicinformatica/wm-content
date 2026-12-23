# What to instrument: services, libraries and batch jobs

You have added a client library to your code. Now you face a blank file and a question: which numbers should it record? Too few and you are blind when something breaks. Too many, with the wrong labels, and Prometheus fills up with series nobody reads. The Prometheus documentation has a best-practice page called "Instrumentation" that answers this by the kind of system you run. Its short answer is "instrument everything", and then it tells you what that means for each kind of system.

## Three kinds of system

The right metrics depend on how work arrives and who is waiting for it.

| System | Who waits | Key question |
|---|---|---|
| Online-serving (web service, API, database) | A person or another system, right now | Are requests fast and successful? |
| Offline processing (queue worker, pipeline) | Nobody waits for one item | Is work flowing through, or stuck? |
| Batch job (nightly export, backup) | Nobody, and it is not always running | Did it last succeed, and when? |

## Online-serving systems

For anything that answers requests, record the three classic signals, often called **RED**:

- **Rate**: the number of requests, as a counter, for example `myapp_http_requests_total`.
- **Errors**: the number of failed requests, as a counter or as a `code` label on the request counter.
- **Duration**: how long requests take, as a histogram such as `myapp_http_request_duration_seconds`.

Add a gauge of **in-progress requests**. It shows a pile-up before latency or errors do. Count requests consistently: the documentation suggests counting when a request ends, so the count lines up with the error and latency numbers. Where you can, measure on both sides, client and server. A difference between the two tells you the time is lost on the network or in a queue.

## Offline processing

Queue workers and pipelines have no request to time. For each stage, record:

- items coming in and items going out (counters);
- items in progress and the queue length (gauges);
- processing time per item (histogram);
- the **last time an item was processed**, as a timestamp gauge.

The last-processed timestamp is how you find a stalled stage: if `time() - myapp_last_processed_timestamp_seconds` keeps growing while items keep coming in, the stage is stuck. For a system with quiet periods, the documentation also suggests a heartbeat: a dummy item sent through the pipeline with the time it was inserted.

## Batch jobs

A batch job runs, finishes and exits, so there is often nothing to scrape. The key metric is **the last time it succeeded**. Also record:

- how long the job and each major stage took;
- the last time it completed, success or failure;
- job-specific totals, such as records processed.

These are gauges. If the job is short-lived, push them to the **Pushgateway** at the end of the run so Prometheus can scrape them later. A job that runs for many minutes can also be scraped directly while it runs, which helps you debug a slow run.

Export a timestamp, not "time since". `myapp_backup_last_success_timestamp_seconds` never needs updating after the run, and `time() - myapp_backup_last_success_timestamp_seconds` gives the age in any query or alert.

## Libraries and subsystems

Instrumentation is not only for your top-level service. Shared code should carry its own metrics, with no extra setup for the people who use it.

- **Calls to external resources** (network, disk, another service): count requests, errors and latency.
- **Caches**: total lookups, hits and misses, and the latency of the system behind the cache.
- **Thread pools**: queued tasks, threads in use, total threads, tasks processed and how long tasks waited.
- **Logging**: a counter for log lines, at least by level, so a jump in errors is visible on a graph.

## Count failures and attempts

Every code path that can fail should be instrumented where it starts and where it ends. Count failures in their own counter, and keep a separate counter for all attempts. Then the failure ratio is one division:

```promql
rate(myapp_payment_failures_total[5m])
  / rate(myapp_payment_attempts_total[5m])
```

A failure counter alone tells you nothing about scale: ten failures out of ten is very different from ten out of a million.

## Worked example

Three systems in one company, each with its checklist:

| Web service | Queue worker | Nightly batch |
|---|---|---|
| `_requests_total` by code | `_items_received_total` | `_last_success_timestamp_seconds` |
| `_request_duration_seconds` | `_items_processed_total` | `_duration_seconds` |
| `_in_progress_requests` | `_queue_length` | `_records_processed` |
| cache hits and misses | `_last_processed_timestamp_seconds` | pushed at the end of the run |

## Try it

1. Pick one system you run and decide which of the three kinds it is.
2. Write its checklist on paper: four or five metrics with names, types and labels.
3. Open its `/metrics` page, if it has one, and tick what already exists.
4. For each missing item, note the line of code where the event happens.

Nothing is created, so there is nothing to clean up.

## Exam tips

- The key metric of a batch job is the timestamp of its last success.
- Online-serving systems need requests, errors and duration, plus in-progress requests.
- Count failures and total attempts separately so a ratio can be calculated.
- Export timestamps, not elapsed time; use `time() - metric` in the query.
- Short-lived, service-level batch jobs push to the Pushgateway.

## Key terms

- **Online-serving system**: a system where someone waits for an immediate response.
- **Offline processing**: work that flows through stages with nobody waiting for one item.
- **Batch job**: a job that runs at intervals and exits.
- **RED**: rate, errors and duration, the request metrics of a service.
