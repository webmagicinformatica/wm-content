# Lambda concurrency and performance: scaling, reserved and provisioned concurrency, and memory tuning

A marketing email goes out and traffic jumps. Your AWS Lambda function scales out in seconds, and then the database behind it falls over under a thousand connections. Or the opposite: a checkout function scales fine, but its first requests after a quiet night are slow. Both come down to **concurrency**: how many copies of your function run at once, and how ready they are.

## What concurrency means

**Concurrency** is the number of requests your function is handling at the same moment. Each execution environment handles one request at a time (Lambda Managed Instances are the exception), so concurrency equals the number of busy environments. A quick estimate:

> concurrency = requests per second × average duration in seconds

100 requests per second at 0.5 seconds each needs about 50 concurrent environments. Halve the duration and you halve the concurrency.

## Limits on scaling

- **Account quota**: by default, all the functions in an account share **1,000 concurrent executions per Region**. It is a soft quota; you can ask for more in Service Quotas.
- **Scaling rate**: each function can add up to **1,000 concurrent executions every 10 seconds**, until it reaches the account limit.

## Throttling

When a request would go over a limit, Lambda **throttles** it:

| Invocation | What happens |
|---|---|
| Synchronous | the caller gets **429 TooManyRequestsException** and must retry |
| Asynchronous | Lambda keeps the event and **retries** it, for up to the maximum event age |
| Event source mapping | Lambda **slows down** polling; messages wait in the queue or stream |

The CloudWatch metric `Throttles` counts them; `ConcurrentExecutions` shows how close you are.

## Reserved concurrency

**Reserved concurrency** sets aside part of the account's pool for one function. It does two things:

- **Guarantees** the function can always reach that number, whatever other functions do.
- **Caps** it at that number, which **protects downstream systems**: a function reserved at 20 never opens more than 20 database connections.

Setting it to **0** stops the function from running at all, which is a quick emergency brake. Reserved concurrency costs nothing extra.

## Provisioned concurrency

**Provisioned concurrency** keeps a number of execution environments **initialised and waiting**, so requests up to that number never see a cold start.

- It is set on a **published version or an alias**, not on `$LATEST`.
- You **pay for it** while it is configured, whether it is used or not.
- **Application Auto Scaling** can change it on a schedule (more at 9 am) or by target tracking on utilisation.

Use it for latency-sensitive paths such as a checkout API.

## Lambda SnapStart

**Lambda SnapStart** works for **Java, Python and .NET** functions. When you publish a version, Lambda runs the init phase once, takes a **snapshot** of the initialised memory and disk, and starts new environments from that snapshot. Cold starts get much shorter, often without the cost of provisioned concurrency. It applies to published versions, and code that must be unique per environment (random seeds, connections) should be refreshed after restore with runtime hooks. Check the current documentation for supported runtime versions.

## Memory tuning

Lambda gives CPU in proportion to memory, and you pay for memory × duration. So more memory can be **faster and cheaper**: if doubling memory more than halves the duration, the bill goes down.

- The open-source **AWS Lambda Power Tuning** tool runs your function at several memory sizes and charts speed against cost.
- **CloudWatch Lambda Insights** shows memory, CPU and network use per function.
- AWS Compute Optimizer can also recommend memory sizes.

## Lambda Managed Instances

For steady, high-volume work, **Lambda Managed Instances** run functions on Amazon EC2 capacity that Lambda manages for you; check the current documentation for how it is billed and configured.

## Worked example

```python
import boto3
lam = boto3.client("lambda")

# cap the orders worker at 20, to protect the database
lam.put_function_concurrency(FunctionName="orders-worker",
                             ReservedConcurrentExecutions=20)

# keep 10 environments warm for the checkout API's live alias
lam.put_provisioned_concurrency_config(FunctionName="checkout-api",
                                       Qualifier="live",
                                       ProvisionedConcurrentExecutions=10)
```

## Try it

1. Create a Python function `dev-conc` that sleeps for 10 seconds, with a 15-second timeout.
2. Under **Configuration > Concurrency**, set reserved concurrency to **1**. If the console refuses, your account's concurrency quota is too low to reserve any; skip steps 2 and 3.
3. In two AWS CloudShell tabs, run `AWS_MAX_ATTEMPTS=1 aws lambda invoke --function-name dev-conc out.json` within a few seconds of each other (without the variable, the CLI retries the throttle for you); one fails with `TooManyRequestsException`.
4. Clean up: delete the function and its log group. (Don't try provisioned concurrency in a practice account: it is billed while configured.)

## Exam tips

- Concurrency = requests per second × duration; the default account quota is 1,000 per Region and can be raised.
- Reserved concurrency guarantees and caps a function (0 stops it); it protects downstream resources and costs nothing extra.
- Provisioned concurrency removes cold starts on a version or alias and is billed while configured; SnapStart cuts them for Java, Python and .NET.
- More memory means more CPU and can lower cost by shortening duration.

## Key terms

- **Concurrency**: requests being handled at the same moment.
- **Throttle**: a request refused because a concurrency limit was reached.
- **Reserved concurrency**: a guaranteed and capped share of the account pool.
- **Provisioned concurrency**: pre-initialised environments that avoid cold starts.
