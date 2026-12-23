# Scaling containers and serverless: ECS capacity providers, Karpenter, Lambda concurrency and DynamoDB auto scaling

A marketing email goes out and traffic jumps tenfold in two minutes. Your containers add tasks, your Lambda functions start more copies, and your DynamoDB table raises its capacity. Then one part stops growing and starts returning errors. Most managed services scale on their own, but each has its own scaler, its own settings and its own limits. To keep up with a spike you need to know all three, and how to find the one that is holding everything back.

## Amazon ECS: two layers

- **Service Auto Scaling** changes the number of **tasks** in a service. It uses Application Auto Scaling, usually with target tracking on average CPU, average memory or ALB requests per target.
- **Capacity providers** look after the **instances** the tasks run on. With **managed scaling** on, ECS scales the underlying Auto Scaling group so there is room for the tasks it needs to place.
- **AWS Fargate** removes the instance layer: each task gets its own compute, so you only scale tasks.

## Amazon EKS: pods and nodes

- The **Horizontal Pod Autoscaler** (HPA) changes the number of pod replicas from metrics such as CPU.
- **Karpenter** or the **Cluster Autoscaler** adds nodes when pods cannot be scheduled. Karpenter picks instance types to fit the waiting pods and removes nodes that are no longer needed.
- **EKS Auto Mode** manages the nodes for you, using Karpenter-based scaling that AWS runs.

## AWS Lambda: concurrency

Concurrency is the number of requests a function is handling at the same moment. Lambda scales each function by up to 1,000 concurrent executions every 10 seconds, until it reaches the account's concurrency quota for the Region. Beyond that, requests are **throttled**: synchronous callers get a throttling error, and asynchronous events are retried.

- **Reserved concurrency** sets aside part of the account's pool for one function and also caps that function, which protects downstream systems such as a database.
- **Provisioned concurrency** keeps a number of execution environments initialised, so requests do not wait for cold starts. It costs money while it is configured.
- The account quota has a default value that you can ask to raise through Service Quotas.

## Amazon DynamoDB

- **On-demand** mode scales reads and writes automatically, with no capacity planning.
- **Provisioned** mode with **auto scaling** adjusts read and write capacity to keep consumed capacity near a **target utilization** that you set.
- Neither fixes a **hot partition**: if most traffic hits one partition key, that partition reaches its own limits while the table as a whole looks idle. The fix is a key design that spreads traffic, for example by adding a suffix to busy keys.

## Relational databases and front doors

- **Amazon RDS storage auto scaling** grows storage when free space runs low, up to a maximum you set.
- **Aurora replica auto scaling** adds or removes Aurora Replicas based on a metric such as average CPU or connections.
- **Aurora Serverless v2** scales database capacity in **Aurora capacity units (ACUs)** between a minimum and maximum you choose.
- **Amazon API Gateway** has throttling limits per account, stage, method and usage plan, and an optional cache to serve repeated requests.
- An **Amazon SQS** queue between a front end and a worker absorbs bursts, so the worker can scale at its own pace.

## Finding the bottleneck

When something does not scale, look for the signal that names the limit:

- **Throttling metrics**: Lambda `Throttles`, DynamoDB `ThrottledRequests`, API Gateway `429` errors.
- **Queue age**: SQS `ApproximateAgeOfOldestMessage` growing means consumers are too slow.
- **Pending work**: ECS tasks stuck in `PROVISIONING` or `PENDING`, EKS pods in `Pending`.
- **Service quotas**: compare usage with the quota in the Service Quotas console, and request an increase.

## A worked example

An orders API runs on Lambda behind API Gateway and writes to DynamoDB in on-demand mode. A web front end runs on ECS. During a sale, the Lambda `Throttles` metric rises while DynamoDB shows no throttling. The account's concurrency quota is the limit, because another busy function is using most of it. The team gives the orders function reserved concurrency, adds provisioned concurrency on its live alias for the expected peak, and requests a higher quota.

```bash
aws lambda put-function-concurrency \
  --function-name orders-api \
  --reserved-concurrent-executions 200

aws lambda put-provisioned-concurrency-config \
  --function-name orders-api --qualifier live \
  --provisioned-concurrent-executions 50
```

The ECS front end registers its service as a scalable target between 2 and 20 tasks, ready for a target tracking policy:

```bash
aws application-autoscaling register-scalable-target \
  --service-namespace ecs --scalable-dimension ecs:service:DesiredCount \
  --resource-id service/web-cluster/web --min-capacity 2 --max-capacity 20
```

## Try it

1. Create a small Lambda function in the console.
2. On **Configuration > Concurrency**, set reserved concurrency to `1`.
3. Invoke it several times at once (for example from two browser tabs with a test event that sleeps a few seconds) and look for throttles in the **Monitor** tab.
4. Clean up: delete the function and its log group.

## Exam tips

- ECS tasks scale with **Service Auto Scaling**; EC2 capacity for them scales with **capacity providers and managed scaling**.
- Pods `Pending` because no node fits: **Karpenter** or the Cluster Autoscaler, or EKS Auto Mode.
- Cold starts on a latency-sensitive function: **provisioned concurrency**; protecting a downstream database: **reserved concurrency** as a cap.
- DynamoDB throttling on one key with spare table capacity is a **hot partition**; fix the key design.
- Unexplained throttling across many functions: check the **account concurrency quota**.

## Key terms

- **Capacity provider**: an ECS link between a cluster and the capacity its tasks run on.
- **Concurrency**: requests a Lambda function handles at the same time.
- **Hot partition**: one partition receiving far more traffic than the others.
- **ACU**: Aurora capacity unit, the measure of Aurora Serverless v2 capacity.
