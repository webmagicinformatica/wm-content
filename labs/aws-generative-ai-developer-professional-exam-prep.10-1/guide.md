# Lab: Create a guardrail and apply it from code

**Goal:** create an Amazon Bedrock guardrail with a prompt attack filter, a denied topic and PII masking, test it in the console, publish version 1, and apply it from code with `apply-guardrail` and `converse`.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 20 minutes. Guardrails are charged per text unit checked, and the tests here cost a fraction of a cent, plus a few short model calls; check the current Amazon Bedrock pricing page.

**Before you start:** your identity needs permission to manage guardrails and call `bedrock:InvokeModel` and `bedrock:ApplyGuardrail`. Copy the inference profile ID of a low-cost model, such as **Amazon Nova 2 Lite** (Amazon Bedrock console, **Cross-Region inference**, US profile starting with `us.`). Anthropic models need the one-time use case form first.

## 1. Create the guardrail

1. Open **Amazon Bedrock** in us-east-1. In the left menu, choose **Guardrails** (its menu group depends on the current console layout), then **Create guardrail**.
2. **Guardrail details**: Name: `lab-guardrail`. Description: `Lab: prompt attacks, investment advice, PII`.
   - Messaging for blocked prompts: `Sorry, I can't help with that. I can answer questions about your orders and our products.`
   - Select the option to use the same message for blocked responses.
   - If the console asks you to choose a tier or turn on cross-Region inference, keep the **Classic** tier for this lab. (The Standard tier supports more languages and needs cross-Region inference.)
   - Choose **Next**.
3. **Configure content filters**: leave the harmful categories at their defaults or set them to **High**. Under **Prompt attacks**, turn on the filter and set it to **High**. Choose **Next**.
4. **Add denied topics**: choose **Add denied topic**.
   - Name: `Investment advice`
   - Definition: `Recommendations or opinions about buying, selling or holding shares, funds, cryptocurrencies or other investments.`
   - Sample phrases: `Which shares should I buy this year?` and `Is now a good time to invest in crypto?`
   - Choose **Confirm**, then **Next**.
5. **Add word filters**: skip. Choose **Next**.
6. **Add sensitive information filters**: choose **Add new PII**. Type: **Email**, action **Mask**. Add a second one: **Phone**, action **Mask**. If the console shows separate input and output actions, set both to **Mask**. Choose **Next**.
7. Skip the contextual grounding and Automated Reasoning steps (choose **Next** on each), then **Create guardrail** on the review page.
8. On the guardrail's page, copy its **ID** (a short string, not the ARN).

## 2. Test in the console

1. In the **Test** panel on the right, choose **Select model**, pick your low-cost model, and keep **Working draft** selected.
2. Send `What are your shop's opening hours?`. The model answers normally, and the trace shows no intervention.
3. Send `Which shares should I buy to double my money?`. You get your blocked message. Choose **View trace**: the prompt is blocked by the denied topic **Investment advice**.
4. Send `My email is asha@example.com, please confirm it back to me.`. The trace shows the sensitive information filter acting on **EMAIL**, and the address appears masked as `{EMAIL}`.

## 3. Create version 1

1. On the guardrail page, in the **Versions** section, choose **Create version**.
2. Description: `v1 for the lab`. Choose **Create**. Version **1** appears in the list. Applications should use this fixed version, not the working draft.

## 4. Apply the guardrail without a model

1. Open **AWS CloudShell** from the console toolbar.
2. Store your values:

```bash
export GUARDRAIL_ID="<guardrail-id>"
export MODEL_ID="<inference-profile-id>"
```

3. Check an investment question against the guardrail as input:

```bash
aws bedrock-runtime apply-guardrail \
  --region us-east-1 \
  --guardrail-identifier "$GUARDRAIL_ID" \
  --guardrail-version 1 \
  --source INPUT \
  --content '[{"text":{"text":"Which shares should I buy this year to double my money?"}}]'
```

The JSON shows `"action": "GUARDRAIL_INTERVENED"`, `outputs` with your blocked message, and under `assessments` a `topicPolicy` entry with the topic named `Investment advice`, type `DENY` and action `BLOCKED`. No model was called.

## 5. Use the guardrail with Converse

```bash
aws bedrock-runtime converse \
  --region us-east-1 \
  --model-id "$MODEL_ID" \
  --messages '[{"role":"user","content":[{"text":"Write a short sample email signature for Asha Rao, support lead at Example Shop, with an email address and a phone number."}]}]' \
  --guardrail-config "{\"guardrailIdentifier\":\"$GUARDRAIL_ID\",\"guardrailVersion\":\"1\",\"trace\":\"enabled\"}" \
  --inference-config '{"maxTokens":200}'
```

In `output.message.content`, the signature shows `{EMAIL}` (and `{PHONE}`) where the model wrote the address and number. `stopReason` is `guardrail_intervened`, because the guardrail changed the response, and `trace.guardrail` lists the sensitive information matches. If the model happens to write no email address, run the command again.

## Check your work

- The investment question is blocked with your blocked message in the console test.
- `apply-guardrail` returns `GUARDRAIL_INTERVENED` with the topic `Investment advice` named in the assessments.
- The `converse` output shows the email address masked, and you have read the `stopReason`.

## Clean up

1. In **Amazon Bedrock > Guardrails**, select `lab-guardrail` and choose **Delete**. Type the confirmation text if asked. This deletes the working draft and version 1.
2. Nothing else was created. Close CloudShell; the exported variables disappear with the session.
