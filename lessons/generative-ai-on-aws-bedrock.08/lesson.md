# The Converse API in Python: messages, system prompts, streaming and images

The Ridgeway Gear assistant needs three things from its first real code: answer a customer's question in the shop's voice, remember what was said a moment ago, and show the answer as it is written instead of after a long pause. Later it should also read a photo of a damaged boot. The Converse API does all four with one request shape, and this page walks through each.

## The basic call

Create a `bedrock-runtime` client and call `converse` with a model ID, a list of messages, an optional system prompt and optional inference settings.

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
MODEL_ID = "us.amazon.nova-2-lite-v1:0"

system = [{"text": "You are the Ridgeway Gear help desk. Answer briefly and politely."}]
messages = [{"role": "user", "content": [{"text": "Do you ship to Canada?"}]}]

resp = client.converse(
    modelId=MODEL_ID,
    system=system,
    messages=messages,
    inferenceConfig={"maxTokens": 400, "temperature": 0.2},
)
print(resp["output"]["message"]["content"][0]["text"])
print(resp["stopReason"], resp["usage"], resp["metrics"]["latencyMs"])
```

- **system** holds stable instructions: the assistant's role, rules and tone.
- **messages** alternate between the `user` and `assistant` roles, starting with `user`.
- Each message has a list of **content blocks**. A block can be `text`, `image`, `document`, `toolUse` or `toolResult`.

## Reading the response

| Field | What it tells you |
|---|---|
| `output.message.content` | The answer, as content blocks (usually one text block) |
| `stopReason` | Why it stopped: `end_turn` (finished), `max_tokens` (hit the cap), `tool_use` (wants a tool), `guardrail_intervened` (a guardrail acted) |
| `usage` | `inputTokens`, `outputTokens` and `totalTokens`, which drive cost |
| `metrics.latencyMs` | How long the call took, in milliseconds |

Always check `stopReason` before you trust the text. A `max_tokens` stop means the answer is incomplete, so you might raise the cap, ask for a shorter answer, or tell the user the reply was cut off. A `tool_use` stop means the model is waiting for your code to run a tool, which is the subject of tool use. A `guardrail_intervened` stop means the text you received is the guardrail's blocked message, not the model's answer.

Log `usage` with every call from the start. It is the simplest way to see what each feature costs, and it makes later cost work far easier.

## Multi-turn chat: you send the whole conversation

The Converse API is **stateless**. It does not remember earlier calls. To continue a conversation, append the assistant's reply and the next user message, and send the whole list again:

```python
messages.append(resp["output"]["message"])
messages.append({"role": "user", "content": [{"text": "How long does that take?"}]})
resp = client.converse(modelId=MODEL_ID, system=system, messages=messages)
print(resp["usage"]["inputTokens"])
```

The input token count grows on every turn, because the history is sent again each time. Long chats cost more per turn, which is why production assistants trim or summarise old history. A common approach is to keep the last few turns in full and replace older turns with a short summary written by a small, cheap model. The system prompt is also sent on every call, so keep it focused.

## Streaming with ConverseStream

With `converse`, the user waits until the whole answer is ready. `converse_stream` returns events as the model writes, so words appear straight away.

```python
resp = client.converse_stream(modelId=MODEL_ID, system=system, messages=messages)
for event in resp["stream"]:
    if "contentBlockDelta" in event:
        print(event["contentBlockDelta"]["delta"].get("text", ""), end="", flush=True)
    elif "messageStop" in event:
        print("\nstop:", event["messageStop"]["stopReason"])
    elif "metadata" in event:
        print("usage:", event["metadata"]["usage"])
```

The events arrive in order: `messageStart`, then `contentBlockDelta` events carrying pieces of text, then `contentBlockStop` and `messageStop` with the stop reason, and finally `metadata` with usage and latency. Streaming needs the `bedrock:InvokeModelWithResponseStream` permission.

## Images and documents

Multimodal models such as Amazon Nova Lite and Nova 2 Lite accept images and documents as content blocks next to text:

```python
with open("boot.png", "rb") as f:
    image_bytes = f.read()

messages = [{"role": "user", "content": [
    {"image": {"format": "png", "source": {"bytes": image_bytes}}},
    {"text": "Describe the damage to this boot in one sentence."},
]}]
resp = client.converse(modelId=MODEL_ID, messages=messages)
```

boto3 takes the raw bytes; you don't encode them yourself. A document block works the same way, with a `format` such as `pdf`, a `name` and the bytes. Size limits and supported formats differ by model, so check the model card.

## Try it

1. Open AWS CloudShell in `us-east-1`.
2. Save the basic call as `converse_basic.py` and run `python3 converse_basic.py`. Note the stop reason and usage.
3. Add the multi-turn lines and run it again. Compare the input tokens of the two calls.
4. Save the streaming example as `converse_stream.py` (with the client, system and messages lines from the basic call) and watch the text appear.
5. Set `maxTokens` to 40 and confirm that `stopReason` is `max_tokens`.

These calls cost a fraction of a cent and create no resources. Keep the scripts; later labs reuse them.

## Common mistakes

- Expecting the API to remember the last call; you must send the history yourself.
- Starting the messages list with an `assistant` message, or putting two `user` messages in a row.
- Ignoring `stopReason` and showing a cut-off answer as if it were complete.
- Forgetting the streaming permission when moving from `converse` to `converse_stream`.

## Key terms

- **Converse API**: Bedrock's common request shape for chatting with most models.
- **Content block**: one piece of a message, such as text, an image, a document or a tool call.
- **stopReason**: why the model stopped writing.
- **Stateless**: the API keeps no memory between calls.
- **ConverseStream**: the streaming version of Converse, which returns events as text is generated.
