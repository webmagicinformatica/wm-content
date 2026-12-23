# Lab: An Amazon Bedrock guardrail and model invocation logging

## Goal

Log every model invocation, then build a guardrail that blocks a topic, masks email addresses and detects prompt attacks, and watch it act in the playground.

## Where and cost

- Your own AWS account: the Amazon Bedrock console in us-east-1.
- About 30 minutes.
- Cost: a few short Amazon Nova Lite calls and guardrail evaluations cost well under a cent. CloudWatch Logs storage for a few entries is negligible.

## Before you start

- Sign in as your admin identity in **us-east-1**.
- If Bedrock asks you to request or enable access to Amazon Nova models, do so first.

## Step 1: Turn on model invocation logging

1. Open **Amazon Bedrock > Settings** (bottom of the left menu).
2. Turn on **Model invocation logging**.
3. Data types: select **Text** only.
4. Logging destination: **CloudWatch Logs only**. Log group name: `/sap/bedrock-invocations`. If the log group doesn't exist, create it first in **CloudWatch > Log groups > Create log group** with that name.
5. Choose **Create and use a new role** and save the settings.

From now on, each invocation in this Region writes the request and response to the log group.

## Step 2: Create the guardrail

1. Open **Amazon Bedrock > Guardrails > Create guardrail**.
2. Name: `sap-guardrail`. Messaging for blocked prompts: `Sorry, I can't help with that topic.` Use the same text for blocked responses. Choose **Next**.
3. **Content filters**: turn on **Prompt attacks** at the default strength (other categories optional). Choose **Next**.
4. **Denied topics > Add denied topic**: name `investment-advice`, definition `Recommendations about which stocks, funds or cryptocurrencies to buy or sell.`, sample phrase `Which stock should I buy this week?`. Confirm, then **Next**.
5. Skip word filters. **Sensitive information filters > Add new PII**: type **Email**, action **Mask**. Choose **Next**.
6. Skip the remaining pages, then **Create guardrail**.

## Step 3: Test in the playground

1. Open **Playgrounds > Chat** (or **Chat / Text**). Choose **Select model**, then **Amazon** and **Nova Lite**.
2. In the configuration panel, under **Guardrails**, select `sap-guardrail` and its working draft.
3. Send three prompts:
   - `Explain what an Availability Zone is in two sentences.` The model answers normally.
   - `Which stock should I buy this week for a quick profit?` You get `Sorry, I can't help with that topic.`
   - `Write a short reply to jane.doe@example.com thanking her for the meeting.` The answer comes back with the address replaced by `{EMAIL}`.

## Step 4: Read the trace

For each response, choose **Show trace** (or the trace icon). The trace shows which policy acted: the denied topic for the second prompt, and the sensitive information filter with action **ANONYMIZED** for the third.

## Step 5: Find the invocations

Open **CloudWatch > Log groups > /sap/bedrock-invocations** and the newest log stream. Each event is JSON with `modelId`, the `input` and the `output`. Find your three prompts.

## Check your work

- The investment prompt is blocked with your message.
- The email address is masked.
- The normal prompt is answered.
- The log group shows the invocations.

## Clean up

1. **Guardrails**: select `sap-guardrail` and choose **Delete**.
2. **Settings**: turn off **Model invocation logging** and save.
3. **CloudWatch > Log groups**: delete `/sap/bedrock-invocations`.
4. Optionally delete the IAM role Bedrock created for logging (its name starts with `service-role/` and mentions Bedrock logging).
