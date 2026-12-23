# Endpoints and APIs: bedrock-runtime, Converse, InvokeModel and the OpenAI-compatible APIs

A developer joins the Ridgeway Gear team with a working chatbot written for the OpenAI SDK. Another teammate has a script that calls a Bedrock model with a JSON body copied from an old blog post. A third wants to start fresh in Python. All three can use Bedrock, but they will call different APIs. Knowing which endpoint and which API fits each case saves rewrites later.

## Control plane and data plane

Bedrock splits its APIs by job. In boto3, each job has its own client.

| Client | What it does | Examples |
|---|---|---|
| `bedrock` | Control plane: manage resources | List models, create guardrails, knowledge bases, evaluation and customisation jobs |
| `bedrock-runtime` | Data plane: inference | Converse, ConverseStream, InvokeModel, ApplyGuardrail |
| `bedrock-agent-runtime` | Knowledge base queries | Retrieve, RetrieveAndGenerate |
| `bedrock-agentcore` and `bedrock-agentcore-control` | Amazon Bedrock AgentCore | Invoke and manage agents and their services |

A common first error is calling `converse` on the `bedrock` client. Inference always goes through `bedrock-runtime`.

## bedrock-runtime: the recommended inference endpoint

The `bedrock-runtime` endpoint (for example `bedrock-runtime.us-east-1.amazonaws.com`) offers several APIs:

- **Converse and ConverseStream**: one request shape for most models. Messages, a system prompt, inference settings and tools look the same whichever model you call. This is the API the labs use.
- **InvokeModel** (and InvokeModelWithResponseStream): you send each provider's native request body. Use it when you need a provider-specific feature that Converse doesn't expose.
- **OpenAI-compatible APIs** on the `/openai/v1` path: Chat Completions and Responses, for code written with the OpenAI SDK.
- **The Anthropic Messages API**, for code written with the Anthropic SDK.

## bedrock-mantle: the same engine, extra features

The second endpoint is `bedrock-mantle.<region>.api.aws`. It runs the same inference engine and offers the OpenAI-compatible Responses and Chat Completions APIs and the Anthropic Messages API. Choose it for features found only there: server-side tools, background requests for long jobs, and Projects and Workspaces for organising work.

Some features are only on `bedrock-runtime`: Guardrails, intelligent prompt routing and cross-Region inference profiles. If you need any of those, use `bedrock-runtime`.

**Per-token prices are the same on both endpoints**, so choose by features, not price.

## When to choose which

- **New AWS-native code**: Converse. One shape for many models makes it easy to swap models after an evaluation.
- **A provider-specific feature**: InvokeModel with that provider's body.
- **Existing OpenAI or Anthropic code**: keep the SDK, change the base URL and the key.
- **Server-side tools or background requests**: `bedrock-mantle`.

Not every model supports every API. The model card lists the APIs and endpoints each model supports.

## Worked example: one question, three ways

Converse, with the same shape for any model:

```python
import boto3

runtime = boto3.client("bedrock-runtime", region_name="us-east-1")
resp = runtime.converse(
    modelId="amazon.nova-micro-v1:0",
    messages=[{"role": "user", "content": [{"text": "What are Ridgeway Gear's store hours?"}]}],
)
print(resp["output"]["message"]["content"][0]["text"])
```

InvokeModel, with the Amazon Nova native body:

```python
import json
import boto3

runtime = boto3.client("bedrock-runtime", region_name="us-east-1")
body = {
    "schemaVersion": "messages-v1",
    "messages": [{"role": "user", "content": [{"text": "What are Ridgeway Gear's store hours?"}]}],
    "inferenceConfig": {"maxTokens": 300},
}
resp = runtime.invoke_model(modelId="amazon.nova-micro-v1:0", body=json.dumps(body))
print(json.loads(resp["body"].read())["output"]["message"]["content"][0]["text"])
```

The OpenAI SDK, pointed at Bedrock (install it with `pip install openai`; the key is an Amazon Bedrock API key, and the model must be one whose card lists Chat Completions on bedrock-runtime, such as `openai.gpt-oss-120b-1:0`; the Nova models used in the labs are reached with Converse instead):

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1",
    api_key=os.environ["AWS_BEARER_TOKEN_BEDROCK"],
)
resp = client.chat.completions.create(
    model=os.environ.get("MODEL_ID", "openai.gpt-oss-120b-1:0"),
    messages=[{"role": "user", "content": "What are Ridgeway Gear's store hours?"}],
)
print(resp.choices[0].message.content)
```

Read the three side by side. The Converse call is short because Bedrock translates its common shape into each provider's format for you. The InvokeModel call is longer because you do that translation yourself, and you must read the provider's response format too. The OpenAI SDK call looks exactly like code written for OpenAI, apart from the base URL and the key, which is what makes it a quick way to move an existing application.

Notice what changes: Converse and the OpenAI SDK use a common shape, while InvokeModel needs a body that matches the provider. Move from Nova to another provider and the InvokeModel body must change; the Converse call only needs a new model ID.

## Try it

1. Open AWS CloudShell in `us-east-1`.
2. Save the Converse example as `endpoints_converse.py` and run `python3 endpoints_converse.py`.
3. Save the InvokeModel example as `endpoints_invoke.py`, run it, and compare the code.
4. Change the Converse example's model ID to `us.amazon.nova-2-lite-v1:0` and run it again without changing anything else.

You only made model calls, costing a fraction of a cent, so there is nothing to clean up.

## Common mistakes

- Calling inference on the `bedrock` control-plane client instead of `bedrock-runtime`.
- Choosing `bedrock-mantle` and then finding that Guardrails or cross-Region profiles aren't available there.
- Choosing an endpoint because you think it is cheaper; per-token prices are the same.
- Assuming a model supports an API without checking its model card.

## Key terms

- **Control plane**: APIs that create and manage resources (`bedrock`).
- **Data plane**: APIs that run inference (`bedrock-runtime`).
- **Converse**: Bedrock's common request shape for most models.
- **InvokeModel**: inference with each provider's native request body.
- **bedrock-mantle**: a second inference endpoint with OpenAI-compatible and Messages APIs and extra features such as server-side tools.
