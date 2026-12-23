# Final review: observability, troubleshooting and cost

A question describes a service that got slow after a release, logs that cost too much, and a manager who wants cost per team. Three cues, three answers. This review covers observability, troubleshooting and cost, about a third of the exam by weight, as cue and answer pairs. Cover the right column and test yourself.

## Logs

| Scenario cue | Answer |
|---|---|
| Logs and metrics from Compute Engine VMs | Install the **Ops Agent**; the VM's service account needs permission to write logs and metrics |
| Logs from Cloud Run or GKE | Collected automatically from stdout and stderr; write **structured JSON** |
| Who changed a resource | **Admin Activity** audit logs, always on |
| Who read data | **Data Access** audit logs, off by default (except BigQuery), so turn them on |
| Find errors from one service fast | Logs Explorer with `resource.type` and `severity>=ERROR`; Gemini Cloud Assist to explain entries |
| SQL over logs | **Observability Analytics** (formerly Log Analytics) on a log bucket |
| Analyse exported logs with SQL | A sink to **BigQuery** |
| Keep logs cheaply for years | A sink to **Cloud Storage** |
| Stream logs to a third-party tool or a processor | A sink to **Pub/Sub** |
| Logs cost too much | **Exclusion filters** and sampling on the `_Default` sink; shorter retention |
| Personal or health data in logs | Don't log it; redact with **Sensitive Data Protection** in a Pub/Sub and Dataflow pipeline; restrict with log views |

## Metrics, uptime and alerts

| Scenario cue | Answer |
|---|---|
| Count matching log entries as a metric | A **counter** log-based metric; a **distribution** for values such as latency |
| Prometheus metrics from GKE without running Prometheus storage | **Managed Service for Prometheus** |
| Metric volume exploding | High-**cardinality** labels; remove them |
| Is the endpoint up from several regions | An **uptime check** |
| Test a whole user journey, such as login | A **synthetic monitor** |
| Combine and group time series | Metrics Explorer **aligners** and **reducers**, or PromQL |
| A shared view for the team | A **dashboard** with filters, kept as JSON in Git, with a playbook |
| Page the on-call engineer | An alert policy with a **PagerDuty** channel; Slack has its own channel type; Discord through a webhook |
| Alerts nobody acts on | Alert on **symptoms** and SLO burn rate, add documentation |
| Spending heads past plan | A **budget** alert |

## Traces and troubleshooting

| Scenario cue | Answer |
|---|---|
| Which step of a request is slow | **Cloud Trace** waterfall; find the longest span |
| Jump from a trace to its logs | The `logging.googleapis.com/trace` field in structured logs |
| Instrument a service | **OpenTelemetry** SDK and exporter, with sampling |
| Likely causes across logs, metrics and changes | A **Gemini Cloud Assist investigation**; check each hypothesis against evidence |

The troubleshooting method: **scope** the problem, check **recent changes**, read the **signals**, form a **hypothesis**, **test** it, and **mitigate**. Common causes by type:

- **Infrastructure**: quota exhausted, IAM denied, firewall rules, node pressure.
- **CI/CD**: the build or deploy service account lacks a role, a wrong image path, failed verification.
- **Application**: crash loops, out-of-memory kills, errors right after a release.
- **Observability**: the agent isn't installed, an exclusion drops the logs, the writer lacks permission, sampling.
- **Latency**: the slow span, cold starts (min instances help), saturation, users far from the region.

## Cost

| Scenario cue | Answer |
|---|---|
| Find idle or oversized resources | **Active Assist** recommendations |
| Which function uses the CPU | **Cloud Profiler** |
| Analyse cost with SQL | **Cloud Billing export to BigQuery** |
| Cost per team in a shared project | **Labels** |
| Steady usage for years | **Committed-use discounts** for the baseline |
| Automatic discount for long-running VMs | **Sustained-use discounts**, on some machine families |
| Interruptible batch or CI work | **Spot VMs** |
| Cheaper egress for a regional workload | **Standard Tier** |
| Pods request far more than they use | **VPA** recommendations; on Autopilot you pay for requests |
| Cloud Run does background work | **Instance-based billing** |
| Agent gets 429 errors at peak | **Provisioned Throughput** |
| Token bill too high | Shorter context, **context caching**, smaller models, batch prediction |

## The last week

- Take one or two **full mock exams** under timed conditions, then review every question, including the ones you got right.
- Update your **gap list** and spend most of the time on the gaps in the heaviest sections of the guide.
- Re-read your one-page cheat sheet each day.
- Check the exam facts, your ID and, for an online exam, your room and computer, on the official pages.
- Sleep well the night before. A rested mind reads scenarios more carefully than a tired one that studied late.

## Exam tips

- Match the sink to the purpose: BigQuery to analyse, Cloud Storage to archive, Pub/Sub to stream.
- For missing logs, check the agent, the permissions and the exclusions before anything else.
- Cost answers that also keep reliability (commit to the baseline, right-size and check SLOs) beat ones that only cut.
- When an option asks you to build something that a managed service already does, it is usually wrong.

## Key terms

- **Sink**: a Log Router rule that sends matching logs to a destination.
- **Synthetic monitor**: a scripted check of a user journey run on a schedule.
- **Span**: one timed step in a trace.
- **Mock exam**: a timed practice test used to find gaps.
