# Safe operational automation: circuit breakers, bulkheads, backoff, load shedding and quotas

A payment provider slows down for two minutes. Every checkout service retries immediately, three times, so the provider now receives four times its normal traffic and slows down further. Threads pile up waiting, the checkout service runs out of connections, and the product catalogue, which shares the same pool, fails too. An automated runbook then restarts instances across every zone at once. Most of the damage came from the system's own reactions.

## Retries with exponential backoff and jitter

- **Exponential backoff**: wait longer after each failed attempt, for example 0.2, 0.4, 0.8 seconds, up to a cap.
- **Jitter**: add randomness to each wait, so thousands of clients don't retry at the same moment.
- **Limit attempts**, and retry only errors that can succeed later (timeouts, throttling), not errors such as invalid input.
- **Retry budgets**: allow retries only while they are a small share of total calls. AWS SDKs already use backoff with jitter and, in standard retry mode, a retry quota that stops retrying when many calls are failing.
- Retry at **one layer** only. Retries at every layer of a call chain multiply.

```python
import random
import time

class TransientError(Exception):
    pass

def call_with_retries(call, max_attempts=4, base=0.2, cap=5.0):
    for attempt in range(max_attempts):
        try:
            return call()
        except TransientError:
            if attempt == max_attempts - 1:
                raise
            time.sleep(random.uniform(0, min(cap, base * 2 ** attempt)))
```

## Circuit breakers

A **circuit breaker** stops calling a dependency that is failing:

- **Closed**: calls flow normally while failures are counted.
- **Open**: after too many failures, calls fail fast (or use a fallback) without reaching the dependency.
- **Half-open**: after a pause, a few trial calls test whether it has recovered.

Failing fast frees threads and connections, and gives the dependency room to recover.

The **Amazon ECS deployment circuit breaker** applies the same idea to deployments: if new tasks keep failing to reach a steady state, ECS stops the deployment and can **roll back** to the last completed one automatically.

## Bulkheads

A ship's hull is split into compartments, so one leak doesn't sink the ship. **Bulkheads** split resources so one failure stays contained:

- Separate **connection pools or thread pools** per dependency.
- Separate **queues** per customer tier or workload type.
- **AWS Lambda reserved concurrency**: reserving concurrency for a function both guarantees it capacity and caps it, so one function can't use all of the account's concurrency.
- Separate **accounts** or **cells** (independent copies of the stack, each serving a subset of customers) for the strongest isolation.

## Rate limits and load shedding

- **Amazon API Gateway throttling** limits requests at the account, stage and method level, and **usage plans** set rates and quotas per API key. Excess requests get HTTP 429.
- **Load shedding** means rejecting work early, quickly and cheaply when a service is overloaded, instead of accepting everything and timing out on all of it. Shed low-priority work first.

## Static stability

A **statically stable** system keeps working through a failure **without needing to change anything**: no scaling, no new instances, no control-plane API calls. For example, if a service runs in three Availability Zones and must survive losing one, each zone holds enough capacity to carry half the load. Recovery then relies on the **data plane** (running instances, health checks, routing), not the **control plane** that launches resources.

## Capacity and Service Quotas

Every AWS account has **quotas**, such as concurrent Lambda executions or running EC2 instances. During a failure or a traffic spike, a quota can block your recovery.

- **Service Quotas** shows applied values and lets you **request increases** ahead of need. **Quota request templates** in AWS Organizations apply requests to new accounts automatically.
- Many quotas publish **usage metrics** to CloudWatch. Create **CloudWatch alarms on quota utilization**, for example at 80%, so you ask for more before you hit the limit.
- Include quota checks in DR plans: the recovery Region needs the same quotas as the primary.

## Automated runbooks

- An **Amazon EventBridge** rule matches an event or alarm state change and starts an **AWS Systems Manager Automation** runbook.
- **Rate control** runs the runbook on a few targets at a time (concurrency) and stops when errors pass a threshold, so automation never restarts every instance at once.
- The **`aws:approve`** step pauses for a named approver before risky actions.
- **AWS Systems Manager Incident Manager** has been used to coordinate response with response plans, contacts and runbooks, but it has not been open to new customers since November 2025. For new designs, AWS suggests **Systems Manager OpsCenter** for operational issues and partner tools for paging; check the current documentation.

## Worked example

The checkout service is redesigned:

1. Calls to the payment provider use backoff with jitter, at most three attempts, in one layer only.
2. A circuit breaker opens after repeated failures and shows a "payment delayed" message instead of hanging.
3. The catalogue has its own connection pool and its own Lambda reserved concurrency.
4. API Gateway throttles each partner through usage plans; the service sheds recommendation calls first under load.
5. Each of three zones has capacity for half the peak.
6. A CloudWatch alarm on Lambda concurrency usage at 80% warns the team.
7. An EventBridge rule starts an Automation runbook that restarts unhealthy instances one at a time, stopping after two errors, with approval in production.

## Try it

1. In AWS CloudShell, list Lambda quotas: `aws service-quotas list-service-quotas --service-code lambda --query 'Quotas[].[QuotaName,Value]' --output table`.
2. In the **Service Quotas** console, open **AWS Lambda > Concurrent executions** and look at the utilization view and the option to create a CloudWatch alarm. Create one at 80% if you like.
3. Clean up: delete the alarm in the CloudWatch console if you created one.

## Exam tips

- Retry storms point to **exponential backoff with jitter** and limited attempts.
- A failing deployment that should roll back by itself points to the **ECS deployment circuit breaker**.
- One function starving others points to **Lambda reserved concurrency** as a bulkhead.
- Surviving an AZ loss without scaling points to **static stability**; avoiding quota surprises points to **Service Quotas alarms**.

## Key terms

- **Jitter:** random variation added to retry waits.
- **Circuit breaker:** a switch that stops calls to a failing dependency for a while.
- **Bulkhead:** isolation that keeps one failure from spreading.
- **Load shedding:** rejecting excess work early to protect the rest.
- **Static stability:** surviving a failure without changing the system.
