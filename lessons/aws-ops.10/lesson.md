# Monitoring containers, serverless and AI workloads: Prometheus, Grafana, Application Signals and X-Ray

A team runs microservices on Amazon EKS, a few AWS Lambda functions and a chatbot that calls Amazon Bedrock. Each part already produces metrics, logs or traces, but in different shapes. Operators are asked to pick the right AWS service for each, and to know which question each one answers.

## Metrics, logs and traces

- **Metrics** answer "how much and how often": requests, errors, latency, CPU.
- **Logs** answer "what exactly happened": the error message, the request ID.
- **Traces** answer "where did the time go": the path of one request through several services.

## Amazon Managed Service for Prometheus

Many Kubernetes teams already use **Prometheus**, the open-source metrics system, and its query language PromQL. **Amazon Managed Service for Prometheus** is a Prometheus-compatible metrics store that AWS runs and scales for you.

- You create a **workspace**, then send metrics to it with an **AWS managed collector** (an agentless scraper for Amazon EKS), the AWS Distro for OpenTelemetry, or Prometheus **remote write**.
- You query it with PromQL, and it supports alerting rules and an alert manager that can send to Amazon SNS.
- Access is controlled with IAM; data is encrypted.

Use it when the workload already speaks Prometheus, especially on EKS and ECS.

## Amazon Managed Grafana

**Amazon Managed Grafana** runs Grafana workspaces for dashboards. It connects to many **data sources**: Amazon CloudWatch, Amazon Managed Service for Prometheus, AWS X-Ray, Amazon OpenSearch Service, Amazon Athena and others. Users sign in with **IAM Identity Center** or a SAML identity provider. Use it when teams want Grafana dashboards across several sources and accounts.

## Serverless: AWS Lambda

Lambda publishes metrics to CloudWatch automatically: `Invocations`, `Errors`, `Duration`, `Throttles`, `ConcurrentExecutions` and, for stream sources, `IteratorAge`. Function output goes to a CloudWatch Logs log group, by default `/aws/lambda/<function-name>`.

- **Lambda Insights** adds system-level metrics such as memory use and cold starts, through a Lambda extension.
- Tracing with **AWS X-Ray** shows time spent inside the function and in the services it calls.
- A growing `Throttles` count means the function hit its concurrency limit; `IteratorAge` growing means it falls behind a stream.

## Traces: AWS X-Ray and CloudWatch Application Signals

**AWS X-Ray** collects traces: each request becomes a trace made of segments, and a **service map** (trace map) shows services and the errors and latency between them. Applications send trace data through the AWS Distro for OpenTelemetry or the X-Ray SDKs.

**CloudWatch Application Signals** builds on this. It discovers services automatically (on EKS, ECS, EC2 and Lambda), shows standard metrics such as call volume, availability, latency and errors per service and operation, and lets you set **service level objectives (SLOs)** with alarms on them.

## AI workloads: Amazon Bedrock

Generative AI applications are workloads like any other:

- Amazon Bedrock publishes runtime metrics to CloudWatch in the `AWS/Bedrock` namespace, such as `Invocations`, `InvocationLatency`, `InvocationClientErrors`, `InvocationThrottles` and input and output token counts.
- **Model invocation logging** (off by default) records the prompt, the response and metadata to CloudWatch Logs or Amazon S3, which helps with troubleshooting and audits. Treat those logs as sensitive data.
- Throttling and latency alarms work as on any other metric.

## Which tool answers which question

| Question | Tool |
|---|---|
| Is the cluster healthy, in PromQL? | Amazon Managed Service for Prometheus |
| One dashboard over many sources | Amazon Managed Grafana or CloudWatch dashboards |
| Why is this function slow or throttled? | Lambda metrics, Lambda Insights, X-Ray |
| Which service in the chain adds latency? | X-Ray traces, Application Signals |
| Are model calls failing or throttled? | `AWS/Bedrock` metrics, model invocation logging |

## Try it

1. Open any Lambda function in your account, or create a hello-world function, and invoke it a few times.
2. On its **Monitor** tab, find Invocations, Duration and Errors, then open its log group.
3. Turn on **Active tracing** under configuration and invoke it again; open the X-Ray trace.
4. Clean up: delete the test function and its log group if you created them.

## Exam tips

- Prometheus metrics from EKS go to Amazon Managed Service for Prometheus; Grafana dashboards to Amazon Managed Grafana.
- Lambda throttling shows in the `Throttles` metric; memory detail needs Lambda Insights.
- Request paths across services are traces: X-Ray and Application Signals, with SLOs in Application Signals.
- Bedrock prompts and responses are only logged when model invocation logging is turned on.

## Key terms

- **PromQL**: the Prometheus query language.
- **Workspace**: the container for metrics in Managed Service for Prometheus, or for dashboards in Managed Grafana.
- **Trace**: the record of one request across services, made of segments.
- **SLO**: a target for a service level indicator, such as 99.9% of requests under a latency threshold.
