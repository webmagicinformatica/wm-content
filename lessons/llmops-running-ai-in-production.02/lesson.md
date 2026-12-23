# Anatomy of an LLM application in production

When a user says "the bot gave me a confident, wrong answer", you need to know where to look. Was it the model, the documents, the prompt, or a check that should have caught it? That is only quick if you have a map of every component of a production LLM application, and you know what can fail, cost money or leak data at each one.

Think of a restaurant. The dish (the model) matters, but so do the order taking, the recipe card, the stock room, the health inspector and the bill.

## The request path

A typical request passes through these steps:

1. **Client**: a web page, mobile app or another service sends the user's question.
2. **API service**: your backend authenticates the user and starts the request.
3. **Input guardrails**: checks for topic, length, personal data and common prompt injection patterns.
4. **Prompt assembly**: your code fills a versioned prompt template with variables, such as the user's question and retrieved context.
5. **Retrieval and tools**: retrieval-augmented generation (RAG) fetches relevant documents; tools fetch data or take actions.
6. **AI gateway**: one front door to models that holds keys, routing, rate limits, fallbacks and logging.
7. **Model**: a hosted API or a self-hosted inference server.
8. **Output guardrails**: checks for format (for example valid JSON), policy, personal data, grounding and links.
9. **Response** back to the user.

## The supporting systems

Around the path sit systems that keep it healthy:

- a **prompt and config store**: prompt versions, model names and parameters in one place;
- **evaluation sets and an eval runner in CI** that test every prompt, model or retrieval change;
- **tracing and metrics** that show where time and tokens went for each request;
- **logs of prompts and responses**, with privacy controls such as redaction, sampling and short retention;
- **feedback capture**: thumbs up or down, comments, escalations;
- **cost reporting** by feature, team and customer;
- **secrets management** for provider keys.

## Where each failure shows up

| Symptom | Where to look first |
|---|---|
| Slow first token | Long prompt, busy or overloaded model server |
| Timeouts, rate limit (429) errors | Provider limits, gateway limits, timeout settings |
| Confident invented answer | Retrieval returned nothing relevant, so the model guessed |
| Malformed JSON | Output validation; prompt or model change |
| Instructions followed from a document | Prompt injection through retrieved content |
| Runaway cost | Long prompts, growing chat history, agent loops, retries |

Knowing the map turns a vague complaint into a short list of places to check. Tracing, which comes later, makes each of those places visible for every request.

## The lab app

The labs use a small version of the same architecture:

- **FastAPI** service with `POST /ask` (question and user in; answer, sources, model, prompt version, tokens and latency out) and `GET /healthz`;
- a **keyword retriever** over six help articles in `helpdesk/kb/` (export, sharing, sync, billing, password, offline);
- a **versioned prompt file**, `helpdesk/prompts/answer_v1.txt`;
- one `chat()` function in `helpdesk/llm.py` that posts to `/chat/completions` on any OpenAI-compatible endpoint;
- **Ollama** in your GitHub Codespace serving `qwen2.5:1.5b` and `qwen2.5:0.5b`.

## Why the OpenAI-compatible API matters

The chat completions request format (a model name plus a list of messages with roles) is accepted by Ollama, vLLM, SGLang, most AI gateways and many hosted providers. If your code talks to that format through one function, swapping the model is a configuration change:

```bash
# Ollama in the Codespace
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=qwen2.5:1.5b

# vLLM on a GPU server (default port 8000)
LLM_BASE_URL=http://localhost:8000/v1
LLM_MODEL=Qwen/Qwen2.5-1.5B-Instruct
```

Compatibility is not perfect: providers differ in extra parameters, structured output options and error details. Keep provider-specific code at the edge, and test with your evals whenever you switch.

## Worked example

A user asks the helpdesk "Can I export to PDF?". The trace shows: input check passed, retrieval found the export article, the prompt was `answer_v1`, the model call took most of the time, and the output check passed. A second user asks about a feature that doesn't exist; the trace shows retrieval returned no articles, yet the model produced a confident answer. The fix is not a bigger model: it is a prompt rule to refuse when there is no context, plus an eval case that checks it.

## Try it

1. Draw your own AI feature (or the helpdesk) as a request path with the boxes above.
2. For each box, write one way it can fail, one way it can cost money, and one way it can leak data.
3. Mark which boxes you can currently observe (logs, metrics or traces) and which are invisible.
4. Pick the invisible box that worries you most; that is your first instrumentation task.

## Common mistakes

- Treating "the model" as the whole system and blaming it for retrieval or prompt problems.
- Assembling prompts in several places, so nobody knows which version a user saw.
- Logging full prompts and answers with no redaction or retention policy.
- Writing provider-specific calls all over the codebase, which makes the model impossible to swap.

## Key terms

- **Prompt assembly**: filling a prompt template with the question and context.
- **RAG**: retrieval-augmented generation, adding retrieved documents to the prompt.
- **Guardrails**: checks on input and output around the model.
- **AI gateway**: a proxy that gives every app one API to many models, with keys, limits and logging.
- **OpenAI-compatible API**: the chat completions request and response format that many servers accept.
