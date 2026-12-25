# TraceQL: searching traces and TraceQL metrics

A customer reports slow checkouts since lunchtime. You have millions of traces in Grafana Tempo. Scrolling is hopeless, and a trace id is something you don't have. You need to ask: "show me checkout traces with an error", or "every request that went through the payment service and took longer than two seconds". **TraceQL** is the query language for that, a search engine for journeys.

## Selecting spans

A TraceQL query starts with a **spanset selector** in curly braces. It selects spans, and returns the traces that contain them:

```traceql
{ resource.service.name = "checkout" }
```

Inside the braces you compare **attributes** and **intrinsics**.

**Attribute scopes** say where an attribute lives:

- `resource.` for resource attributes, such as `resource.service.name` or `resource.deployment.environment.name`;
- `span.` for span attributes, such as `span.http.response.status_code` or `span.http.route`;
- a leading dot without a scope, such as `.http.route`, matches either. It is convenient, but slower than naming the scope.

**Intrinsics** are fields every span has:

| Intrinsic | Example |
|---|---|
| `duration` | `duration > 500ms` |
| `status` | `status = error` (also `ok`, `unset`) |
| `name` | `name = "reserve stock"` |
| `kind` | `kind = server` (also `client`, `internal`, `producer`, `consumer`) |

## Comparisons and combining conditions

- Comparison operators: `=`, `!=`, `>`, `>=`, `<`, `<=`, and regular expressions with `=~` and `!~`.
- Combine conditions inside one selector with `&&` (and) and `||` (or):

```traceql
{ resource.service.name = "checkout" && status = error }
{ span.http.response.status_code >= 500 || duration > 2s }
{ span.http.route =~ "/api/orders.*" }
```

Conditions inside one pair of braces must all be true **on the same span**.

## Structural operators

Structural operators relate spans in the same trace:

- `>>` **descendant**: the right-hand span is somewhere below the left-hand span;
- `>` **child**: directly below it;
- `~` **sibling**: shares the same parent.

```traceql
{ resource.service.name = "frontend" } >> { resource.service.name = "payment" && status = error }
```

This finds traces where the front end called, directly or indirectly, a payment span that failed.

## Aggregates and select

After a selector, a **pipeline** (`|`) can filter by aggregates over the matching spans of each trace, or choose what to show:

```traceql
{ resource.service.name = "checkout" } | count() > 10
{ kind = server } | avg(duration) > 1s
{ status = error } | select(span.http.route, resource.service.version)
```

- `count()` filters traces by how many spans matched.
- `avg(duration)`, `max(duration)` and similar aggregate a field.
- `select()` adds attributes to the results table without filtering.

## TraceQL metrics

TraceQL can also turn spans into time series, which you can graph like Prometheus metrics:

```traceql
{ resource.service.name = "checkout" } | rate()
{ status = error } | rate() by (resource.service.name)
{ kind = server } | quantile_over_time(duration, .95) by (resource.service.name)
```

With rate, errors and the 95th percentile of duration, you can build **RED** charts (rate, errors, duration) straight from traces. In Tempo 3, TraceQL metrics are generally available and do not need the metrics-generator.

## Finding a trace in Grafana

1. Open **Explore** and choose the Tempo data source.
2. Use the **Search** query builder to pick service, span name, status and duration from lists, or switch to the **TraceQL** editor and type a query.
3. Run it; the results table lists matching traces with their root service, name and duration.
4. Click a trace to open the **trace view**: a waterfall of spans. Click a span to see its attributes, events and resource.
5. Where the data sources are linked, buttons on the span open its **logs** or related **metrics**.

## Good habits

- **Start narrow**: a service and a short time range first, then add conditions.
- **Name the scope** (`span.` or `resource.`) instead of the unscoped form when you can.
- **Rely on semantic conventions**: if every service uses `http.response.status_code`, one query works across all of them.

## Worked example: slow checkouts since lunchtime

1. Set the time range to the last three hours and run `{ resource.service.name = "checkout" && status = error }`. A handful of traces come back.
2. Run `{ resource.service.name = "checkout" } >> { duration > 2s }` to find checkouts with any slow descendant. Most results contain a slow `reserve stock` span.
3. Open one trace. In the waterfall, `reserve stock` in the inventory service takes most of the time, and its span shows a database call underneath.
4. Confirm the pattern with a metric: `{ name = "reserve stock" } | quantile_over_time(duration, .95)` shows the 95th percentile jumping after lunchtime.

## Try it

1. In a Grafana with a Tempo data source, open **Explore** and run `{ }` for the last 15 minutes to see what services exist.
2. Narrow it with `{ resource.service.name = "<one of your services>" && kind = server }`.
3. Add `| select(span.http.route)` and look at the extra column.
4. Switch the query type to metrics and run `{ kind = server } | rate() by (resource.service.name)`.

Nothing to clean up: you only ran queries.

## Common mistakes

- Expecting conditions in one selector to match across different spans; use structural operators for that.
- Querying `http.request.method` when your instrumentation still sends the deprecated `http.method`, or the other way round. Some instrumentations need `OTEL_SEMCONV_STABILITY_OPT_IN=http` before they send the stable names.
- Searching days of data without a service filter.
- Mixing up `>>` (any descendant) and `>` (direct child).

## Key terms

- **Spanset selector**: conditions in curly braces that select spans.
- **Intrinsic**: a built-in span field such as `duration`, `status`, `name` or `kind`.
- **Attribute scope**: the `span.` or `resource.` prefix.
- **Structural operator**: `>>`, `>` or `~`, relating spans in a trace.
- **TraceQL metrics**: queries such as `rate()` that turn spans into time series.
