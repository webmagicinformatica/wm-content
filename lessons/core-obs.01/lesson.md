# Monitoring vs observability: metrics, logs and traces

It is 10:15 and the support team says the checkout page feels slow. Your monitoring shows nothing red. CPU is fine, every server answers its health check, and no alert has fired. Something is wrong, but none of your checks was written for this problem. That gap is the difference between monitoring and observability.

## Monitoring and observability

**Monitoring** means watching for failure modes you already know about, with checks you defined in advance. Is the disk more than 90% full? Is the error rate above 1%? Does the health check answer? Monitoring is essential, and it is how most alerts are built. Its limit is that it only answers the questions you thought of beforehand.

**Observability** is a property of a system: how well you can understand what is happening inside it from the data it sends out. A system is observable when you can ask a *new* question, one you did not plan for, and answer it from its outputs without shipping new code. "Why are only mobile users in one region slow since 10:00?" is that kind of question.

The two work together. Monitoring tells you that something is wrong. Observability helps you find out why.

## The three main signals

Most systems send three kinds of telemetry, often called signals:

| Signal | What it is | Cheap and good at | Weak at |
|---|---|---|---|
| **Metrics** | Numbers measured over time, such as requests per second or memory in use | Trends, dashboards, alerts; small to store, fast to query | The detail of one individual request |
| **Logs** | Timestamped records of events, such as "payment failed for order 1234" | The full detail of one event: what happened and why | High volume, so costly to keep and slow to search at scale |
| **Traces** | The path of one request across services, broken into timed steps | Where the time went across many services | Usually sampled, so not every request is kept |

A simple way to remember them: metrics are a car's dashboard, logs are the trip diary, and a trace is the GPS track of one journey. The dashboard tells you that you are slow, the GPS track shows where you got stuck, and the diary records what happened there.

A fourth signal is becoming common: **continuous profiles**, which show which functions in your code used the CPU or memory.

## How the signals link together

Each signal is most useful when you can jump from one to another:

- **Trace ids in logs**: every log line written while handling a request carries that request's trace id, so you can go from a trace to its logs and back.
- **Exemplars**: a metric sample can carry the trace id of one example request. On a latency chart, you click a slow point and open a trace that was actually slow.
- **Shared labels**: the same `service` and `environment` names on metrics, logs and traces let you filter all three the same way.

## Worked example: "the checkout is slow since 10:00"

Follow the question through all three signals.

1. **Metrics show when and how much.** A latency chart for the checkout service shows the 95th percentile rising from about 300 ms to 2 seconds at 10:00. The request rate is normal, and so is the error rate. Now you know it is real, when it started and how bad it is.
2. **Traces show which service.** You open a few slow checkout traces. Each one has a payment span that takes most of the time, while the cart and stock spans are fast. The problem is in the payment service, or something it calls.
3. **Logs show why.** You filter the payment service logs by the trace id of one slow request. The lines say the call to the card provider timed out and was retried twice. A configuration change at 09:58 lowered the connection pool size.

No single signal answered the whole question. Metrics found it, traces located it, logs explained it.

## Try it

You need no tools for this, just a system you know.

1. Pick one service you run or use, and write down three questions about it, such as "Is it up?", "Is it slower today?" and "Why did this one order fail?".
2. For each question, write which signal answers it best: metric, log or trace.
3. Mark which questions your current checks already cover (monitoring) and which you could only answer by exploring the data (observability).

## Exam tips

- Monitoring watches known failure modes with predefined checks; observability lets you ask new questions from a system's outputs.
- Match the signal to the question: metrics for "how many, how fast, is it getting worse", logs for "what exactly happened in this event", traces for "which service or step made this request slow".
- Metrics are cheap to store and fast to query because they are aggregated numbers; they cannot describe one individual request.
- Prometheus is a metrics system. It does not store logs or traces, but exemplars can link its metrics to traces.

## Key terms

- **Monitoring**: watching known failure modes with checks defined in advance.
- **Observability**: how well you can understand a system's internal state from its outputs, including for questions you did not plan for.
- **Telemetry**: the data a system sends out about itself.
- **Metric**: a number measured over time.
- **Log**: a timestamped record of a single event.
- **Trace**: the path of one request through a system, made of timed spans.
- **Exemplar**: a reference from a metric sample to one example trace.
