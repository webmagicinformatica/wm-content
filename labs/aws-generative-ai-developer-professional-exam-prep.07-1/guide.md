# Lab: Version a managed prompt and call it from code

**Goal:** store a prompt with variables in Amazon Bedrock Prompt Management, test it, freeze it as version 1, call that version from code, then create version 2 and prove that version 1 still behaves exactly as before.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 15 minutes. Prompt management itself has no charge; the dozen or so short model calls cost a fraction of a cent. Check the current Amazon Bedrock pricing page.

**Before you start:**

- Sign in as your admin user (not the root user) and set the console Region to **US East (N. Virginia)**.
- Choose a **low-cost model that Prompt management supports**, for example **Amazon Nova Micro** or **Amazon Nova Lite** (the first-generation Nova models), or a **Claude Haiku** model. Do not use Amazon Nova 2 Lite here: its model card says it does not support Prompt management. Check the Prompt management supported-models page in the Amazon Bedrock documentation. If you pick an Anthropic model, submit the one-time use case form when the console asks.

## 1. Create the prompt

1. Open **Amazon Bedrock** in the console. In the left menu, choose **Prompt management** (under Build or Builder tools; labels may differ).
2. Choose **Create prompt**. Name: `audience-summary`. Description: `Three-bullet summary for a given audience`. Choose **Create**.
3. On the prompt page, choose **Edit in prompt builder**.
4. Under **Model**, choose **Select model**, pick your low-cost model and choose **Apply**.
5. In **Prompt** (the message), paste:

```text
Summarise the text below for a {{audience}}.
Write exactly three bullet points, each under 20 words, in plain language.

<text>
{{text}}
</text>
```

6. Under **Inference configurations**, set **Temperature** to `0.2`. Leave the other values as they are.
7. Choose **Save draft**.

The two variables now appear in the test area as `audience` and `text`.

## 2. Test with two audiences

1. In the **Test variables** area, set `text` to:

```text
From 1 March, all staff must use the new expense app. Paper receipts are no longer accepted. Claims must be filed within 30 days, and managers approve them in the app. Training videos are on the intranet.
```

2. Set `audience` to `new employee` and choose **Run**. The answer appears in the test window: three short bullets.
3. Change `audience` to `finance manager` and choose **Run** again. The bullets should focus on approval and deadlines.
4. If you get more or fewer than three bullets, tighten the wording (for example add `Do not add a heading.`), choose **Save draft** and run again.

## 3. Create version 1

1. Go back to the prompt page (the `audience-summary` link at the top).
2. Choose **Create version**. Version 1 appears in the **Versions** list.
3. Open **Version 1** and copy its **ARN**. It looks like `arn:aws:bedrock:us-east-1:<account-id>:prompt/<prompt-id>:1`, and the number after the last colon is the version.

## 4. Call version 1 from AWS CloudShell

1. Open **AWS CloudShell** from the console toolbar (the terminal icon) and wait for the prompt.
2. Update boto3 and save the ARN in a variable (paste your own ARN):

```bash
pip3 install --user --upgrade --quiet boto3
export PROMPT_V1="arn:aws:bedrock:us-east-1:<account-id>:prompt/<prompt-id>:1"
```

3. Create the script with `nano call_prompt.py`, paste the code below, save with **Ctrl+O**, **Enter**, and exit with **Ctrl+X**:

```python
import sys
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")

TEXT = ("From 1 March, all staff must use the new expense app. Paper receipts are no longer "
        "accepted. Claims must be filed within 30 days, and managers approve them in the app. "
        "Training videos are on the intranet.")

prompt_arn = sys.argv[1]
audience = sys.argv[2] if len(sys.argv) > 2 else "new employee"

response = client.converse(
    modelId=prompt_arn,
    promptVariables={"text": {"text": TEXT}, "audience": {"text": audience}},
)
print(response["output"]["message"]["content"][0]["text"])
print("tokens:", response["usage"]["inputTokens"], "in,", response["usage"]["outputTokens"], "out")
```

4. Run it:

```bash
python3 call_prompt.py "$PROMPT_V1" "new employee"
```

You should see three bullets and a token line. You sent no messages, model ID or temperature: Bedrock took the template, model and settings from version 1.

CLI fallback, which gives the same answer as JSON (the text is in `output.message.content`):

```bash
aws bedrock-runtime converse --region us-east-1 --model-id "$PROMPT_V1" \
  --prompt-variables '{"text":{"text":"Paper receipts are no longer accepted. File claims in the new app within 30 days."},"audience":{"text":"new employee"}}'
```

## 5. Create version 2 and compare

1. In the console, open `audience-summary` and choose **Edit in prompt builder**.
2. Change `exactly three bullet points` to `exactly two bullet points`. Choose **Save draft**, then **Run** once to check that you get two bullets.
3. Go back to the prompt page and choose **Create version**. Copy the **Version 2** ARN.
4. In CloudShell:

```bash
export PROMPT_V2="${PROMPT_V1%:1}:2"
python3 call_prompt.py "$PROMPT_V2" "new employee"
python3 call_prompt.py "$PROMPT_V1" "new employee"
```

The first command prints two bullets. The second still prints three: version 1 is an immutable snapshot, so editing the draft and creating version 2 did not change it. Check that `$PROMPT_V2` matches the ARN you copied (`echo $PROMPT_V2`).

## Check your work

- The console test and the CloudShell call with the version 1 ARN both return three bullets.
- **Version 2** appears in the prompt's **Versions** list and returns two bullets.
- A call with the version 1 ARN, made after version 2 exists, still returns three bullets.

If a call fails with `AccessDeniedException`, check that your identity may call `bedrock:InvokeModel` and use the prompt. If it fails with `ValidationException`, check that the ARN ends in `:1` or `:2` and that both variable names match the template.

## Clean up

1. In **Prompt management**, select `audience-summary` and choose **Delete**, then confirm. This deletes the draft and all its versions.
2. In CloudShell, remove the script: `rm call_prompt.py`.

No other lab in this section uses the prompt, so keep nothing. Nothing else keeps running or keeps billing.
