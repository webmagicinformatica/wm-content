# Operational automation with code: AWS Lambda, the AWS SDKs and AWS Step Functions

Managed runbooks cover the common jobs, but every team has chores they don't: delete untagged test resources every night, rotate something on a schedule, or check all accounts for a setting nobody should change. When the console and the ready-made runbooks don't fit, you write the automation yourself. This lesson covers how to do that safely with AWS Lambda, the AWS SDKs and AWS Step Functions.

## When to write code

- The task isn't covered by an AWS managed runbook or a service feature.
- It needs logic: filters, decisions, loops over many accounts or Regions.
- It runs on a schedule or in response to events, with nobody at a console.

Before writing code, check whether a feature already does it (for example S3 Lifecycle, AWS Backup or AWS Config remediation). Less code means less to maintain.

## AWS Lambda for operations

- **Triggers**: **EventBridge Scheduler** for schedules (cron or rate, with time zones), or an **EventBridge rule** for events such as a CloudTrail API call or a GuardDuty finding.
- **The SDK**: in Python, **boto3**. Use **paginators** so you don't miss results beyond the first page, and configure **retries** (standard or adaptive mode) for throttling.
- **Execution role**: least privilege, only the actions and resources the function needs.
- **Idempotent design**: running the function twice must not do harm. Check the current state before you change it, and use tags or a DynamoDB record to remember what was done.
- **Limits**: a function runs for at most 15 minutes, so long or many-step jobs belong in Step Functions.

## Working across accounts and Regions

- List accounts with the AWS Organizations API (`ListAccounts` or `ListAccountsForParent`) from the management account or a delegated administrator.
- In each account, **assume a role** with AWS STS that exists everywhere (deployed with StackSets) and trusts the automation account.
- Loop over the Regions you use (or call `DescribeRegions`), creating a client per Region.

## AWS Step Functions for operations

Step Functions runs workflows as state machines.

- **Standard workflows** can run for up to a year, with exactly-once steps and a full history; **Express workflows** are for short, high-volume work.
- **Retry** and **Catch** on each state handle errors without extra code.
- **Wait** states pause for a time or until a date, without paying for compute.
- **Map** states run steps for each item in a list, such as every account or every resource, with a concurrency limit. **Distributed Map** handles very large lists, for example objects in S3.
- **AWS SDK service integrations** call more than 200 AWS services directly from the workflow, so many steps need no Lambda function at all.

## Human approval

The **callback pattern** pauses a workflow until someone responds:

1. A task with `.waitForTaskToken` sends a **task token** (for example in an email through SNS, or to a ticket system).
2. The workflow waits, for up to a year if needed.
3. An approve or reject link calls an API (through API Gateway and Lambda) that sends `SendTaskSuccess` or `SendTaskFailure` with the token.

## Systems Manager Automation or Step Functions?

| | Systems Manager Automation | Step Functions |
|---|---|---|
| Best for | Tasks on instances and resources (patch, restart, snapshot, remediate) | Complex workflows with branching, parallel steps and many services |
| Built-in content | Hundreds of AWS managed runbooks | SDK integrations to 200+ services |
| Fits with | AWS Config remediation, OpsCenter, maintenance windows | EventBridge, Lambda, approvals |

They can call each other: a runbook can start a state machine, and a state machine can start an Automation runbook.

## Observability for automation

- Send function and workflow **logs** to CloudWatch Logs, with the account and resource in each line.
- Turn on **X-Ray tracing** for Step Functions and Lambda to see where time goes.
- Add **CloudWatch alarms** on failed executions and function errors, so a broken automation doesn't fail silently.

## Try it

1. Write a Lambda function that lists EC2 volumes with a paginator and logs any that are unattached and untagged (don't delete anything yet).
2. Schedule it daily with EventBridge Scheduler.
3. Build a small Step Functions workflow: call the function, then a task with `.waitForTaskToken` that publishes the token to an SNS topic you subscribe to.
4. Clean up: delete the schedule, state machine, function, topic and roles.

## Exam tips

- "Run a multi-step operational job with retries and a human approval": **Step Functions** with the **callback pattern**.
- "Process every account in the organization": Organizations `ListAccounts`, a **Map** state, and **assume role** in each account.
- "Avoid Lambda for simple API calls in a workflow": **SDK service integrations**.
- "Job runs longer than 15 minutes": move it out of a single Lambda function, into Step Functions (or ECS tasks).

## Key terms

- **Idempotent**: safe to run more than once with the same result.
- **Paginator**: an SDK helper that fetches every page of results.
- **Task token**: an ID that lets an outside system resume a waiting workflow.
- **Map state**: a Step Functions state that repeats steps for each item in a list.
