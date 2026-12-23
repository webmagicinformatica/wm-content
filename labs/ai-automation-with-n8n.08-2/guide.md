# Lab: Add retries and an error workflow

**Goal:** Make `Request desk` tell you when it fails. You build an `Error alerts` workflow that starts with the Error Trigger and sends you a message, connect it to `Request desk`, turn on retries for the AI step, and then break the model credential on purpose to see one alert arrive.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial, in your browser. About 15 minutes. It uses your existing chat model credential and the Gmail or Telegram credential from the notification lab. The failed calls with a wrong key cost nothing.

## Before you start

- Continue in `Request desk` from the approval lab.
- Error workflows run only for automatic executions, such as a submission to the **production** form of a published workflow. A test run in the editor doesn't start them, so this lab publishes `Request desk`.
- Note which credential your Information Extractor's chat model uses. You will switch it back at the end.

## Step 1: Build the Error alerts workflow

1. Create a new workflow and name it `Error alerts`.
2. Add the **Error Trigger** node as the first node.
3. Add your **Gmail** (Message > Send) or **Telegram** (Message > Send Message) node, addressed to yourself.
4. Subject (Gmail): `n8n failure: {{ $json.workflow.name }}`
5. Message:

```text
Workflow: {{ $json.workflow.name }}
Failed node: {{ $json.execution.lastNodeExecuted }}
Error: {{ $json.execution.error.message }}
Execution: {{ $json.execution.url }}
```

6. **Publish** the workflow (Shift+P). The documentation says the workflow with the Error Trigger must be published.

The fields come from the data the Error Trigger receives. You can't fill them by running this workflow by hand, so the expressions show no preview yet. That is expected.

## Step 2: Connect it to Request desk

1. Open `Request desk`.
2. Open the workflow's options menu (the three dots at the top) and select **Settings**.
3. In **Error workflow**, choose `Error alerts`, then save the settings.

One error workflow can watch many workflows. You can choose `Error alerts` in `Daily digest` too.

## Step 3: Turn on retries for the AI step

1. Open the **Information Extractor** node and go to its **Settings** tab.
2. Turn on **Retry On Fail**.
3. Set **Max Tries** to `3` and **Wait Between Tries (ms)** to `5000` (5 seconds).
4. Leave **On Error** as **Stop Workflow** for this lab, so a failure that survives all retries fails the run and reaches the error workflow. (With **Continue (using error output)**, the failed item would go down its own path instead.)

## Step 4: Force a failure

1. Open the chat model sub-node under the Information Extractor.
2. In the credential list, select **Create new credential** of the same type. Name it `Wrong key (lab)` and paste a fake value such as `not-a-real-key`. Save it, and make sure the sub-node now uses it.
3. **Publish** `Request desk`.
4. Open the production form URL in a private browser window and submit a request, for example: name `Test Failure`, email `test@example.com`, topic Technical, message "Testing the error alert, please ignore."
5. Wait about 15 seconds while n8n tries three times.
6. Check your inbox or Telegram: one alert names `Request desk`, the failed node, an error about the key or authentication, and an execution link.
7. Open the **Executions** list of `Request desk`. The run shows as failed. Open it and see the Information Extractor marked with the error. The link in your alert opens the same execution.

If no alert arrives, check that `Error alerts` is published, that it is selected in `Request desk`'s settings, and that you used the production form, not the test one.

## Step 5: Put it right

1. In the chat model sub-node, select your real credential again.
2. **Publish** `Request desk` again.
3. Submit one normal request through the production form and check it is saved in `requests` as before.

## Check your work

- You received one alert naming `Request desk` and the failed node.
- The failed execution appears in the Executions list of `Request desk`.
- After you restored the credential, a new request runs and is saved normally.

## Clean up

- Make sure the chat model uses the correct credential, then delete the `Wrong key (lab)` credential from **Credentials** (in your overview or project).
- Publish `Request desk` again if you changed anything after Step 5.
- Keep `Error alerts` published, and keep Retry On Fail on the Information Extractor: both protect the request desk from now on.
- Delete the test row for `test@example.com` from the `requests` data table if one was created.
