# Lab: Stream a response and switch models with a parameter

**Goal:** write a Python script that streams a model's answer as it is generated, reads the model ID from AWS Systems Manager Parameter Store, switches to a second model without editing the code, and retries politely when throttled.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. Standard Parameter Store parameters have no extra charge. Four or five short model calls on low-cost models cost a fraction of a cent (check the current Amazon Bedrock pricing page).

**Before you start:**

- Sign in as your non-root administrator and select **US East (N. Virginia) us-east-1**.
- Have the US inference profile ID of **Amazon Nova 2 Lite** that you copied from **Amazon Bedrock > Model catalog** earlier (or copy it again).
- In the model catalog, pick a **second low-cost text model** (for example Amazon Nova Micro, or a small Mistral AI model), not one marked **Legacy**, and copy its inference profile ID or model ID. Avoid models that ask for use-case details first.

## Stream a response with converse_stream

1. Open **AWS CloudShell** from the console top bar.
2. Create the first version of the script. Replace the placeholder with the Nova 2 Lite profile ID:

```bash
cat > stream.py <<'PY'
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
model_id = "<nova-2-lite-inference-profile-id>"
messages = [{"role": "user", "content": [{"text": "Explain what a vector database is in three sentences."}]}]

response = bedrock.converse_stream(modelId=model_id, messages=messages, inferenceConfig={"maxTokens": 300})
for event in response["stream"]:
    if "contentBlockDelta" in event:
        print(event["contentBlockDelta"]["delta"].get("text", ""), end="", flush=True)
    elif "messageStop" in event:
        print("\n\nstopReason:", event["messageStop"]["stopReason"])
    elif "metadata" in event:
        usage = event["metadata"]["usage"]
        print("Input tokens:", usage["inputTokens"], "Output tokens:", usage["outputTokens"])
PY
python3 stream.py
```

The text appears in small pieces rather than all at once, then the script prints `stopReason: end_turn` and the input and output token counts from the final `metadata` event.

## Store the model ID in Parameter Store

1. In the console search bar, open **Systems Manager**, then choose **Parameter Store** in the navigation pane (under **Application tools** or **Application Management**; the group name can vary).
2. Choose **Create parameter** and enter:
   - **Name:** `/genai-lab/model-id`
   - **Description:** `Model used by the lab script`
   - **Tier:** Standard
   - **Type:** String
   - **Data type:** text
   - **Value:** your Nova 2 Lite inference profile ID
3. Choose **Create parameter**.

CLI fallback:

```bash
aws ssm put-parameter --name /genai-lab/model-id --type String \
  --value "<nova-2-lite-inference-profile-id>" --region us-east-1
```

The command returns a `Version` of `1`.

## Read the model ID at start-up and retry on throttling

Replace the script with a version that reads the parameter, wraps the call in a retry loop with exponential backoff and jitter, and prints which model answered:

```bash
cat > stream.py <<'PY'
import random
import time
import boto3
from botocore.exceptions import ClientError

REGION = "us-east-1"
ssm = boto3.client("ssm", region_name=REGION)
bedrock = boto3.client("bedrock-runtime", region_name=REGION)

model_id = ssm.get_parameter(Name="/genai-lab/model-id")["Parameter"]["Value"]
messages = [{"role": "user", "content": [{"text": "Explain what a vector database is in three sentences."}]}]

def stream_once():
    response = bedrock.converse_stream(modelId=model_id, messages=messages, inferenceConfig={"maxTokens": 300})
    usage = None
    for event in response["stream"]:
        if "contentBlockDelta" in event:
            print(event["contentBlockDelta"]["delta"].get("text", ""), end="", flush=True)
        elif "messageStop" in event:
            print("\n\nstopReason:", event["messageStop"]["stopReason"])
        elif "metadata" in event:
            usage = event["metadata"]["usage"]
    return usage

for attempt in range(4):
    try:
        usage = stream_once()
        break
    except ClientError as e:
        if e.response["Error"]["Code"] != "ThrottlingException" or attempt == 3:
            raise
        wait = 2 ** attempt + random.uniform(0, 0.5)
        print(f"Throttled, retrying in {wait:.1f} seconds")
        time.sleep(wait)

print("Model:", model_id)
print("Input tokens:", usage["inputTokens"], "Output tokens:", usage["outputTokens"])
PY
python3 stream.py
```

The output streams as before and ends with `Model:` followed by the Nova 2 Lite ID, then the token counts. You will probably not see a throttling message; the loop is there for busy days. The SDK also retries throttling on its own first, so this loop only runs when those retries are used up. Any other error, such as `AccessDeniedException`, is raised at once, because retrying it would not help.

## Switch models without editing the script

1. In **Parameter Store**, choose `/genai-lab/model-id`, then **Edit**.
2. Paste the second model's ID into **Value** and choose **Save changes**. The parameter is now version 2.

CLI fallback:

```bash
aws ssm put-parameter --name /genai-lab/model-id --type String \
  --value "<second-model-id>" --overwrite --region us-east-1
```

3. Run the same script again:

```bash
python3 stream.py
```

The answer streams from the second model: the wording differs, `Model:` shows the new ID, and the token counts change because each model counts tokens in its own way. You did not touch the code.

If you see `ValidationException`, check the ID for typos and confirm the model supports streaming with the Converse API in us-east-1.

## Check your work

- The first run streamed text from Amazon Nova 2 Lite and printed input and output token counts.
- After you changed only the `/genai-lab/model-id` parameter, the second run streamed text from the second model, printed its ID, and printed token counts again.
- The script contains a `ThrottlingException` retry loop with growing waits and prints which model answered.

## Clean up

Delete the parameter, or keep it for later labs (standard parameters cost nothing):

```bash
aws ssm delete-parameter --name /genai-lab/model-id --region us-east-1
```

Remove the script if you like with `rm stream.py`. Nothing else was created. Your budget from the account set-up keeps running.
