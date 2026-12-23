# Handling errors: retries, error outputs and error workflows

Your request desk has run quietly for two weeks. Then one morning the model provider is busy, the AI step fails, and a customer's request is never saved. Nobody notices until the customer writes again, less politely. The workflow was fine. What was missing was a plan for the day something outside it went wrong.

## Things fail, and that's normal

Every workflow that talks to other services will fail sometimes. Common causes:

- **Rate limits**: the service allows only so many requests per minute, and you sent more.
- **Timeouts**: the service took too long to answer.
- **An app that is down**, or a credential that expired.
- **Bad output from a model**: for example JSON that is broken or missing a field.

n8n gives you three layers of protection: retry the step, route the failure somewhere useful, and tell a person.

## Layer 1: Retry On Fail

Open any node and go to its **Settings** tab. Turn on **Retry On Fail**, then set:

- **Max Tries**: how many times to try in total (at most five)
- **Wait Between Tries (ms)**: the pause between tries, in milliseconds (at most 5,000, which is 5 seconds)

Retries fix short, passing problems: a brief rate limit, a slow answer, a model that returns bad JSON once. They don't fix a wrong API key. That fails every time, however often you retry.

## Layer 2: On Error and the error output

In the same Settings tab, **On Error** decides what happens when the node still fails:

| On Error option | What happens |
|---|---|
| Stop Workflow | The default. The execution stops and is marked as failed. |
| Continue | The workflow carries on with the last valid data, as if nothing happened. |
| Continue (using error output) | The node gets a second output. Failed items go down that path; good items go down the normal one. |

**Continue** hides problems, so use it only when a failure really doesn't matter. **Continue (using error output)** is usually better: you decide what happens to failed items. For example, save them to a "failed requests" table, or set their status to needs_human so a person picks them up.

## Layer 3: an error workflow

Sometimes the whole execution fails. You want to know at once, not two weeks later. That is the job of an **error workflow**:

1. Create a separate workflow that starts with the **Error Trigger** node.
2. Add a notification step, for example Gmail, Slack or Telegram.
3. Publish it.
4. In each workflow you want to watch, open the workflow's **Settings** (from the options menu) and choose it under **Error workflow**.

When a watched workflow fails, the error workflow runs and receives details such as:

- the workflow's name
- the error message
- the last node that ran
- the execution's ID and a link to it, when the execution was saved

One error workflow can watch many workflows. Note that error workflows run only for automatic runs, such as a form submission or a schedule. A failure during a manual test run in the editor doesn't start them.

## Stop and Error: fail on purpose

Sometimes nothing technically breaks, but the data is wrong. A request arrives with no email address, or a total is negative. Let it carry on and you get a quiet mess. The **Stop and Error** node fails the execution on purpose, with a message you write, such as "Request has no email address". Put it after an If node that checks the data. Because the execution fails, your error workflow runs and tells you.

## Rate limits: slow down instead of failing

If a service keeps saying "too many requests", retrying fast won't help. Spread the work out instead:

- **Batch** items, for example 10 at a time, with the Loop Over Items node.
- Put a **Wait** node between batches.
- **Spread work over time**, for example a schedule that processes new rows every 15 minutes instead of all at once.

Retry On Fail suits short waits; for longer ones, use batches and Wait.

## Worked example

The request desk's Information Extractor calls a model. You set it up like this:

1. **Retry On Fail**: Max Tries 3, Wait Between Tries 5000 ms. Most short rate limits pass.
2. **On Error: Continue (using error output)**. If all three tries fail, the request goes down the error output to a Data table node that saves it with status needs_human. The request is never lost.
3. **Error workflow: Error alerts**. If anything else breaks the run, you get a message with the workflow name, the failed node, the error and a link to the execution.

## Try it

1. In any test workflow, add a Manual Trigger and an HTTP Request node that calls `https://httpbin.org/status/500`, a public test address that always answers with an error.
2. Run it and read the error in the output panel.
3. In the HTTP Request node's Settings, set On Error to **Continue (using error output)** and run again. See the item go to the error output.
4. Turn on Retry On Fail with 2 tries and run again; notice it takes longer before failing.
5. Clean up: delete the test workflow.

## Common mistakes

- **Retrying a problem that can't fix itself**, such as a wrong key. Retries only add delay.
- **Using Continue everywhere.** Failures disappear silently, and data goes missing.
- **Testing the error workflow with a manual run.** It only runs for automatic executions.
- **Forgetting to publish the error workflow.**
- **One giant alert for every small issue.** Send failed items to a table, and alert on real failures.

## Key terms

- **Retry On Fail**: a node setting that tries the node again, with a pause between tries.
- **On Error**: what a node does when it still fails: Stop Workflow, Continue, or Continue (using error output).
- **Error output**: an extra node output that carries failed items.
- **Error workflow**: a workflow that runs when another workflow fails; it starts with the Error Trigger.
- **Stop and Error**: a node that fails an execution on purpose with your message.
- **Rate limit**: a limit on how many requests a service accepts in a period of time.
