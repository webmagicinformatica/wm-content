# Optimizing applications: concurrency, compute sizing, connection pooling and messaging

During a sale, an order pipeline slows to a crawl. Someone doubles the Lambda memory, then the database runs out of connections and things get worse. Optimizing works the other way round: **measure first**, find the one real bottleneck, change one thing, and measure again.

## Find the bottleneck

Useful CloudWatch metrics:

- **Lambda**: `Duration`, `Errors`, `Throttles`, `ConcurrentExecutions`, and for stream sources `IteratorAge` (how far behind the consumer is);
- **SQS**: `ApproximateAgeOfOldestMessage` and `ApproximateNumberOfMessagesVisible` (a backlog building up);
- **API Gateway**: `Latency` vs `IntegrationLatency` (time in the gateway vs in your backend);
- **DynamoDB**: throttled requests and consumed capacity.

**Lambda Insights** adds memory, CPU and network per function; **Container Insights** does the same for ECS and EKS. Traces show which downstream call is slow.

## Lambda: memory, concurrency and batching

- **Memory** also sets CPU. A CPU-bound function often runs faster **and** cheaper with more memory; measure with different settings (the open-source Lambda Power Tuning tool automates this).
- **Provisioned concurrency** keeps environments initialised for latency-sensitive paths, removing cold starts (at a cost). **SnapStart** reduces cold starts for supported runtimes.
- **Reserved concurrency** caps a function so it can't overwhelm a database or use all the account's concurrency.
- For queue and stream consumers, raise **batch size** and use a **batching window** to process more per invocation; for Kinesis, a **parallelization factor** processes a shard with several concurrent batches.

## Containers and instances

**Target tracking** scaling keeps a metric near a target: ECS service CPU at 60%, or requests per target on an Application Load Balancer. Choose instance or task sizes with **AWS Compute Optimizer**, and consider **Graviton** (arm64) for better price performance.

## Connection pooling and reuse

- Create **SDK clients and database connections outside the handler**, so they're reused across invocations in the same environment.
- Keep HTTP **keep-alive** on (the current SDKs do), and use connection pools in long-running services.
- Many short-lived Lambda functions connecting to a relational database exhaust its connections. **Amazon RDS Proxy** pools and shares connections, and handles failover.

## Messaging patterns

- **Batch** sends, receives and deletes (up to 10 messages per call for SQS).
- Use **long polling** (`WaitTimeSeconds` up to 20) to cut empty receives.
- **Fan out** with SNS or EventBridge to several queues instead of calling services one after another.
- Use **FIFO** queues only when order matters; standard queues scale further.
- Put a queue in front of a fragile dependency to **smooth bursts**, and let consumers work through it at a rate the dependency can handle.

## Health checks


Healthy instances keep performance steady: load balancer **target health checks**, ECS container **health checks**, Kubernetes **liveness and readiness probes**, and **Route 53 health checks** for failover between endpoints. Make health checks cheap and honest, so a struggling instance is replaced before users notice: check the app's real dependencies only where a failure means the instance should leave service.

## Worked example

The dashboard shows `ApproximateAgeOfOldestMessage` climbing, consumer `Duration` normal, and RDS connection errors. The fixes, one at a time: create the database client outside the handler and add **RDS Proxy** (connection errors stop), set **reserved concurrency** to 50 so the database isn't flooded, and raise **batch size** to 10 with a 2-second window. The queue age flattens within minutes.

## Try it

1. Create a CPU-heavy Python function (for example, hashing a string 200,000 times) and run it at 128 MB, 512 MB and 1,769 MB.
2. Compare `Duration` and the billed cost per invocation for each setting.
3. Clean up: delete the function and its log group.

## Exam tips

- Cold starts on a latency-critical path: **provisioned concurrency** (or SnapStart where supported).
- Protect a database from a burst of functions: **reserved concurrency** and **RDS Proxy**.
- Stream consumer falling behind (rising **IteratorAge**): bigger batches, parallelization factor, more shards.
- Reuse clients and connections by initialising them **outside the handler**.

## Key terms

- **IteratorAge**: how old the last record read from a stream was.
- **Provisioned / reserved concurrency**: pre-warmed environments / a concurrency cap and guarantee.
- **RDS Proxy**: a managed database connection pool.
- **Target tracking**: scaling to hold a metric at a target value.
