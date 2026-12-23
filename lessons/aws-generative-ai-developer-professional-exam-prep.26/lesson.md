# Safe agents: stopping conditions, timeouts, IAM boundaries and human review

A finance team's agent reconciles invoices. One night a supplier API starts returning errors. The agent retries, rethinks, retries again, and by morning it has run four thousand loop iterations, spent a large token bill and, on one lucky retry, issued a duplicate payment. Nothing about the model was wrong. The agent simply had no stopping condition, no timeout, no limit on what its payment tool could do, and no person in the loop for money. This topic is about adding each of those controls.

## Structured reasoning you can see

**ReAct** (reason, act, observe) is the loop most agents follow: the model reasons about the next step, calls a tool, observes the result and repeats. **Chain-of-thought** prompting asks the model to reason step by step before answering.

You can run the loop inside a framework, or orchestrate it with **AWS Step Functions**, where each part is a state: *Think* (a model call), *Call tool* (an AWS Lambda function), *Check* (a Choice state) and *Wait for approval*. Step Functions records every state's input and output, so you can see exactly where an agent went wrong, and you can put hard limits around each step.

## Stopping conditions

An agent must always have a way to stop that does not depend on the model deciding to:

- **Maximum iterations**: a counter in the state, checked on every loop, such as five or ten steps.
- **Budgets**: a ceiling on tokens or tool calls per task. Read token usage from each model response and add it up.
- **Explicit done signals**: `stopReason` `end_turn`, or a `finish` tool the model calls when the goal is met.

When a limit is reached, stop cleanly: save what was done, report "could not complete" and hand over to a person.

## Timeouts and circuit breakers

- **AWS Lambda**: set the function timeout to what the tool really needs, not the maximum of 15 minutes.
- **Step Functions**: set `TimeoutSeconds` on each Task state, and `HeartbeatSeconds` on long waits. Use `Retry` with backoff for temporary errors and `Catch` to route failures to a safe state.
- **Circuit breaker**: after several failures in a row, stop calling a tool for a while and return an error result straight away. The agent stops hammering a broken API, and the API has time to recover. Keep the breaker state in a shared store such as Amazon DynamoDB.

## IAM roles and permissions boundaries

Each tool runs with its own **IAM role** that allows only its job: the invoice reader can read the invoices table, and only the payment tool can call the payment API. Add a **permissions boundary** to those roles. A boundary sets the maximum permissions a role can ever have; the effective permissions are what both the role's policies and the boundary allow. Even if someone later attaches a broad policy to an agent's role, the boundary still holds. Enforce limits in IAM and in tool code, never only in the prompt. In tool code, a payment tool should also reject duplicates with an idempotency check, which would have stopped the duplicate payment in the opening story.

## Human in the loop with task tokens

For actions that are risky or hard to undo, such as payments, deletions or messages to customers, the agent proposes and a person approves. Step Functions does this with **task tokens**:

1. A Task state with the `.waitForTaskToken` integration passes the token (`$$.Task.Token`) and the proposed action to a Lambda function, which notifies a reviewer.
2. The workflow **pauses**, without running or paying for compute, until it receives the token back or times out.
3. The reviewer approves or rejects through an **Amazon API Gateway** endpoint. A Lambda function behind it calls `SendTaskSuccess` or `SendTaskFailure` with the token, and stores the reviewer's feedback.
4. The workflow continues to *Act* or goes to *Stop*.

```json
"WaitForApproval": {
  "Type": "Task",
  "Resource": "arn:aws:states:::lambda:invoke.waitForTaskToken",
  "Parameters": {
    "FunctionName": "notify-reviewer",
    "Payload": {"taskToken.$": "$$.Task.Token", "action.$": "$.proposedAction"}
  },
  "TimeoutSeconds": 86400,
  "Catch": [{"ErrorEquals": ["Rejected", "States.Timeout"], "Next": "Stop"}],
  "Next": "ExecuteAction"
}
```

```python
import json
import boto3

sfn = boto3.client("stepfunctions")


def handler(event, context):
    body = json.loads(event["body"])
    if body["decision"] == "approve":
        sfn.send_task_success(taskToken=body["taskToken"],
                              output=json.dumps({"approved": True, "reviewer": body["reviewer"]}))
    else:
        sfn.send_task_failure(taskToken=body["taskToken"], error="Rejected",
                              cause=body.get("reason", "No reason given"))
    return {"statusCode": 200, "body": json.dumps({"recorded": body["decision"]})}
```

The state waits up to a day. An approval continues to `ExecuteAction`; a rejection raises the error `Rejected`, which the `Catch` sends to `Stop`, and so does a timeout.

## Human augmentation

Not every task needs an approval gate. In **human augmentation**, the agent does the slow part, such as drafting a reply, summarising a case or proposing a fix, and a person makes the decision. Reviewers' edits and ratings are useful feedback for improving prompts and tests.

## Try it

1. In the AWS Step Functions console, choose **Create state machine** and start from a blank template.
2. Add a Pass state *Think*, a Choice state that goes to *Stop* when `$.iteration` is 5 or more, and a Wait state for 5 seconds as a stand-in for a tool call.
3. Run it with input `{"iteration": 5}` and confirm in the execution graph that it goes straight to *Stop*.
4. Clean up: delete the state machine and the IAM role the console created for it.

## Exam tips

- "The agent loops or runs up costs" points to **maximum iterations, budgets and timeouts**, enforced outside the model.
- "Pause for a person to approve before acting" points to Step Functions **`.waitForTaskToken`** with `SendTaskSuccess` or `SendTaskFailure`.
- "Ensure an agent role can never exceed set permissions" points to a **permissions boundary**.
- "A failing tool keeps being called" points to **retries with backoff** plus a **circuit breaker**.
- Drafts reviewed by people are **human augmentation**; the person stays accountable.

## Key terms

- **ReAct**: reason, act, observe, repeated.
- **Stopping condition**: a rule that ends the loop regardless of the model.
- **Circuit breaker**: stops calls to a failing dependency for a while.
- **Permissions boundary**: the maximum permissions an IAM role can have.
- **Task token**: a token that pauses a Step Functions state until it is returned.
