# Durable workflows: AWS Step Functions and Lambda durable functions

A loan application goes through six steps: check identity, pull a credit score, calculate an offer, wait for a person to approve it, sign the contract, and pay out. The approval can take three days. If a server restarts on day two, the workflow must not start again from step one and pull a second credit score. It must **remember** what is done and continue. That property is called **durable execution**.

## What durable execution means

A durable workflow records the result of each completed step. After a failure or a long pause, it resumes from where it stopped instead of repeating work. It also handles **retries** with backoff, **timeouts**, and **waits** that last hours or days without holding a server running.

On AWS there are two main ways to build one: **AWS Step Functions** and **Lambda durable functions**.

## AWS Step Functions

Step Functions runs **state machines** defined in Amazon States Language and drawn in Workflow Studio. Each state calls a service (Lambda, ECS, DynamoDB, Amazon Bedrock and hundreds more through SDK integrations), makes a choice, waits or runs branches in parallel.

| | Standard workflows | Express workflows |
|---|---|---|
| Execution semantics | Exactly-once workflow execution | At-least-once (asynchronous) or at-most-once (synchronous) |
| Maximum duration | Up to one year | Up to five minutes |
| Pricing | Per state transition | Per request and duration |
| Best for | Long-running, auditable business processes | High-volume, short event processing |

Useful patterns:

- **Retry and Catch** on any task, with exponential backoff.
- The **saga pattern:** if a later step fails, run compensating steps that undo the earlier ones (refund the payment, release the reservation).
- **Wait for a callback** (`.waitForTaskToken`): the workflow pauses until an external system, or a person, returns the task token. This is the standard way to add a human approval.
- **Distributed Map** to process millions of items, such as objects in an S3 bucket, in parallel.

## Lambda durable functions

**Lambda durable functions** let developers write the same kind of workflow as ordinary code inside one Lambda function, using the durable execution SDK.

- You mark units of work as **steps**. The SDK **checkpoints** each step's result.
- When the function resumes after a wait or a failure, it **replays** the code from the beginning, but skips completed steps and uses their stored results.
- **Waits** and **callbacks** suspend the function, so it isn't running while it waits.
- Each invocation still has the normal 15-minute Lambda limit, but the whole durable execution can last **up to one year**.
- Because of replay, the code must be **deterministic**: the same inputs must take the same path, and anything random or time-based belongs inside a step.
- Durable execution is chosen when you create the function.

In Python, a step is a function marked with `@durable_step`, and the handler is marked with `@durable_execution`:

```python
@durable_step
def get_score(step_context: StepContext, applicant: str) -> int:
    return credit_bureau.score(applicant)

@durable_execution
def handler(event: dict, context: DurableContext) -> dict:
    score = context.step(get_score(event["applicant"]))
    offer = context.step(make_offer(score))
    context.wait(Duration.from_minutes(30), name="cooling-off")
    return context.step(pay_out(offer))
```

Pass data between steps by **returning** it from the step, as `score` is here. A variable changed inside a step is lost on replay; a returned value is restored from the checkpoint. Durable operations such as steps and waits are metered on top of normal Lambda usage.

## Choosing between them

- **Step Functions** when the workflow coordinates many AWS services, when non-developers need to see and audit it visually, or when the execution history itself is valuable evidence.
- **Lambda durable functions** when one team wants the workflow in code, tested and versioned with the rest of the application, in a familiar programming model.
- **Express workflows** for high-volume, short processing where at-least-once is acceptable.

Cost differs too: Standard workflows are priced per state transition, Express per request and duration, and durable functions as Lambda usage plus metered durable operations; check the current pricing pages.

## A worked example

The lender builds the approval flow as a Standard workflow: each step has Retry with backoff, a `.waitForTaskToken` state sends the offer to a loan officer and waits up to three days, and a Catch on the payout runs compensating steps. A separate high-volume flow that enriches clickstream events runs as an Express workflow.

## Try it

1. Open the Step Functions console and choose **Create state machine**, then the **Blank** template.
2. Add a **Wait** state of 10 seconds and a **Pass** state, choose **Standard**, and create it with a new role.
3. Start an execution and watch the graph and the event history.
4. Clean up: delete the state machine and its IAM role (a few state transitions cost a fraction of a cent).

## Exam tips

- Long-running (days to a year), auditable workflows: **Step Functions Standard**.
- High-volume, under five minutes: **Express**.
- Human approval: **`.waitForTaskToken`**.
- Undoing completed steps after a failure: the **saga pattern** with Catch.
- Workflow as code in one function, up to one year: **Lambda durable functions**.

## Key terms

- **Durable execution:** a workflow that remembers completed steps and resumes after failures or waits.
- **Checkpoint and replay:** storing step results, then rerunning code while skipping completed steps.
- **Saga pattern:** compensating actions that undo earlier steps when a later one fails.
- **Task token:** the value Step Functions hands out when it waits for a callback.
