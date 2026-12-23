# AWS Step Functions: orchestrating workflows

An order has several steps: validate it, charge the card, check stock, reserve the item and email the customer. Each step can fail or be slow, and each failure needs a decision. Writing that logic into one function, with retries and status flags everywhere, is hard to test and hard to follow. **AWS Step Functions** lets you define the process as a **state machine**, a diagram of steps that AWS runs, retries and records for you.

## States

A workflow is defined in JSON in the **Amazon States Language**, or drawn in **Workflow Studio** in the console. The main state types are:

| State | What it does |
|---|---|
| **Task** | Does one piece of work: invoke a Lambda function, call an AWS service, run a job |
| **Choice** | Branches on the data, for example `inStock == true` |
| **Parallel** | Runs several branches at the same time and waits for all of them |
| **Map** | Runs the same steps for each item in a list (distributed mode handles very large sets, such as objects in S3) |
| **Wait** | Pauses for a number of seconds or until a timestamp |
| **Pass** | Passes its input on, optionally reshaped; useful while building |
| **Succeed / Fail** | Ends the execution |

Every execution keeps each state's input and output, so you can see exactly where and why one failed.

## Worked example: an order workflow

1. **Validate order** (Task, Lambda).
2. **Charge payment** (Task) with retries.
3. **In stock?** (Choice): yes goes to **Reserve item**; no goes to **Back-order**.
4. A **Parallel** state could then update the order table in DynamoDB and send a message to the shipping queue at the same time.
5. **Notify customer** (Task, publish to an SNS topic).

## Error handling without code

Each Task can declare **Retry** and **Catch** fields:

```json
"Charge payment": {
  "Type": "Task",
  "Resource": "arn:aws:states:::lambda:invoke",
  "Retry": [{
    "ErrorEquals": ["States.Timeout"],
    "IntervalSeconds": 2,
    "MaxAttempts": 3,
    "BackoffRate": 2
  }],
  "Catch": [{
    "ErrorEquals": ["States.ALL"],
    "Next": "Refund and alert"
  }],
  "Next": "In stock?"
}
```

- **Retry** retries matching errors with exponential backoff (waits of 2, 4 and 8 seconds here).
- **Catch** sends the execution to a recovery state when retries are exhausted, for example one that refunds the customer and alerts the team.

## Standard vs Express workflows

| | Standard | Express |
|---|---|---|
| Maximum duration | Up to one year | Up to five minutes |
| Execution semantics | Exactly-once for each step | At-least-once (asynchronous) or at-most-once (synchronous) |
| Volume | Lower rates | Very high event rates |
| History | Full visual history in the console | Sent to Amazon CloudWatch Logs |
| Priced by | State transitions | Number of executions, duration and memory |
| Good for | Long business processes, human approvals | IoT or streaming event handling, high-volume microservice calls |

Check the current pricing page for prices.

## Service integrations

Step Functions calls many services **directly**, without a Lambda function to glue them together: AWS Lambda, Amazon ECS and AWS Fargate tasks, Amazon DynamoDB, Amazon SQS, Amazon SNS, AWS Glue, AWS Batch, Amazon SageMaker AI, Amazon EventBridge and, through AWS SDK integrations, most other AWS APIs. Three patterns:

- **Request-response**: call the service and move on.
- **Run a job** (`.sync`): start a Glue job or ECS task and wait for it to finish.
- **Wait for a callback** (`.waitForTaskToken`): send a **task token** to a person or system (for example in an approval email) and pause until the token is returned with a result. A Standard workflow can wait like this for a long time, which is how human approval steps are built.

## Orchestration vs choreography

- **Orchestration**: a central workflow (Step Functions) tells each service what to do. The whole process is visible in one place, and errors are handled centrally.
- **Choreography**: services publish events (EventBridge, SNS) and others react. Services are more loosely coupled, but no single place shows the whole flow.

Many systems use both: choreography between business domains, and orchestration inside a multi-step process.

## Try it

1. Open the AWS Step Functions console and choose **Create state machine**.
2. Start from a blank template, add a **Pass** state, then a **Wait** state of 5 seconds, then a **Choice** state whose rule sends `$.inStock` equal to `true` to one **Pass** state, with the other **Pass** state as the default.
3. Choose **Create** (let the console create the role), then **Start execution** with input `{"inStock": true}`.
4. Watch the graph turn green step by step, and open each step's input and output.
5. Clean up: delete the state machine and the IAM role it created.

## Exam tips

- "Coordinate several Lambda functions with retries, branching and error handling" points to Step Functions.
- A process that waits for human approval or runs for days points to a **Standard** workflow with a callback.
- "Very high volume, short-lived workflows" points to **Express** workflows.
- Prefer built-in Retry and Catch over retry loops in code when a question asks for the least operational effort.

## Key terms

- **State machine**: the workflow definition, made of states and transitions.
- **Amazon States Language**: the JSON language that defines state machines.
- **Task token**: a token that lets a workflow wait until an external system or person replies.
- **Orchestration**: central coordination of a process.
- **Choreography**: services reacting to each other's events, without a coordinator.
