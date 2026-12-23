# Testing at scale: load tests, performance benchmarks, CloudWatch Synthetics canaries and exit codes

A release passes every unit and integration test on Friday. On Monday morning, ten times the usual number of users sign in at once, response times climb past five seconds, and the checkout page starts timing out. Nothing in the pipeline was wrong. It just never asked how the application behaves under real load, or whether the live site still works from a user's point of view.

## Load and stress tests

- A **load test** checks that the application meets its targets at the expected peak, for example 2,000 requests a second with a p95 latency under 300 ms.
- A **stress test** pushes past the peak to find the breaking point and see how the system fails and recovers.
- A **soak test** holds a steady load for hours to find memory leaks and slow resource exhaustion.

Common tools are k6, Apache JMeter, Locust and Gatling. On AWS you can run them in AWS CodeBuild for modest loads, or use **Distributed Load Testing on AWS**, an AWS Solution that runs many load generators as containers on AWS Fargate and collects the results. Large tests need a production-like environment, quota increases arranged in advance, and agreement from whoever owns the systems you will hit.

## Performance as a gate

A load test becomes a pipeline gate when it compares results with a baseline:

- Measure percentiles (p95, p99), throughput and error rate, not averages.
- Store the baseline from the last good release.
- Fail the stage when latency or errors regress beyond a tolerance.

Most load tools can exit with a non-zero code when a threshold is missed. In k6, thresholds such as `http_req_duration: ['p(95)<300']` make the run fail, so the CodeBuild action fails and the pipeline stops.

## Synthetic monitoring with CloudWatch Synthetics

**Amazon CloudWatch Synthetics** runs **canaries**: small scripts (Node.js, Python or Java, using a browser or plain HTTP) that act like a user on a schedule, every minute if you like. Blueprints cover heartbeat checks, API checks, broken link checks, visual monitoring and multi-step user interface workflows. Each run stores screenshots, HAR files and logs in Amazon S3 and publishes CloudWatch metrics such as `SuccessPercent` and `Duration`.

Canaries help in two places:

- **After a deployment**: run the canary as a test step, or alarm on its `SuccessPercent`. The same alarm can make AWS CodeDeploy or a CodePipeline stage condition roll the release back.
- **All the time in production**: a canary notices that the login page is broken before customers report it.

Amazon CloudWatch RUM (real-user monitoring) adds the other view: timings and errors from real users' browsers.

## Health from exit codes

Automation decides "healthy or not" from exit codes everywhere:

- Test runners and load tools exit non-zero on failure, which fails a CodeBuild phase.
- An AWS CodeDeploy `ValidateService` hook script that exits non-zero fails the deployment and can trigger a rollback.
- A container health check command (`curl -f http://localhost:8080/health || exit 1`) that exits non-zero marks the container unhealthy, and Amazon ECS replaces it.

So write health scripts that check something real (a dependency, a key page) and exit with the right code.

## Try it

1. In the CloudWatch console, open **Application Signals > Synthetics Canaries** (or **Synthetics** in older consoles) and choose **Create canary**.
2. Use the **Heartbeat monitoring** blueprint against `https://example.com` with a 5-minute schedule.
3. Wait for two runs and look at the screenshot, the `SuccessPercent` metric and the run log.
4. Clean up: delete the canary, its Lambda function and layers if they remain, its IAM role and its S3 artifacts.

## Exam tips

- "Detect that the website is broken before users do" or "test an API endpoint every minute": **CloudWatch Synthetics canaries**.
- "Run a large-scale load test from many generators": **Distributed Load Testing on AWS** (containers on Fargate).
- A canary or latency alarm can drive **automatic rollback** in CodeDeploy or a pipeline stage condition.
- Health decisions in pipelines, hooks and containers come from **exit codes**.

## Key terms

- **Canary (Synthetics)**: a scheduled script that checks an endpoint or user journey.
- **Percentile latency**: the response time that a given share of requests stays under, such as p95.
- **Baseline**: a known good set of measurements to compare against.
- **Soak test**: a long, steady load test to find slow failures.
