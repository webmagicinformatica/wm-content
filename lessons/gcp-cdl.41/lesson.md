# Google Cloud Observability: Monitoring, Logging, Trace, Profiler and Error Reporting

On a Friday evening, customers of an online food-delivery service start complaining on social media that checkout is
slow. The operations team learns about it from the marketing team. By the time engineers find the cause, a slow call
between two services, an hour of orders has been lost. The problem wasn't a lack of skill; it was a lack of visibility.
Observability is about seeing what your systems are doing, and knowing about problems before customers do.

## What observability means

**Observability** is the ability to understand what a system is doing, and why, from the signals it produces. Three
kinds of signal matter most:

- **Metrics**: numbers measured over time, such as requests per second, response time or CPU use.
- **Logs**: time-stamped records of events, such as "order 1042 failed: payment declined".
- **Traces**: the path of a single request through all the services it touches, with the time spent in each.

**Google Cloud Observability** (formerly the operations suite, and before that Stackdriver) is Google Cloud's set of
services for collecting and using these signals.

## The services

| Service | What it does | Question it answers |
|---|---|---|
| **Cloud Monitoring** | Metrics, dashboards, uptime checks and alerting | Is the system healthy, and is anything unusual? |
| **Cloud Logging** | Collects, stores, searches and analyses logs, including audit logs | What happened, and when? |
| **Cloud Trace** | Follows requests across services and shows where time is spent | Where is the request slow? |
| **Cloud Profiler** | Shows which code uses the most CPU and memory in production | Which code is expensive to run? |
| **Error Reporting** | Groups application errors and alerts on new ones | What is failing, and is it new? |

### Cloud Monitoring

Collects metrics from Google Cloud services, applications and other environments. Teams build **dashboards**, set
**uptime checks** that test a website from several locations, and create **alerting policies** that notify the on-call
engineer by email, phone apps or chat when a metric crosses a threshold.

### Cloud Logging

Collects logs from Google Cloud services and applications in one place, where teams can search and analyse them, keep
them for as long as policy requires, and route them to storage or BigQuery. It also holds **audit logs**, the record of
who did what in your Google Cloud environment.

### Cloud Trace and Cloud Profiler

**Cloud Trace** shows a single request as a waterfall of steps across services, so you can see that, for example, the
payment call took most of the time. **Cloud Profiler** continuously samples running code with low overhead and shows
which functions use the most CPU and memory, which helps reduce both latency and cost.

### Error Reporting

**Error Reporting** groups similar errors together, counts them, and alerts when a **new** kind of error appears, so a
new bug after a release stands out from familiar noise.

## Gemini Cloud Assist

**Gemini Cloud Assist** helps teams investigate issues in natural language, for example by asking what changed before
errors began, and by summarising the relevant logs and metrics.

## The business value

- **Find and fix problems before customers notice**, which protects revenue and reputation.
- **Faster recovery** when incidents happen, because the evidence is in one place.
- **Decisions with data**: which features are slow, which code costs the most to run, whether a release made things
  better or worse.

## A worked example

The delivery service sets up a Cloud Monitoring alert on checkout response time. The next Friday, the alert reaches the
on-call engineer's phone within minutes of a slowdown. A trace in Cloud Trace shows the delay is in the call to the
restaurant-availability service. Cloud Logging shows timeouts from that service, and Error Reporting shows a new error
that started after an afternoon release. The team rolls back the release, and checkout recovers before most customers
notice. Later, Cloud Profiler shows a function in the same service using far more CPU than expected, and fixing it lowers
the bill.

## Try it

1. Pick an app or website you use and imagine it becomes slow.
2. Write which signal would show it first: a metric, a log or a trace.
3. Match each of the five services in the table to one question you would want answered.

## Exam tips

- **Metrics, logs and traces** are the main signals of observability.
- **Cloud Monitoring** = metrics, dashboards, uptime checks, alerts; **Cloud Logging** = logs, including audit logs.
- **Cloud Trace** = where a request spends time; **Cloud Profiler** = which code uses CPU and memory.
- **Error Reporting** groups errors and alerts on new ones.

## Key terms

- **Observability**: understanding a system from its signals.
- **Metric / log / trace**: a measured number / an event record / a request's path.
- **Uptime check**: a regular test that a service responds.
- **Alerting policy**: a rule that notifies people when a condition is met.
