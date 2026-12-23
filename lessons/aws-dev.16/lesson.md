# AWS Step Functions for developers: state machines, error handling and Standard vs Express

An order needs four steps: validate it, charge the card, reserve stock, and refund the card if the stock isn't there. You could chain Lambda functions that call each other, but then retries, timeouts and the refund logic are spread across code that is hard to follow. **AWS Step Functions** puts the whole flow in one **state machine** that you can read, test and watch run.

## State machines

A state machine is defined in **Amazon States Language (ASL)**, a JSON format, or drawn in **Workflow Studio** in the console. Each step is a **state**, and each run is an **execution** with a full history of what happened.

Data flows from state to state as JSON. You select and shape it with **JSONata** expressions (the newer option) or **JSONPath** fields (`InputPath`, `Parameters`, `ResultPath`, `OutputPath`).

## State types

| State | What it does |
|---|---|
| **Task** | Does work: invokes Lambda, or calls an AWS service directly |
| **Choice** | Branches on the data (`total > 100`) |
| **Parallel** | Runs branches at the same time, waits for all |
| **Map** | Runs the same steps for each item in an array; **distributed** mode handles very large datasets, such as millions of S3 objects |
| **Wait** | Pauses for a time or until a timestamp |
| **Pass** | Passes or reshapes data |
| **Succeed / Fail** | Ends the execution |

## Calling services without Lambda

Task states can call over 200 AWS services through **AWS SDK integrations** (for example `arn:aws:states:::aws-sdk:dynamodb:putItem`), plus optimised integrations for common ones. Fewer "glue" Lambda functions means less code and lower cost.

Three **integration patterns**:

- **Request-response** (default): call and move on.
- **Run a job** (`.sync`): start a job (an ECS task, a Glue job, another state machine) and wait until it finishes.
- **Wait for callback** (`.waitForTaskToken`): pass a **task token** to someone else, for example in an SQS message or an approval email; the workflow pauses until `SendTaskSuccess` or `SendTaskFailure` returns the token. This is how you add **human approval**.

## Error handling: Retry and Catch

Task, Parallel and Map states can declare:

```json
"Retry": [{
  "ErrorEquals": ["States.Timeout", "Lambda.TooManyRequestsException"],
  "IntervalSeconds": 2, "BackoffRate": 2.0, "MaxAttempts": 3
}],
"Catch": [{
  "ErrorEquals": ["States.ALL"],
  "Next": "RefundPayment"
}]
```

**Retry** repeats the state with exponential backoff (`IntervalSeconds`, `BackoffRate`, `MaxAttempts`, optional `MaxDelaySeconds` and jitter). **Catch** sends the execution to a fallback state when retries are used up. `States.ALL` matches any error; list specific errors first. Set `TimeoutSeconds` on tasks so a stuck call fails instead of waiting forever.

## Standard vs Express workflows

| | Standard | Express |
|---|---|---|
| Maximum duration | 1 year | 5 minutes |
| Execution semantics | Exactly-once | At-least-once (asynchronous) or at-most-once (synchronous) |
| History | Full execution history in the console | Sent to CloudWatch Logs |
| Pricing | Per state transition | Per execution, duration and memory |
| Good for | Long-running, auditable business processes, human approval | High-volume, short event processing, IoT, streaming |

You choose the type when you create the state machine and can't change it afterwards.

## Testing and debugging

The **TestState** API runs a single state with an input you give, without deploying the whole state machine. For a real execution, the console's graph shows each state's input, output and error, and the event history lists every step.

## Worked example

`ValidateOrder` (Task) checks the order. A Choice sends orders over 100 to a `FraudCheck` task. A Parallel state runs `ChargeCard` and `ReserveStock`. `ChargeCard` retries throttling three times with backoff. If `ReserveStock` fails, a Catch routes to `RefundPayment`, then a Fail state ends the execution with a clear error. Every run shows exactly which path it took.

## Try it

1. In Workflow Studio, create a Standard state machine with a Pass state, a Choice on `$.total` (choose JSONPath as the query language, or use the JSONata condition `{% $states.input.total > 100 %}`), and two Succeed states.
2. Start executions with totals 50 and 150 and compare the paths in the graph.
3. Clean up: delete the state machine (and its IAM role if the console created one).

## Exam tips

- "Coordinate several steps with retries, branching and compensation" is **Step Functions**, not Lambda calling Lambda.
- Wait for a person or an outside system: **task token** with `.waitForTaskToken`.
- Long, auditable, exactly-once: **Standard**. Short, high volume: **Express**.
- Retry transient errors with **Retry**; route to a fallback with **Catch**.

## Key terms

- **State machine**: a workflow defined in Amazon States Language.
- **Execution**: one run of a state machine.
- **Task token**: an ID that lets an outside process resume a paused execution.
- **Retry / Catch**: error-handling fields on a state.
