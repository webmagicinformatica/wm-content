from h import *
L = Lesson("02", "llmops-anatomy-of-llm-app", "Every box on the request path, and what can go wrong in it")
L.l("t1","title","A user says the helpdesk bot gave a confident, wrong answer. Was it the model, the documents, the prompt, or something in between?")
L.l("t2","title","To answer that quickly, you need a map of every part of a production language model application, and what can fail, cost money or leak data at each one.")
L.l("a1","path","Think of a restaurant. The dish matters, but so do the order taking, the recipe card, the stock room, the health inspector and the bill. The model is only the dish.")
L.l("a2","path","A request starts at the client and reaches your API service. Input guardrails check it first: is it on topic, too long, or trying to inject instructions?")
L.l("a3","path","Next comes prompt assembly. Your code fills a versioned prompt template with the question and with context from retrieval and tools, for example the most relevant help articles.")
L.l("a4","path","The assembled prompt goes through an AI gateway, one front door that holds keys, limits and fallbacks, to the model. That model may be a hosted API or your own inference server.")
L.l("a5","path","On the way back, output guardrails check the answer for format, policy and personal data before the response reaches the user.")
L.l("a6","path","Every one of these boxes can fail, cost money or leak data. That is the lens to keep in mind as you read the rest of the map.")
L.l("b1","support","Around that path sit the supporting systems. A prompt and config store keeps prompt versions and model settings in one place.")
L.l("b2","support","Evaluation sets and an eval runner in CI test every change before release. Tracing and metrics show where time and tokens went.")
L.l("b3","support","Logs of prompts and responses help you debug, but they need privacy controls. Feedback capture, cost reporting and secrets management complete the picture.")
L.l("f1","failures","Now light up the map with failures. A slow first token usually points to a long prompt or a busy model server.")
L.l("f2","failures","Timeouts and rate limit errors come from the provider, or from limits in your gateway. An invented answer often means retrieval came back empty, so the model guessed.")
L.l("f3","failures","Malformed JSON shows up at output validation. Prompt injection can arrive through documents the retriever fetched, not only through the user's question.")
L.l("f4","failures","And a cost spike usually means long prompts, growing chat history, or a loop that keeps calling the model.")
L.l("e1","lab","The lab app follows the same map, only smaller. It is a FastAPI helpdesk for a fictional product, Nimbus Notes.")
L.l("e2","lab","A keyword retriever searches six help articles, on topics such as export, sharing and sync. A prompt file, answer v1, holds the instructions.")
L.l("e3","lab","And one small function calls any OpenAI-compatible endpoint. In your Codespace, that endpoint is Ollama, running a small open model.")
L.l("s1","swap","That last detail matters more than it looks. Many servers accept the OpenAI-compatible chat completions API: Ollama, vLLM, SGLang, gateways and many hosted providers.")
L.l("s2","swap","So your code sends the same request body, a model name and a list of messages, wherever the model runs.")
L.l("s3","swap","To swap the model, you change a base URL and a model name in configuration. The code that calls the model stays the same.")
L.l("s4x","swap","Compatibility is not perfect. Providers differ in extra parameters, structured output options and error details, so keep provider-specific code at the edge and run your evals whenever you switch.")
L.l("e4","lab","Every answer comes back with its sources, the model, the prompt version, the token counts and the latency, so you can explain it later.")
L.l("q1","quiz","Quick question. Users report confident answers about features that don't exist, but only for certain topics. Which component do you suspect first?")
L.l("q2","quiz","Retrieval. If no help article matches, the prompt carries no context and the model guesses. Check what the retriever returned for those questions.")
L.l("r1","recap","So, the model is only one box. The request passes guardrails, prompt assembly, retrieval, the gateway and output checks.")
L.l("r2","recap","Supporting systems, from evals in CI to tracing, cost reports and secrets, keep the whole path healthy.")
L.l("r3","recap","Each symptom points to a component, and an OpenAI-compatible API lets you swap the model behind one function.")
L.l("o1","outro","Next, we'll look at choosing a model by quality, speed and cost.")

L.s("title","title","Anatomy of an LLM application in production",["The model is only one box on the path"])
L.s("path","diagram","The request path",["Client -> API service","API service -> Input guardrails -> Prompt assembly","Prompt assembly -> Retrieval and tools: context","Prompt assembly -> AI gateway -> Model","Model -> Output guardrails -> Client: response"],
    [("a2","client"),("a2","guardrails"),("a3","retrieval"),("a4","gateway"),("a5","output")])
L.s("support","bullets","The supporting systems",["**Prompt and config store**","**Eval sets** and a runner in CI","**Tracing and metrics**","Prompt logs with **privacy controls**","Feedback, **cost reports** and secrets"],
    [("b1","store"),("b2","evaluation"),("b2","tracing"),("b3","privacy"),("b3","cost")])
L.s("failures","compare","Symptom and where to look",["Symptom | Where to look","Slow first token | Long prompt or busy model","Timeouts and rate limits | Provider or gateway","Invented answer | Empty retrieval","Injected instructions | Retrieved documents","Cost spike | Long prompts or loops"],
    [("f1","slow"),("f2","timeouts"),("f2","invented"),("f3","injection"),("f4","cost")])
L.s("lab","diagram","The lab app: Nimbus Notes helpdesk",["Client -> FastAPI app: POST /ask","FastAPI app -> Keyword retriever: six articles","FastAPI app -> answer_v1.txt prompt","FastAPI app -> Ollama: OpenAI-compatible API"],
    [("e1","FastAPI"),("e2","retriever"),("e2","prompt"),("e3","Ollama")])
L.s("swap","code","Swap the model, keep the code",["Same request body everywhere","Change **base URL** and **model** only"],
    code="# Ollama in the Codespace\nLLM_BASE_URL=http://localhost:11434/v1\nLLM_MODEL=qwen2.5:1.5b\n\n# vLLM on a GPU server (default port 8000)\nLLM_BASE_URL=http://localhost:8000/v1\nLLM_MODEL=Qwen/Qwen2.5-1.5B-Instruct",
    language="bash", cues=[("s1","Ollama"),("s3","swap")])
L.s("quiz","quiz","Confident answers about features that don't exist, on some topics only. Suspect first?",["The AI gateway's rate limits","The retrieval step","The output JSON validator","The secrets manager"],[("q2","Retrieval")],answer="B")
L.s("recap","recap","Quick recap",["The model is **one box** on a longer path","**Supporting systems** keep the path healthy","Symptoms point to **components**","An **OpenAI-compatible API** makes models swappable"],
    [("r1","model"),("r2","supporting"),("r3","symptom"),("r3","OpenAI-compatible")])
L.s("outro","outro","Thanks for learning with us",["Next: choosing a model by quality, speed and cost"])

NOTES = r"""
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
"""
L.save(NOTES, "A production LLM application is much more than a model: the request passes input guardrails, prompt assembly, retrieval, an AI gateway and output checks, with evals, tracing, logging, feedback and cost reporting around it. You will learn which component to suspect for common symptoms, and why an OpenAI-compatible API lets you swap the model behind one function.",
 ["LLMOps","GenerativeAI"], ["LLM application architecture","LLM request path","AI gateway","guardrails","RAG architecture","OpenAI-compatible API","LLM troubleshooting","LLMOps"])
