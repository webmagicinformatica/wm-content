# Lab: Troubleshoot Amazon Bedrock API errors: access, validation, context size and timeouts

**Goal:** cause the common Amazon Bedrock API failures on purpose, read each error the way you would in production, and fix it: a missing permission (`AccessDeniedException`), a wrong model ID or parameter (`ValidationException`), an input that is too long for the model, an output cut off by `max_tokens`, and a client timeout. You finish with a short triage table.

**Where and cost:** your own AWS account, in AWS CloudShell and the IAM console, Region US East (N. Virginia) `us-east-1`. About 25 minutes. A dozen short calls on a low-cost model cost a fraction of a cent (the oversized request is rejected and not charged); check the current Amazon Bedrock pricing page. IAM roles are free. Delete the role at the end.

**Before you start:**

- Have the **US cross-Region inference profile ID** of your low-cost text model from the first lab.
- Sign in as your admin identity and open **AWS CloudShell** in `us-east-1`. Use one tab for the whole lab.

## 1. `AccessDeniedException`: a role that can't call the model

Create a role that your admin identity can assume, allowed to call only the Titan embeddings model:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws iam create-role --role-name aip-narrow-caller --assume-role-policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"AWS\":\"arn:aws:iam::$ACCOUNT:root\"},\"Action\":\"sts:AssumeRole\"}]}" \
  --query Role.Arn --output text
aws iam put-role-policy --role-name aip-narrow-caller --policy-name only-embeddings --policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"bedrock:InvokeModel","Resource":"arn:aws:bedrock:us-east-1::foundation-model/amazon.titan-embed-text-v2:0"}]}'
sleep 15
```

Call your text model as that role:

```bash
export MODEL_ID="<inference-profile-id>"
eval $(aws sts assume-role --role-arn arn:aws:iam::$ACCOUNT:role/aip-narrow-caller --role-session-name t \
  --query 'Credentials.[`export AWS_ACCESS_KEY_ID=`,AccessKeyId,`;export AWS_SECRET_ACCESS_KEY=`,SecretAccessKey,`;export AWS_SESSION_TOKEN=`,SessionToken]' \
  --output text | tr -d '\t')
aws sts get-caller-identity --query Arn --output text
aws bedrock-runtime converse --model-id "$MODEL_ID" \
  --messages '[{"role":"user","content":[{"text":"hi"}]}]' 2>&1 | tail -2
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
aws sts get-caller-identity --query Arn --output text
```

The first identity line shows `assumed-role/aip-narrow-caller/t`. The call fails with `AccessDeniedException` and a message naming the role, the action `bedrock:InvokeModel` and the **resource** it was denied on. The last line shows you are back as your admin identity.

How to read it: the message tells you **who** (the role), **what** (the action) and **on which resource**. With a cross-Region inference profile, the policy must allow the **inference profile** ARN and the **foundation model** ARNs in every Region the profile routes to. If the policy looks right, check service control policies, permissions boundaries, and whether the model needs one-time access or use-case details.

## 2. `ValidationException`: wrong model ID and wrong parameters

```bash
aws bedrock-runtime converse --model-id us.not-a-model-v1:0 \
  --messages '[{"role":"user","content":[{"text":"hi"}]}]' 2>&1 | tail -1
aws bedrock-runtime converse --model-id "$MODEL_ID" --inference-config temperature=3 \
  --messages '[{"role":"user","content":[{"text":"hi"}]}]' 2>&1 | tail -1
aws bedrock-runtime converse --model-id "$MODEL_ID" \
  --messages '[{"role":"assistant","content":[{"text":"hi"}]}]' 2>&1 | tail -1
```

Three `ValidationException` errors: the model identifier is invalid; the temperature is out of range; the conversation must start with a `user` message. Validation errors never succeed on retry, so retrying them only wastes time: fix the request. A model ID that works in one Region and not another, or a model ID used where an inference profile is required, also shows up here.

## 3. Too much input for the model

Every model has a maximum input size. New text models often accept hundreds of thousands of tokens, so testing their limit would send (and pay for) a huge prompt. Use a model with a small, documented limit instead: Amazon Titan Text Embeddings V2 accepts up to 8,192 tokens or 50,000 characters. Send it about 100,000 characters:

```bash
python3 - <<'PY'
import json, boto3
from botocore.exceptions import ClientError
rt = boto3.client("bedrock-runtime", region_name="us-east-1")
big = "The quick brown fox jumps over the lazy dog. " * 2200
try:
    rt.invoke_model(modelId="amazon.titan-embed-text-v2:0", body=json.dumps({"inputText": big}))
    print("accepted")
except ClientError as e:
    print(e.response["Error"]["Code"], "-", e.response["Error"]["Message"][:160])
PY
```

You see a `ValidationException` saying the input is too long (over the character or token limit). A rejected request isn't charged. Text models fail the same way when a prompt plus retrieved chunks plus conversation history exceeds their context window. The fixes are on your side: count or estimate tokens before calling, retrieve fewer and shorter chunks, summarise older conversation turns, or choose a model with a larger window. Truncating silently is worse than failing: the model answers from half the document.

## 4. An answer cut off by `max_tokens`

```bash
aws bedrock-runtime converse --model-id "$MODEL_ID" --inference-config maxTokens=15 \
  --messages '[{"role":"user","content":[{"text":"List ten tips for writing clear emails."}]}]' \
  --query '[stopReason, usage.outputTokens, output.message.content[0].text]' --output text
```

No error at all: `stopReason` is `max_tokens`, and the list stops mid-way. This is the quietest failure: always check `stopReason` in code. An app that parses JSON from a cut-off answer fails later with a confusing parse error.

## 5. A client timeout

```bash
python3 - <<'PY'
import os, boto3
from botocore.config import Config
from botocore.exceptions import ReadTimeoutError
rt = boto3.client("bedrock-runtime", region_name="us-east-1",
                  config=Config(read_timeout=1, retries={"max_attempts": 0}))
try:
    rt.converse(modelId=os.environ["MODEL_ID"], inferenceConfig={"maxTokens": 800},
                messages=[{"role": "user", "content": [{"text": "Write a 500-word story about a lighthouse."}]}])
    print("finished within 1 second")
except ReadTimeoutError as e:
    print("ReadTimeoutError:", e)
PY
```

You see `ReadTimeoutError`: the client gave up after 1 second while the model was still writing. The fixes: set a read timeout that fits the longest answer you expect (the default is 60 seconds), use **streaming** (`ConverseStream`) so the first words arrive quickly, or move long jobs to an asynchronous pattern. Don't retry a timeout blindly: the request may still be running and costing money.

## 6. Throttling, without causing it

You don't need to overload your account to recognise throttling: the error is `ThrottlingException` (HTTP 429), and the `InvocationThrottles` metric in **CloudWatch > Metrics > Bedrock** counts it. The fixes, in order: SDK retries with backoff (`retries={"mode": "adaptive"}`), cross-Region inference profiles, smoothing traffic with a queue, and asking for a higher quota in **Service Quotas** (search for Amazon Bedrock and your model).

## The triage table

| Symptom | Retry? | First thing to check |
|---|---|---|
| `AccessDeniedException` | No | the identity, action and resource in the message; profile and model ARNs; SCPs |
| `ValidationException` | No | model ID and Region, parameter ranges, message order, input size |
| `stopReason: max_tokens` | No | `maxTokens`, and prompts that ask for long output |
| `ReadTimeoutError` | Carefully | client `read_timeout`, streaming |
| `ThrottlingException` | Yes, with backoff | `InvocationThrottles`, quotas, cross-Region inference |
| `ServiceUnavailableException`, `InternalServerException` | Yes, with backoff | AWS Health, then fall back to another model |

## Check your work

- You caused and read an `AccessDeniedException` naming the role, action and resource, three `ValidationException` errors, a context-size error, a `max_tokens` stop and a `ReadTimeoutError`.
- You can say which of them are worth retrying.

## Clean up

```bash
aws iam delete-role-policy --role-name aip-narrow-caller --policy-name only-embeddings
aws iam delete-role --role-name aip-narrow-caller
```

## Troubleshooting

- **The first call succeeds instead of failing**: the role's temporary credentials weren't used; check that `get-caller-identity` shows `assumed-role/aip-narrow-caller` before the call.
- **`AccessDenied` on `sts:AssumeRole`**: wait 15 seconds after creating the role and try again; new roles take a moment to work.
- **Later commands fail with `ExpiredToken` or `AccessDenied`**: the role's credentials are still exported; run the `unset` line from step 1.
- **Step 3 prints `accepted`**: the embedding model's limit has changed; check its model card and make the input larger.
