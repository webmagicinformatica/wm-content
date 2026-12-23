# Calling Amazon Bedrock: InvokeModel, the Converse API and streaming

You write a few lines of Python that call one model on Amazon Bedrock. A month later you want to try a model from another provider, and the request body you built no longer fits: different field names, a different response shape. Then users complain that they stare at a blank screen for several seconds. Both problems are solved by choosing the right runtime API and reading its response properly.

## Two API styles on one endpoint

All model calls go to the **Amazon Bedrock runtime** (`bedrock-runtime` in the SDKs and the AWS CLI). It offers two styles:

| | InvokeModel / InvokeModelWithResponseStream | Converse / ConverseStream |
|---|---|---|
| Request body | Each provider's own JSON format | One message format for every model |
| Response | Each provider's own format | One format with output, stopReason and usage |
| Switching models | Rewrite request and parsing code | Usually change only the model ID |
| Typical use | A provider-specific feature, embeddings, image models | Chat and text generation across providers |

For example, an `InvokeModel` call to an Anthropic Claude model sends Anthropic's message body, including its own `anthropic_version` and `max_tokens` fields; an Amazon Nova model expects a different body. `Converse` hides those differences.

## A Converse request

A Converse request has a few parts:

- **modelId**: a model ID or an **inference profile ID** (for example one starting with `us.` or `global.`), copied from the model catalog.
- **messages**: a list of turns, each with a `role` of `user` or `assistant` and a list of **content blocks**: `text`, `image` or `document`.
- **system**: optional instructions such as role, rules and tone, kept apart from the conversation.
- **inferenceConfig**: `maxTokens`, `temperature`, `topP` and `stopSequences`.
- **additionalModelRequestFields**: model-specific settings that Converse does not name, such as `top_k` for some models.

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
response = client.converse(
    modelId="<inference-profile-id>",
    system=[{"text": "You are a concise assistant for a bookshop."}],
    messages=[{"role": "user", "content": [{"text": "Suggest a title for a tea guide."}]}],
    inferenceConfig={"maxTokens": 200, "temperature": 0.3},
)
print(response["output"]["message"]["content"][0]["text"])
print(response["stopReason"], response["usage"])
```

## Reading the response

The response holds the model's **output message** (role `assistant` with content blocks), the **stopReason** and the **usage**.

| stopReason | Meaning | What to do |
|---|---|---|
| `end_turn` | The model finished naturally | Use the answer |
| `max_tokens` | Your `maxTokens` limit cut the answer off | Raise the limit or ask for less |
| `stop_sequence` | A stop sequence you set was produced | Expected, if you set one |
| `tool_use` | The model wants your application to run a tool | Run it and send back a tool result |
| `guardrail_intervened` | A guardrail blocked or changed content | Show the blocked message, log it |

**usage** reports `inputTokens`, `outputTokens` and `totalTokens`, the numbers you are billed on. Check stopReason every time: a `max_tokens` answer can look complete in a log but end mid-sentence.

## Converse is stateless

Bedrock does not remember earlier calls. To hold a conversation, your application keeps the history and sends it each turn: append the assistant's output message to the list, add the next user message, and call Converse again with the whole list. Turns alternate between user and assistant. Longer history means more input tokens, so long chats need trimming or summarising, and the history usually lives in a store such as a database keyed by session.

## Streaming with ConverseStream

With `converse_stream`, text arrives as it is generated, so users see the first words almost at once. The response is a stream of events:

- `messageStart`: the assistant's turn begins.
- `contentBlockDelta`: a small piece of text (repeated many times).
- `messageStop`: the turn ends, with the stopReason.
- `metadata`: usage and latency metrics, at the end.

```python
response = client.converse_stream(
    modelId="<inference-profile-id>",
    messages=[{"role": "user", "content": [{"text": "Describe green tea in three sentences."}]}],
)
for event in response["stream"]:
    if "contentBlockDelta" in event:
        print(event["contentBlockDelta"]["delta"].get("text", ""), end="", flush=True)
    elif "messageStop" in event:
        print("\nstopReason:", event["messageStop"]["stopReason"])
    elif "metadata" in event:
        print("usage:", event["metadata"]["usage"])
```

Streaming does not make the full answer faster; it improves the time to the first token, which is what users feel.

## Structured outputs

When code must parse the answer, ask for **structured outputs**: you add a JSON schema to the Converse request's output configuration, and the model must return JSON that matches it. Every object in the schema must set `additionalProperties` to `false`. Not every model supports it, and the first request with a new schema can take longer while the schema is prepared. Check the current Amazon Bedrock documentation for the exact field names and supported models. For models without it, a tool whose input schema is your JSON schema, with the tool choice forced, gives a similar result.

## Other ways in

- **OpenAI-compatible endpoints**: Bedrock also offers Chat Completions and Responses APIs, so code written for those APIs can call supported models with small changes.
- **Amazon Bedrock API keys**: bearer tokens for tools that cannot sign AWS requests. **Short-term keys** (up to 12 hours, with the permissions of the IAM identity that created them) are recommended; **long-term keys** are tied to an IAM user and meant only for exploration. The SDKs read a key from the `AWS_BEARER_TOKEN_BEDROCK` environment variable.

Check the current documentation for supported models and endpoints.

## Try it

1. Open AWS CloudShell in a Region where you use Amazon Bedrock and copy a low-cost model's inference profile ID from the model catalog.
2. Save the first Python example as `call.py`, paste the ID, and run `python3 call.py`. Note the stopReason and usage.
3. Set `maxTokens` to 10 and run it again; the stopReason becomes `max_tokens`.
4. Run the streaming example and watch the text arrive in pieces.
5. Clean up: delete the script files if you like; nothing else was created.

## Exam tips

- "Switch providers with minimal code change" points to the **Converse API**; provider-specific bodies point to **InvokeModel**.
- An answer that ends mid-sentence with stopReason `max_tokens` needs a higher `maxTokens` or a shorter request.
- Conversation memory is the **application's** job: Converse is stateless and needs the full history each turn.
- Guaranteed valid JSON points to **structured outputs** with a JSON schema.
- Users waiting too long for the first words points to **ConverseStream**.

## Key terms

- **Content block**: one piece of a message, such as text, an image or a document.
- **stopReason**: why the model stopped generating.
- **usage**: input and output token counts for a call.
- **Stateless API**: each call stands alone; the caller supplies any history.
- **Structured outputs**: JSON responses constrained to a schema you provide.
