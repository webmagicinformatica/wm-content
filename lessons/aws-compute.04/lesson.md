# AWS Lambda: functions, triggers, scaling and limits

A user uploads a photo and a thumbnail should appear a moment later. A server running all day for uploads that arrive a few times an hour wastes money and still needs patching. **AWS Lambda** runs your code only when an event happens, scales automatically and charges only while the code runs.

## Events trigger functions

A function is your code plus a **handler** that receives an event. Common triggers:

| Source | Event | Invocation |
|---|---|---|
| Amazon API Gateway, Application Load Balancer | An HTTP request | Synchronous |
| Amazon S3 | An object created or deleted | Asynchronous |
| Amazon SNS, Amazon EventBridge | A message, a schedule or an event | Asynchronous |
| Amazon SQS, DynamoDB Streams, Kinesis | Batches of messages or records | Lambda polls the source (event source mapping) |

## Memory, timeout and cost

- **Memory**: 128 MB to 10,240 MB. **CPU is allocated in proportion to memory**, so a compute-heavy function often runs faster, and sometimes costs less, with more memory.
- **Timeout**: up to **15 minutes** (900 seconds) per invocation, a hard limit.
- **Pricing**: per request plus duration in **GB-seconds** (memory times run time). No invocations means no compute charge. Check the current pricing page.

## Scaling and concurrency

- **Concurrency** is the number of copies running at the same moment. Lambda adds copies as events arrive, up to a Regional account limit shared by all functions (you can request an increase).
- **Reserved concurrency** sets aside part of that limit for one function: it **guarantees** capacity and also **caps** the function, which protects downstream systems. It has no extra charge.
- **Provisioned concurrency** keeps a number of execution environments initialised, removing **cold starts** (the start-up delay of a new copy) for latency-sensitive workloads. It has an extra charge.

## Synchronous vs asynchronous invocation

| | Synchronous | Asynchronous |
|---|---|---|
| Callers | API Gateway, ALB, direct SDK calls | S3, SNS, EventBridge |
| Behaviour | Caller waits for the result | Lambda queues the event and returns immediately |
| Retries | The caller decides | Lambda retries failed runs up to two more times |
| Failed events | Error returned to the caller | Sent to an **on-failure destination** or a **dead-letter queue** (SQS or SNS) |

Destinations can also record successes. For SQS triggers, failed messages return to the queue and can move to the queue's own dead-letter queue.

## Lambda in a VPC

By default a function can reach public endpoints but not private resources. To reach a private RDS database or ElastiCache cluster, attach the function to **private subnets and a security group**. A function in a VPC then needs a NAT gateway for internet access, or VPC endpoints for AWS services.

Many concurrent copies can exhaust database connections. **Amazon RDS Proxy** pools and shares connections, so the database sees a small, steady number however far the function scales. It also speeds up failover.

## When Lambda does not fit

- Jobs longer than **15 minutes**: use containers on AWS Fargate, AWS Batch, or AWS Step Functions to break the work into steps.
- **Steady, high load** around the clock: containers or EC2 are often cheaper, because you pay for capacity rather than per request.
- **Special hardware** such as GPUs, or very large local storage: use EC2.

## Worked example

A photo service stores uploads in S3. An S3 event invokes a resize function (1,024 MB, 60-second timeout) asynchronously; failures go to an SQS dead-letter queue that the team monitors. The thumbnail metadata is written to a private RDS database through RDS Proxy, with the function attached to two private subnets. Reserved concurrency of 100 protects the database during bursts, and the public API that lists thumbnails uses provisioned concurrency to avoid cold starts at peak times.

## Try it

1. In the Lambda console in `us-east-1`, choose **Create function > Author from scratch**. Name: `lab-hello`, Runtime: the latest Python.
2. Choose **Test**, create a test event with the default template and run it. The result shows the response, duration and billed duration.
3. Under **Configuration > General configuration**, change memory to 512 MB and run the test again; compare the duration.
4. Clean up: **Actions > Delete function**, and delete its log group `/aws/lambda/lab-hello` in CloudWatch Logs.

## Exam tips

- "Runs longer than 15 minutes" rules out Lambda.
- "Too many database connections from Lambda" points to RDS Proxy.
- "Avoid cold starts" points to provisioned concurrency; "limit a function's concurrency" points to reserved concurrency.
- "Capture failed asynchronous events" points to on-failure destinations or a dead-letter queue.

## Key terms

- **Handler**: the function in your code that Lambda calls with the event.
- **Concurrency**: the number of function copies running at once.
- **Cold start**: the delay while a new execution environment initialises.
- **Event source mapping**: Lambda polling a queue or stream and invoking the function with batches.
- **RDS Proxy**: a managed database connection pool.
