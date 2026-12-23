# Client libraries: instrument your own code

Your web service is slow for some users, and the logs only say "request finished". You want to know how many requests arrive, how many fail and how long they take, per route. Nobody can scrape those numbers from outside the process. The code has to count them itself, and a Prometheus client library is how it does that.

## What a client library does

A client library is a package you add to your application. It gives you the four metric types as objects (counter, gauge, histogram and summary), keeps their current values in memory, and turns them into the Prometheus text format when someone asks. Prometheus then scrapes your application like any other target.

- **Official libraries** are maintained by the Prometheus project for Go, Java or Scala, Python, Ruby and Rust.
- **Unofficial libraries** exist for many other languages, such as .NET, Node.js and PHP. Check the client libraries page in the Prometheus documentation for the current list.
- **OpenTelemetry SDKs** can also produce metrics that Prometheus reads, either through a Prometheus exporter in the SDK or by sending OTLP to a Prometheus server that accepts it.

## The pattern: define, update, expose

Every library follows the same three steps:

1. **Define the metric once**, when the program starts: a name, a help text and the label names. In Python this is a module-level object.
2. **Update it in your code** where the event happens: add one to a counter when a request finishes, observe a duration, set a gauge.
3. **Expose it** on an HTTP endpoint, normally `/metrics`, so Prometheus can scrape it.

The library does the bookkeeping. Your code only says what happened.

## The Python client: methods by type

The official Python library is `prometheus_client`. These are the methods you use most:

| Type | Methods | Use it for |
|---|---|---|
| Counter | `inc()`, `inc(5)` | Things that only go up: requests, errors, bytes sent |
| Gauge | `set()`, `inc()`, `dec()`, `set_to_current_time()` | Values that go up and down: queue length, in-progress requests, a last-run timestamp |
| Histogram | `observe(value)`, `time()` | Durations and sizes, counted into buckets |
| Summary | `observe(value)`, `time()` | Durations when a count and a sum are enough |

A few details matter:

- A counter can only go up. Calling `inc()` with a negative number raises an error.
- `time()` works as a decorator or a `with` block, and records how long the code took in seconds.
- Gauges also have `track_inprogress()`, which adds one on entry and subtracts one on exit.
- The Python summary exposes only `_count` and `_sum`, no quantiles. Use a histogram when you need percentiles.
- For a labelled metric, call `labels()` first to pick the series, then update it: `REQUESTS.labels(path="/", code="200").inc()`.
- `start_http_server(8000)` starts a small server in a background thread that serves the metrics. In a web framework you can instead serve `generate_latest()` from your own `/metrics` route.

## The default registry and built-in metrics

Metrics you create are registered in a **default registry**. That registry also includes collectors you get for free. In Python they export process metrics such as `process_cpu_seconds_total`, `process_resident_memory_bytes` and `process_start_time_seconds` (on Linux), the `python_info` metric, and garbage collector counters named `python_gc_*`. The Go library does the same with `go_*` metrics such as `go_goroutines`. You see these on `/metrics` before you write a single line of instrumentation.

Counters, histograms and summaries in Python also export a `_created` series with the time the metric was created.

## Worked example

A tiny handler with three lines of instrumentation:

```python
from prometheus_client import Counter, Histogram, start_http_server

REQUESTS = Counter("shop_requests_total", "Requests handled.", ["path", "code"])
LATENCY = Histogram("shop_request_duration_seconds", "Request time.", ["path"])

def handle(path):
    with LATENCY.labels(path=path).time():
        code = do_work(path)
    REQUESTS.labels(path=path, code=str(code)).inc()
    return code

start_http_server(8000)
```

After a few requests, `http://localhost:8000/metrics` shows lines like these:

```text
# HELP shop_requests_total Requests handled.
# TYPE shop_requests_total counter
shop_requests_total{code="200",path="/"} 42.0
shop_request_duration_seconds_bucket{le="0.1",path="/"} 40.0
shop_request_duration_seconds_count{path="/"} 42.0
shop_request_duration_seconds_sum{path="/"} 1.73
```

## Two habits that keep metrics healthy

**Initialise label combinations you know about.** A labelled series does not exist until you first use it. If no request has failed yet, `shop_requests_total{code="500"}` is missing, not zero, and a query such as an error ratio returns nothing. Call `labels()` alone at start-up for the combinations you expect, for example `REQUESTS.labels(path="/", code="500")`, so they show `0`.

**Create metrics once, and keep label values bounded.** Never create a new metric object for each request. In Python a second registration with the same name fails, and in any language it wastes memory. Label values should come from a small, known set: route templates, status codes, methods. A user ID, an email address or a full URL with query strings creates a new series for every value, and the number of series grows without limit.

## Try it

1. Create a virtual environment and run `pip install prometheus-client`.
2. Save the example above as `shop.py`, with `do_work` returning `200`, and add a loop that calls `handle("/")` every second.
3. Run `python shop.py` and open `http://localhost:8000/metrics`. Find your counter, the histogram buckets and the `process_` metrics.
4. Stop the script with Ctrl+C and delete the virtual environment when you are done.

## Exam tips

- Know which method belongs to which type: counters only have `inc()`; gauges have `set()`, `inc()` and `dec()`; histograms and summaries have `observe()`.
- The default registry exports process and runtime metrics, such as `process_cpu_seconds_total`, without any code from you.
- A labelled series appears only after its first use, so initialise known label values to get a `0`.
- Unbounded label values, such as user IDs, are the classic cardinality mistake.

## Key terms

- **Client library**: a package that holds metrics in your process and exposes them for scraping.
- **Registry**: the collection of metrics a `/metrics` endpoint serves; Python has a default one.
- **Collector**: code that produces metrics when the registry is read, such as the process collector.
- **Instrumentation**: code you add to record what your program does.
