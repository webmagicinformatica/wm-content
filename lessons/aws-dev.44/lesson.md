# Tracing distributed applications: AWS X-Ray, OpenTelemetry and CloudWatch Application Signals

An API call takes 3 seconds, but the Lambda function's own logs say it ran for 2.9 seconds and did nothing unusual. The time is going somewhere between API Gateway, the function, DynamoDB and a partner's HTTP API, and logs from each piece can't show the whole path. **Distributed tracing** follows one request through every service and shows exactly where the time and the errors are.

## Traces, segments and subsegments

- A **trace** is the full journey of one request, identified by a **trace ID**.
- Each service records a **segment**: its part of the work, with timing, status and errors.
- Inside a segment, **subsegments** record calls to other services (DynamoDB, an HTTP API) and blocks of your own code.
- The trace ID travels between services in a header (`X-Amzn-Trace-Id`, or the W3C `traceparent` header with OpenTelemetry), so every segment joins the same trace.
- **Sampling rules** decide which requests are traced (by default a small share plus one request per second), keeping cost low while still catching problems.

## Annotations and metadata

- **Annotations** are key/value pairs that are **indexed**: you can filter traces by them (`annotation.customerTier = "gold"`). Use them for things you'll search on.
- **Metadata** is **not indexed**: any extra data you want to read when looking at a trace, but not search. It can hold objects and lists, such as the request payload or a configuration snapshot.

## Turning tracing on

- **Lambda**: turn on **active tracing**; the execution role needs permission to send trace data (`xray:PutTraceSegments` and `xray:PutTelemetryRecords`, included in the `AWSXRayDaemonWriteAccess` managed policy).
- **API Gateway**: turn on X-Ray tracing for the stage.
- **ECS and EC2**: run a collector or agent next to the application.

## From the X-Ray SDK to OpenTelemetry

The **X-Ray SDKs and daemon** entered **maintenance mode on 25 February 2026** and reach **end of support on 25 February 2027**. AWS recommends **OpenTelemetry** for new instrumentation:

- **AWS Distro for OpenTelemetry (ADOT)** SDKs and auto-instrumentation agents;
- the **ADOT Lambda layer** for functions;
- the **CloudWatch agent** or the **OpenTelemetry Collector** to receive and send telemetry.

The X-Ray **service** keeps receiving traces, and you read them in CloudWatch: the **trace map** shows services as nodes with latency and error rates, and **Transaction Search** finds spans across all traces.

## CloudWatch Application Signals

**Application Signals** uses OpenTelemetry instrumentation to build service-level metrics (call volume, latency, faults, errors) for each service and operation, and lets you set **SLOs** such as "99% of checkout requests under 500 ms". It links metrics, traces and logs for the same service.

## Reading a trace

1. Find the **longest bar** in the timeline: that's where time goes.
2. Look for subsegments marked **error** (4xx), **fault** (5xx) or **throttle** (429).
3. Check which **downstream** service it was: your code, an AWS service, or an external API.

## Worked example

The 3-second call's trace shows: API Gateway 3.0 s → Lambda 2.9 s → DynamoDB 12 ms, and an HTTP subsegment to the partner API of 2.7 s. The code calls the partner synchronously on every request. The team caches the partner's response for 60 seconds and adds a 1-second timeout, and the p99 drops to 300 ms. An annotation `partnerCall=cached` makes it easy to compare cached and uncached traces.

## Try it

1. Turn on active tracing for an existing Lambda function behind API Gateway, and tracing on its stage.
2. Call the API a few times, then open CloudWatch > Trace Map and one trace's timeline.
3. Clean up: turn tracing off again (traces expire on their own after 30 days).

## Exam tips

- Find which service in a chain is slow or failing: **tracing** and the **trace map**.
- Filter traces by a business value: **annotations** (indexed); extra detail: **metadata**.
- Lambda traces missing: turn on **active tracing** and check the role's X-Ray permissions.
- New instrumentation: **OpenTelemetry / ADOT**; the X-Ray SDK is in maintenance mode.

## Key terms

- **Trace / segment / subsegment**: one request, one service's part, and one call inside it.
- **Sampling rule**: which requests are traced.
- **Annotation**: an indexed key/value on a trace.
- **ADOT**: AWS's supported OpenTelemetry distribution.
