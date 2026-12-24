# Calling AI model APIs from Python: Anthropic and OpenAI SDKs

An alert fires at night with forty lines of log output. You'd like a script to send those lines to an AI model and get back two plain sentences: what broke and where to look first. That is one HTTP request to a hosted model API, and the providers' official Python SDKs make it a few lines of code. Like calling a very fast expert on the phone who bills by the word, it pays to plan the question, keep the call short and watch the meter.

## Hosted model APIs

You don't run these models yourself; you call them over HTTPS:

- **Anthropic** (the Claude models) and **OpenAI** offer their own APIs and official Python SDKs: `anthropic` and `openai` on PyPI.
- The same families of models are also offered through cloud platforms, such as **Amazon Bedrock**, **Microsoft Foundry** and **Google Vertex AI**, which bill through your cloud account and use its identities. The provider SDKs include clients for some of these platforms.

Add an SDK with `uv add anthropic` or `uv add openai`.

## Keys stay out of code

Each SDK reads its key from an environment variable when you create the client with no arguments: `ANTHROPIC_API_KEY` for `anthropic.Anthropic()`, `OPENAI_API_KEY` for `openai.OpenAI()`. (The Anthropic SDK can also use a sign-in from Anthropic's own command-line tool, `ant auth login`.) Never write a key in code, never commit it, and never log it. Treat it like a password: it spends your money.

## The request and the response

A request names:

- the **model ID**, the exact model to use;
- a **system prompt** (Anthropic's `system`, OpenAI's `instructions`): standing instructions such as role and format;
- the **messages** or input: what the user is asking;
- a **maximum number of output tokens**, a hard cap on the length (and cost) of the answer.

The response carries the generated **content**, a **stop reason** (why the model stopped: it finished, or it hit the token cap) and **usage**: how many input and output tokens you were billed for. Both SDKs return it as a typed object, so your editor can show its fields and you don't dig through raw JSON.

```python
import os
import anthropic

client = anthropic.Anthropic(max_retries=3, timeout=30.0)   # key from ANTHROPIC_API_KEY

response = client.messages.create(
    model=os.environ["MODEL"],
    max_tokens=1024,
    system="You are an on-call assistant. Answer in two short sentences.",
    messages=[{"role": "user", "content": "Summarise: ERROR web-01 disk 97% full"}],
)

text = next(b.text for b in response.content if b.type == "text")
print(text)
print(response.stop_reason, response.usage.input_tokens, response.usage.output_tokens)
```

`response.content` is a list of blocks; the code picks the text block. A `stop_reason` of `max_tokens` means the answer was cut off.

The OpenAI SDK's current interface is the **Responses API**:

```python
from openai import OpenAI

client = OpenAI(max_retries=3, timeout=30.0)   # key from OPENAI_API_KEY

response = client.responses.create(
    model=os.environ["MODEL"],
    instructions="You are an on-call assistant. Answer in two short sentences.",
    input="Summarise: ERROR web-01 disk 97% full",
    max_output_tokens=1024,
)
print(response.output_text)
print(response.usage.input_tokens, response.usage.output_tokens)
```

The shapes differ in detail, but the ideas are the same.

## Model IDs belong in config

Providers release new models and retire old ones regularly. Read the model ID from configuration (an environment variable or a config file), not from code, and **check the provider's current model list** when you choose one. Then changing models is a config change, and you can try a new model without touching the code.

## Streaming

A long answer can take many seconds. **Streaming** delivers the text as it is generated, so a person sees progress, and long requests don't run into HTTP timeouts:

```python
with client.messages.stream(model=os.environ["MODEL"], max_tokens=1024,
                            messages=[{"role": "user", "content": "Explain this log..."}]) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
```

The OpenAI SDK streams with `client.responses.create(..., stream=True)`, yielding events.

## Errors and limits

| Problem | What you see |
|---|---|
| Too many requests | `RateLimitError` (HTTP 429) |
| Provider busy | a 5xx error; the Anthropic SDK has `OverloadedError` for its overloaded response |
| No answer in time | `APITimeoutError` |
| Network failure | `APIConnectionError` |
| Wrong key | `AuthenticationError` (401) |

Both SDKs **already retry** connection errors, timeouts, 429 and server errors with backoff (twice by default). Set `max_retries` and `timeout` on the client instead of writing your own retry loop, and catch the specific errors for what's left: a clear message and a non-zero exit, or a fallback.

## Cost

You pay per **input token** and per **output token**, at prices that vary by model; check the provider's current pricing page. To keep the meter low:

- set `max_tokens` to what the answer really needs;
- send only the relevant lines, not a whole log file;
- log `usage` for every call, so you can see the cost of a job;
- start with a smaller, cheaper model and move up only if quality requires it.

## Data you must not send

Anything you send leaves your systems. Don't send secrets, keys, passwords, or personal data you are not allowed to share. Redact log lines before sending them, and check your organisation's rules for AI services.

## Try it

1. Run `uv add anthropic` (or `openai`) in a scratch project.
2. Set `MODEL` to a model ID from the provider's current model list, and set your API key as an environment variable in your shell (not in a file you commit).
3. Run the matching example above. Print the stop reason and the token usage.
4. Lower `max_tokens` to 10 and run it again; notice the `max_tokens` stop reason.
5. Clean up: unset the key variable, and delete or limit the key in the provider's console if you created it only for this.

## Common mistakes

- A key written in a script or committed to Git.
- A model ID hard-coded in many places, breaking when the model is retired.
- Ignoring the stop reason and using a truncated answer.
- Writing a retry loop around an SDK that already retries.
- Sending whole log files with personal data to an external service.

## Key terms

- **Model API**: a hosted HTTP service that runs a model for you.
- **SDK**: the provider's official library for calling its API.
- **System prompt**: standing instructions that shape every reply.
- **Token**: a small unit of text; usage and price are counted in tokens.
- **Stop reason**: why the model stopped producing output.
- **Streaming**: receiving the answer piece by piece as it is generated.
