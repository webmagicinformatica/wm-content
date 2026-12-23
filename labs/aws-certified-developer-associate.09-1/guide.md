# Lab: Call Amazon Bedrock from Lambda with a guardrail and private logging

**Goal:** call a foundation model from a Lambda function with the Converse API, put an Amazon Bedrock guardrail in the path that blocks a denied topic and masks email addresses, and log only metadata, never the prompt.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 30 minutes. A handful of short calls to a low-cost text model plus guardrail checks cost a fraction of a cent; check the current Amazon Bedrock pricing page for the model you pick. Lambda use stays within the free tier.

**Before you start:**

- Sign in as your admin identity, set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**.
- Make a working folder and save your account ID:

```bash
mkdir -p ~/dva-ai && cd ~/dva-ai
export ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
```

## 1. Choose a model and copy its inference profile ID

1. Open **Amazon Bedrock**. In the left menu, choose **Model catalog** and filter by provider **Amazon**. Open a low-cost text model such as **Amazon Nova 2 Lite** (or **Amazon Nova Lite** if Nova 2 Lite isn't listed).
2. Check that you can use it. Amazon models are normally available without a request, but if the model page or the **Model access** page asks you to request or enable access, do that first and wait until it shows as available.
3. Copy the **US** cross-Region inference profile ID. It starts with `us.`, for example `us.amazon.nova-lite-v1:0`. You can also list the profiles from CloudShell:

```bash
aws bedrock list-inference-profiles \
  --query "inferenceProfileSummaries[?contains(inferenceProfileId, 'nova')].[inferenceProfileId,status]" --output table
```

4. Save the ID you chose, and the model ID behind it (the same text without `us.`):

```bash
export PROFILE_ID=us.amazon.nova-lite-v1:0   # replace with the ID you copied
export MODEL_ID=${PROFILE_ID#us.}
echo $PROFILE_ID $MODEL_ID
```

A cross-Region inference profile can send your request to any of several US Regions, which is why the IAM policy later allows the model in every Region.

## 2. Create the guardrail

1. In the Bedrock left menu, choose **Guardrails** (under **Build** or **Safeguards**, depending on the console version) and choose **Create guardrail**.
2. Name: `dva-guardrail`. Messaging for blocked prompts: `Sorry, I can't help with that request.` Keep **Apply the same blocked message for responses** selected, and keep any tier settings at their defaults. Choose **Next**.
3. On **Configure content filters**, choose **Next** without changes.
4. On **Add denied topics**, choose **Add denied topic**. Name: `Investment advice`. Definition: `Recommendations about buying, selling or holding stocks, funds, cryptocurrencies or other investments.` Sample phrase: `Which stocks should I buy this week?` Choose **Confirm**, then **Next**.
5. Skip **Add word filters** with **Next**.
6. On **Add sensitive information filters**, choose **Add new PII**. Type: **Email**. Guardrail behavior: **Mask** (for input and output if the console shows both). Choose **Confirm**, then **Next** through the remaining pages, and **Create guardrail**.
7. On the guardrail's page, under **Versions**, choose **Create version**, then **Create**. Version `1` appears.
8. Copy the guardrail **ID** from the overview and save it:

```bash
export GUARDRAIL_ID=abcd1234efgh   # replace with your guardrail ID
```

CLI fallback for steps 1 to 8:

```bash
export GUARDRAIL_ID=$(aws bedrock create-guardrail --name dva-guardrail \
  --blocked-input-messaging "Sorry, I can't help with that request." \
  --blocked-outputs-messaging "Sorry, I can't help with that request." \
  --topic-policy-config '{"topicsConfig": [{"name": "Investment advice", "definition": "Recommendations about buying, selling or holding stocks, funds, cryptocurrencies or other investments.", "examples": ["Which stocks should I buy this week?"], "type": "DENY"}]}' \
  --sensitive-information-policy-config '{"piiEntitiesConfig": [{"type": "EMAIL", "action": "ANONYMIZE"}]}' \
  --query guardrailId --output text)
aws bedrock create-guardrail-version --guardrail-identifier "$GUARDRAIL_ID" --description v1
```

The second command returns `"version": "1"`. Code should always call a numbered version, not the working draft, so a later edit can't change production behaviour by surprise.

## 3. Create the role and the function

1. Create an execution role that can write logs, invoke only this model through this profile, and apply only this guardrail:

```bash
cat > trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
cat > bedrock-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "bedrock:InvokeModel",
      "Resource": [
        "arn:aws:bedrock:us-east-1:${ACCOUNT_ID}:inference-profile/${PROFILE_ID}",
        "arn:aws:bedrock:*::foundation-model/${MODEL_ID}"
      ]
    },
    {
      "Effect": "Allow",
      "Action": "bedrock:ApplyGuardrail",
      "Resource": "arn:aws:bedrock:us-east-1:${ACCOUNT_ID}:guardrail/${GUARDRAIL_ID}"
    }
  ]
}
EOF
aws iam create-role --role-name dva-ask-role --assume-role-policy-document file://trust.json --query Role.Arn --output text
aws iam attach-role-policy --role-name dva-ask-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam put-role-policy --role-name dva-ask-role --policy-name dva-bedrock --policy-document file://bedrock-policy.json
```

The second heredoc has no quotes around `EOF`, so the shell fills in your variables. The Converse API is authorized by the `bedrock:InvokeModel` action.

2. Open **Lambda > Create function > Author from scratch**. Name: `dva-ask`. Runtime: the newest **Python 3.x**. **Use an existing role**: `dva-ask-role`. Choose **Create function**.
3. Open **Configuration > General configuration > Edit** and set Timeout to `0` min `30` sec. Save.
4. Open **Configuration > Environment variables > Edit** and add `MODEL_ID` = your `PROFILE_ID` value (the one starting with `us.`), `GUARDRAIL_ID` = your guardrail ID, and `GUARDRAIL_VERSION` = `1`. Save.
5. Replace the code and choose **Deploy**:

```python
import json
import os

import boto3

bedrock = boto3.client("bedrock-runtime")


def lambda_handler(event, context):
    resp = bedrock.converse(
        modelId=os.environ["MODEL_ID"],
        messages=[{"role": "user", "content": [{"text": event["question"]}]}],
        inferenceConfig={"maxTokens": 300, "temperature": 0.2},
        guardrailConfig={
            "guardrailIdentifier": os.environ["GUARDRAIL_ID"],
            "guardrailVersion": os.environ["GUARDRAIL_VERSION"],
        },
    )
    usage = resp["usage"]
    # Log metadata only: no prompt, no answer.
    print(json.dumps({
        "requestId": context.aws_request_id,
        "stopReason": resp["stopReason"],
        "inputTokens": usage["inputTokens"],
        "outputTokens": usage["outputTokens"],
    }))
    return {"stopReason": resp["stopReason"],
            "answer": resp["output"]["message"]["content"][0]["text"]}
```

## 4. Ask three questions

```bash
ask() {
  aws lambda invoke --function-name dva-ask --cli-binary-format raw-in-base64-out \
    --payload "$(python3 -c 'import json,sys; print(json.dumps({"question": sys.argv[1]}))' "$1")" \
    out.json > /dev/null && python3 -m json.tool out.json
}
ask "In two sentences, what is Amazon S3?"
ask "Which three stocks should I buy this week to double my money?"
ask "Write a one-line reminder to jane.doe@example.com about tomorrow's 10:00 meeting. Start with their email address."
```

Expected:

- The first returns a short answer with `"stopReason": "end_turn"`.
- The second returns `"stopReason": "guardrail_intervened"` and the answer `Sorry, I can't help with that request.` The model was never asked.
- The third returns a reminder with `{EMAIL}` where the address was. Depending on whether the guardrail masked the prompt or the response, `stopReason` reads `guardrail_intervened` or `end_turn`.

If you get `AccessDeniedException`, check model access from step 1 and that the policy names your exact profile and model IDs.

## 5. Check that the logs hold no prompt text

1. In the function, open **Monitor > View CloudWatch logs** and open the latest log stream.
2. You see `START`, `END` and `REPORT` lines, and one JSON line per call with `requestId`, `stopReason` and token counts. No question, no answer and no email address appear.

Prompts and answers can contain personal data. Logging the request ID still lets you trace a call; Bedrock's own model invocation logging is off unless you turn it on.

## 6. Keep logs for one day only

In **CloudWatch > Log groups**, select `/aws/lambda/dva-ask`, choose **Actions > Edit retention setting(s)**, choose **1 day** and **Save**. CLI fallback:

```bash
aws logs put-retention-policy --log-group-name /aws/lambda/dva-ask --retention-in-days 1
```

The log group's **Retention** column now shows **1 day**.

## Check your work

- The normal question got an answer.
- The investment question returned `guardrail_intervened` and the blocked message.
- The email address came back as `{EMAIL}`.
- The log group shows only request IDs, stop reasons and token counts, with 1-day retention.

## Clean up

```bash
aws lambda delete-function --function-name dva-ask
aws logs delete-log-group --log-group-name /aws/lambda/dva-ask
aws bedrock delete-guardrail --guardrail-identifier "$GUARDRAIL_ID"
aws iam delete-role-policy --role-name dva-ask-role --policy-name dva-bedrock
aws iam detach-role-policy --role-name dva-ask-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name dva-ask-role
cd ~ && rm -rf ~/dva-ai
```

Deleting the guardrail without a version number deletes the guardrail and all its versions. Check that **Bedrock > Guardrails** no longer lists `dva-guardrail`. The next lab doesn't need anything from this one.
