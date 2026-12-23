# Service-level objectives and user experience: CloudWatch Application Signals, Synthetics and RUM

Every dashboard is green: CPU is low, no instance has failed, the database is healthy. Yet customers in one country are complaining that checkout takes ten seconds and sometimes fails. Infrastructure metrics tell you whether your servers are fine. They don't tell you whether your users are. Service-level objectives, synthetic checks and real user monitoring close that gap.

## SLIs, SLOs and error budgets

- A **service-level indicator (SLI)** is a measurement of what users experience. The two most common are **availability** (the share of requests that succeed) and **latency** (the share of requests faster than a threshold).
- A **service-level objective (SLO)** is a target for an SLI over a period, for example "99.9% of checkout requests succeed, measured over 30 days".
- The **error budget** is what the SLO allows to fail: 100% minus the target. At 99.9% over 30 days, the budget is 0.1% of requests, or about 43 minutes if you count by time.
- The **burn rate** says how fast you are using the budget. A burn rate of 1 uses it up exactly at the end of the period; a burn rate of 10 uses it up ten times faster.

**Burn-rate alerts** work better than alerts on single errors. A fast window (for example 5 minutes) with a high threshold catches sudden outages; a longer window (for example 1 hour) with a lower threshold catches slow leaks. When the budget runs low, teams slow down risky releases and spend time on reliability.

## Amazon CloudWatch Application Signals

**CloudWatch Application Signals** gives you service-level views without building them by hand:

- You instrument applications with **OpenTelemetry**, usually through the **AWS Distro for OpenTelemetry (ADOT)** and the CloudWatch agent, on Amazon EKS, Amazon ECS, Amazon EC2 or AWS Lambda.
- It discovers services and their dependencies and draws a **service map**.
- It collects standard metrics for each service and operation: request volume, latency, faults and errors.
- You create **SLOs** on a service, on a single operation such as `POST /checkout`, or on another CloudWatch metric. SLOs can be **period-based** (the share of good time periods) or **request-based** (the share of good requests), and they publish **burn-rate** metrics you can alarm on.

## AWS Distro for OpenTelemetry

**ADOT** is AWS's supported distribution of OpenTelemetry. One standard instrumentation produces metrics, traces and logs, sent to CloudWatch, AWS X-Ray or other back ends. Standardizing on it across teams means every service reports the same signals in the same way, which is what makes organization-wide SLOs possible.

## CloudWatch Synthetics: checking from the outside

**CloudWatch Synthetics canaries** are scripts that run on a schedule and behave like a user:

- Check a page loads, click through a login and checkout flow, or call an API and check the response.
- Written in Node.js or Python, using browser automation libraries; blueprints cover heartbeat checks, API checks, broken links and visual comparison.
- Each run stores **screenshots**, logs and timings, and publishes metrics you can alarm on.
- Canaries can run inside a VPC to check private endpoints.

Canaries tell you something is broken **even when no users are active**, for example at 3 a.m. before the morning peak.

## CloudWatch RUM: what real users see

**CloudWatch RUM (real user monitoring)** adds a small JavaScript snippet to your web pages. It collects, from real browsers:

- page load times and **Core Web Vitals**, such as Largest Contentful Paint and Cumulative Layout Shift;
- JavaScript errors and failed HTTP requests;
- breakdowns by browser, device and location.

You set a sampling rate to control cost and volume. RUM shows the problems that only happen for some users, such as a slow region or an old browser.

| | Synthetics canaries | RUM |
|---|---|---|
| Traffic | Scripted, on a schedule | Real users |
| Works with no users | Yes | No |
| Finds | Broken flows, outages | Slow regions, browsers, devices |

## AI workload metrics

AI features need SLOs too. Useful indicators include:

- **Inference latency**, for example Amazon Bedrock invocation latency in CloudWatch.
- **Token usage**, from Bedrock input and output token metrics, which also drives cost.
- **Agent success rate**: the share of agent sessions that finish the task, from traces and your own metrics.
- **Drift**: changes in input data or answer quality over time, for example from Amazon SageMaker Model Monitor.

## Worked example

An online shop defines a request-based SLO in Application Signals: 99.9% of `POST /checkout` requests succeed over 30 days, and a latency SLO of 99% under one second. A burn-rate alarm on a 5-minute window pages the on-call engineer; a 1-hour window opens a ticket. A Synthetics canary runs the checkout flow every five minutes with a test card. RUM shows that the ten-second checkouts come from one country, where a third-party script loads slowly, and the team defers that script.

## Try it

1. In the CloudWatch console, open **Synthetics Canaries** from the navigation pane, choose **Create canary**, and choose the **Heartbeat monitoring** blueprint.
2. Set the URL to `https://example.com`, a schedule of once an hour, and keep the defaults for the artifacts bucket.
3. Run it, then open the run to see the screenshot, timings and the success metric.
4. Clean up: stop and delete the canary (including its Lambda function when asked), and empty and delete the artifacts bucket if you no longer need it, and delete the IAM role and policy the console created (names start with `CloudWatchSyntheticsRole-` and `CloudWatchSyntheticsPolicy-`) and the canary's log group (`/aws/lambda/cwsyn-<canary name>`).

## Exam tips

- "Measure what users experience, with targets and error budgets" points to **SLOs in Application Signals**.
- "Detect failures when there is no traffic" points to **Synthetics canaries**.
- "Page performance by browser and location for real users" points to **CloudWatch RUM**.
- Standard instrumentation across many teams points to **ADOT**.

## Key terms

- **SLI / SLO:** a user-facing measurement, and a target for it over a period.
- **Error budget:** the amount of failure the SLO allows.
- **Burn rate:** how quickly the error budget is being used.
- **Canary:** a scheduled script that tests an endpoint or flow like a user.
- **Core Web Vitals:** standard measures of page loading, interactivity and visual stability.
