"""The planned outline of LLMOps: Running AI in Production (wm-lms BLUEPRINT, CB14-02).

Planned in a Claude session; the lessons, scripts, quizzes and labs are written in the session too (owner, 22 Dec:
no API key), in the generator's formats and saved with tools/ingest_answers.py. Run once to write courses/<slug>.yaml
and the lesson and lab meta files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/llmops-running-ai-in-production.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "llmops-running-ai-in-production"

WHERE = "a GitHub Codespace on your own copy of the lab repository, with a small open model running locally in Ollama"


def L(title, minutes, after, covers, show, *, analogy=""):
    item = {"ref": None, "kind": "course", "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def R(ref, title):
    """A shared library lesson reused as written: its title, length and brief are the library's. It keeps its one
    existing video; the renderer job names no course (P10-41), and its narration names no course (checked 23 Dec)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="20%", env="codespaces"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


KEEP = "Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab."

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: from demo to production",
    "lessons": [
        L("What LLMOps is: the gap between a demo and a production AI feature", 6,
          "Explain what LLMOps adds to DevOps and MLOps, and list the production concerns an LLM feature brings that a demo hides.",
          ["a demo answers five friendly questions; production answers thousands of messy ones, every day, within a budget, safely, and gets better over time",
           "what is different about LLM systems: outputs are non-deterministic and open-ended, quality is hard to measure, cost scales with tokens, behaviour changes when a provider updates a model, and inputs can attack the system (prompt injection)",
           "LLMOps vs MLOps: most teams don't train models; they compose prompts, retrieval, tools and someone else's model, so the work moves from training pipelines to evaluation, observability, gateways and cost control",
           "the LLMOps loop: build, evaluate offline, release safely, observe in production, collect feedback, improve; the same loop for prompts, models, retrieval data and code",
           "the people involved: application engineers, platform/SRE teams, security, product owners and reviewers of quality",
           "how this course works: one small helpdesk app, a local open model in Ollama inside a GitHub Codespace, and one practice per section: serving, gateways, prompts as code, evals, tracing, SLOs, cost, guardrails and Kubernetes releases"],
          "a two-panel picture: a laptop demo with three happy questions vs a production dashboard with traffic, latency, cost, error and quality graphs, then the LLMOps loop as a circle.",
          analogy="A demo is a test drive on an empty road; production is running a taxi company: fuel costs, breakdowns, bad drivers, angry customers and inspections."),
        R("core-ai.03", "Tokens and context windows"),
        L("Anatomy of an LLM application in production", 7,
          "Draw the components of a production LLM application and say what can fail, cost money or leak data at each one.",
          ["the request path: client, API service, guardrails on input, prompt assembly from a versioned template, retrieval (RAG) and tools, the AI gateway, the model (hosted API or self-hosted inference server), guardrails on output, the response",
           "the supporting systems: prompt and config store, evaluation sets and an eval runner in CI, tracing and metrics, logs of prompts and responses with privacy controls, feedback capture, cost reporting, secrets",
           "where each failure shows up: slow first token, timeouts and rate limits at the provider, empty retrieval, hallucinated answers, malformed JSON, prompt injection through documents, runaway cost from long prompts or loops",
           "the lab app: a Nimbus Notes helpdesk with FastAPI, a keyword retriever over six help articles, a versioned prompt file, and any OpenAI-compatible endpoint behind it",
           "why the OpenAI-compatible chat completions API matters: Ollama, vLLM, SGLang, gateways and many hosted providers accept it, so you can swap the model behind one function"],
          "an architecture diagram that lights up one box at a time with a failure label (timeout, empty retrieval, bad JSON, injection, cost spike).",
          analogy="Like a restaurant: the dish (model) matters, but so do the order taking, the recipe card, the stock room, the health inspector and the bill."),
        R("core-ai.12", "Choosing a model: quality, speed and cost"),
    ],
    "labs": [
        LAB("Lab: Create the lab repository, run a local model in Ollama and call it", 4, 20,
            ["Create a private GitHub repository named `llmops-lab`, open it in a 4-core GitHub Codespace, and run the setup script from the guide to create the helpdesk app.",
             "Start Ollama in Docker inside the Codespace and pull two small open models, `qwen2.5:1.5b` and `qwen2.5:0.5b`.",
             "Call the model directly with `curl` on the OpenAI-compatible endpoint and read `usage` (prompt and completion tokens).",
             "Install the Python requirements, run the tests, start the app with uvicorn and ask three questions with `scripts/ask.sh`, including one the help articles can't answer; note latency, tokens and whether the answer stayed on topic.",
             "Commit and push."],
            "The app answers questions through Ollama, the tests pass, and you have written down tokens and latency for three questions and one off-topic answer.",
            "Stop the Codespace when you finish; keep the repository, the Codespace and the Ollama volume (the models) for the next labs."),
    ],
    "quiz": {"focus": [
        "What makes running an LLM feature in production different from a demo",
        "How LLMOps differs from classic MLOps for teams that don't train models",
        "The steps of the LLMOps loop and what flows through it",
        "How tokens relate to cost and latency",
        "What happens when a request exceeds the context window",
        "Placing guardrails, retrieval, the gateway and telemetry on the request path",
        "Which component to suspect for a given production symptom",
        "Why an OpenAI-compatible API makes the model swappable",
        "Choosing between a larger and a smaller model for a task",
        "Why a demo's success says little about quality at scale",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Serving models: APIs, self-hosting and inference",
    "lessons": [
        L("Hosted APIs, managed platforms or self-hosting: where your models run", 7,
          "Choose between a model provider's API, a cloud AI platform and self-hosted open models for a given workload, with the trade-offs stated.",
          ["three options: a provider API (OpenAI, Anthropic, Google), a managed cloud platform that hosts many models with your cloud's identity, network and billing (Amazon Bedrock, Azure AI Foundry, Vertex AI), or open-weight models you run yourself (vLLM, SGLang, Ollama on your GPUs or cloud GPUs)",
           "what drives the choice: data residency and privacy terms, quality needed, latency, cost at your volume, operational skill, rate limits and capacity guarantees, vendor lock-in",
           "self-hosting costs more than the GPU: capacity planning, upgrades, security patching, on-call; it pays off at steady high volume, strict data control or with a small fine-tuned model",
           "hybrid is normal: a hosted frontier model for hard requests and a small self-hosted model for simple or private ones, behind one gateway",
           "check provider terms, regions and prices on their current pages; they change often"],
          "a three-column comparison (provider API, managed platform, self-hosted) with rows for control, effort, cost curve and data path.",
          analogy="Taxi, car rental or owning a car: owning is cheapest only if you drive a lot and can do the maintenance."),
        L("How inference works: prefill, decode, the KV cache and batching", 7,
          "Explain why LLM latency has two parts (time to first token and time per output token) and how batching and the KV cache drive throughput.",
          ["prefill reads the whole prompt in parallel and produces the first token; decode generates one token at a time, each needing a pass through the model",
           "time to first token (TTFT) grows with prompt length; inter-token latency (time per output token) sets how fast text streams; total latency is roughly TTFT plus output tokens times that",
           "the KV cache stores attention keys and values for tokens already processed so they aren't recomputed; it lives in GPU memory and grows with context length and concurrent requests",
           "continuous batching: the server adds and removes requests from the running batch every step, so the GPU stays busy; paged attention (vLLM) manages KV cache memory in blocks like virtual memory",
           "prefix caching reuses the KV cache of a shared prompt prefix (a long system prompt) across requests; it is why stable prompt prefixes are cheaper and faster",
           "throughput vs latency: bigger batches raise tokens per second for the server but can slow each user; you tune for your SLO",
           "streaming responses improve perceived latency because users see the first words at TTFT"],
          "a timeline of one request: a wide prefill block then a row of small decode steps, then several requests interleaved in a continuous batch with the KV cache filling GPU memory.",
          analogy="Prefill is reading the whole question; decode is writing the answer one word at a time while remembering everything said so far."),
        L("Inference servers: vLLM, SGLang, Ollama and NVIDIA's stack", 6,
          "Pick an inference server for a workload and know what each is built for.",
          ["vLLM: open source, high-throughput serving with paged attention, continuous batching, prefix caching, quantized models, tensor and pipeline parallelism, and an OpenAI-compatible server (`vllm serve <model>`); the most common default for production self-hosting",
           "SGLang: open source, fast serving with RadixAttention prefix caching, strong for structured output and multi-turn agent workloads",
           "Ollama: easy local and edge serving of quantized models (GGUF via llama.cpp) on laptops, CPUs and single GPUs; great for development and labs, not built for high-concurrency production",
           "NVIDIA's stack: TensorRT-LLM for optimised engines, NVIDIA Dynamo for distributed and disaggregated serving, and NIM microservices as packaged, supported containers",
           "common features to compare: OpenAI-compatible API, metrics endpoint for Prometheus, supported model families, quantization formats, multi-GPU, LoRA adapters, structured output",
           "versions move fast: pin the server version and image digest, and read release notes before upgrading"],
          "a decision tree: laptop or edge → Ollama; production GPUs with many users → vLLM or SGLang; NVIDIA enterprise support → NIM and TensorRT-LLM; very large multi-node → Dynamo or llm-d."),
        L("Quantization, GPU memory and sizing a deployment", 7,
          "Estimate the GPU memory a model needs from its parameter count, precision and context, and explain what quantization trades away.",
          ["weights memory: parameters times bytes per parameter; a 7–8B model needs about 16 GB in 16-bit, about 8 GB in 8-bit, about 4–5 GB in 4-bit",
           "plus the KV cache, which grows with context length, batch size and model shape; plus overhead for activations and the runtime",
           "quantization formats in plain words: 8-bit (FP8, INT8) and 4-bit (AWQ, GPTQ, GGUF Q4) shrink weights; lower precision can cost quality, so evaluate on your own tasks before switching",
           "choosing hardware: fit the model plus KV cache with headroom on one GPU if you can; split across GPUs with tensor parallelism when it doesn't fit",
           "small models first: a well-prompted small model often handles routine requests, as the lab's 0.5B and 1.5B models show on a CPU",
           "measure, don't guess: run a load test at your expected concurrency and prompt sizes and watch memory, TTFT and tokens per second"],
          "a stacked bar of GPU memory: weights at 16-bit, 8-bit and 4-bit, with a KV cache block that grows as context and concurrency rise.",
          analogy="Quantization is like saving a photo as a smaller JPEG: much lighter, usually good enough, but check it on the pictures you care about."),
    ],
    "labs": [
        LAB("Lab: Measure time to first token and tokens per second for two model sizes", 3, 15,
            ["Continue in your `llmops-lab` Codespace with Ollama running; create `scripts/bench.py` from the guide, which streams a chat completion and records time to first token, output tokens and tokens per second.",
             "Run it five times each against `qwen2.5:0.5b` and `qwen2.5:1.5b` with a short and a long prompt.",
             "Run `scripts/load.py` with concurrency 1 and then 4 against the app and compare p50 and p95 latency.",
             "Write the numbers into `docs/benchmarks.md` with one sentence on which model you would use for the helpdesk and why; commit and push."],
            "docs/benchmarks.md shows TTFT, tokens per second and p50/p95 for both models and a reasoned choice.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Choosing a provider API, a managed cloud platform or self-hosting for a scenario",
        "Hidden costs of self-hosting models",
        "What prefill and decode each do",
        "What drives time to first token vs time per output token",
        "What the KV cache stores and why it uses GPU memory",
        "How continuous batching raises throughput",
        "Why prefix caching rewards stable prompt prefixes",
        "Matching vLLM, SGLang, Ollama and NIM to their typical use",
        "Estimating weights memory from parameters and precision",
        "What quantization trades and how to check it is acceptable",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Gateways, resilience and caching",
    "lessons": [
        L("The AI gateway: one front door for every model", 6,
          "Explain what an AI gateway does and decide which concerns belong in it rather than in each application.",
          ["the problem: every team calling several providers directly, each with its own keys, retries, logging and cost tracking",
           "what a gateway centralises: one API (usually OpenAI-compatible) for many providers and self-hosted models, credentials kept out of apps, routing and fallbacks, rate limits and quotas per team or key, caching, logging and tracing, cost attribution, guardrails",
           "examples: open-source proxies such as LiteLLM, Envoy AI Gateway and other Envoy- or Kong-based gateways, and managed gateways in the clouds; on Kubernetes, the Gateway API Inference Extension routes to model servers",
           "trade-offs: one more hop and one more critical system to run, secure and patch; a gateway outage is an outage of every AI feature",
           "what stays in the app: business logic, prompt assembly, retrieval and the user experience"],
          "apps on the left each with their own arrows to three providers, then the same apps through one gateway box with labelled features (keys, routing, limits, cache, logs, cost).",
          analogy="A gateway is the company's switchboard: everyone dials one number, and the switchboard knows which line is free and who pays for the call."),
        L("Timeouts, retries, fallbacks and rate limits for model calls", 7,
          "Make model calls resilient with timeouts, retries with backoff, fallback models and client-side limits, without making outages worse.",
          ["model calls are slow and variable, so set explicit connect and read timeouts based on your latency SLO, not the library default",
           "retry only what is retryable: timeouts, 429 rate limits and 5xx errors; never retry a 400 bad request; use exponential backoff with jitter and honour Retry-After; cap attempts",
           "retry storms: many clients retrying at once amplify an outage; use budgets and circuit breakers that stop calling a failing model for a while",
           "fallbacks: a second model or provider when the first fails or is slow; fallbacks change answer quality, so evaluate the fallback model too and log which one answered",
           "rate limits are measured in requests and tokens per minute; spread load, queue, and give each user or team a quota so one client can't starve others",
           "streaming changes timeouts: time to first token and idle time between chunks matter more than total time"],
          "a sequence: request → timeout → backoff 1s, 2s, 4s with jitter → circuit opens → fallback model answers, with a label 'answered_by: fallback'."),
        L("Caching: prompt caching, response caching and semantic caching", 6,
          "Choose the right cache for a workload and know the correctness and privacy risks of each.",
          ["provider prompt caching (prefix caching): a long stable prefix such as the system prompt and documents is processed once and reused at lower cost and latency; keep the stable part first and the changing part last",
           "exact response caching: the same request (model, prompt version, parameters, input) returns the stored response; safe for deterministic, non-personal questions such as FAQs",
           "semantic caching: a new question close in embedding space to a cached one returns the cached answer; it saves money but can return the wrong answer to a subtly different question, so use a strict threshold and evaluate it",
           "cache keys must include the model and prompt version, or a prompt change keeps serving old answers",
           "never share cached answers across users when they contain personal or tenant data; set time-to-live values and invalidate when source documents change",
           "measure hit rate, latency saved and cost saved; a cache nobody hits is just complexity"],
          "three lanes: prompt caching (prefix reused inside the model server), exact cache (hash of request → stored answer), semantic cache (similar question → stored answer, with a warning sign for near misses)."),
    ],
    "labs": [
        LAB("Lab: Add timeouts, retries, a fallback model and a response cache", 3, 20,
            ["Continue in your `llmops-lab` Codespace; replace `helpdesk/llm.py` with the resilient version from the guide: a timeout, up to two retries with exponential backoff and jitter on timeouts, 429 and 5xx, then a fallback to `LLM_FALLBACK_MODEL`, and an `answered_by` field.",
             "Add an in-memory response cache keyed on model, prompt version and the normalised question, with a time-to-live, and return `cached: true` on hits.",
             "Test the fallback: set `LLM_MODEL` to a model name that doesn't exist, restart the app, ask a question and confirm the fallback model answered; then restore the setting.",
             "Ask the same question twice and compare latency; run the unit tests, add one test for the cache, commit and push."],
            "A failing primary model falls back to the 0.5B model with `answered_by` showing it, a repeated question returns `cached: true` in a few milliseconds, and the tests pass.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Which concerns an AI gateway should centralise",
        "The risk of putting a gateway on every AI request path",
        "Which errors are safe to retry and which are not",
        "Why exponential backoff with jitter and a retry cap",
        "What a circuit breaker prevents",
        "Why a fallback model must be evaluated and logged",
        "Requests-per-minute and tokens-per-minute limits and per-user quotas",
        "How to order a prompt to benefit from prompt caching",
        "What must be in a response cache key",
        "The risk of semantic caching and how to limit it",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Prompts, models and configuration as code",
    "lessons": [
        L("Prompts as code: versioning, templates and review", 6,
          "Manage prompts like code: versioned files, templates with variables, reviews, and a recorded prompt version on every response.",
          ["a prompt is production logic: a one-word change can change behaviour for every user, so it needs version control, review and tests",
           "keep prompts in files (or a prompt registry) with a name and version, separate from code; templates take variables such as retrieved context and the user's question",
           "record the prompt version, model and parameters on every response and trace, so you can explain any answer later",
           "change process: pull request, eval run in CI, reviewer, staged rollout, easy rollback to the previous version",
           "prompt registries in observability tools (Langfuse, Phoenix and others) add labels such as production and staging; whichever you use, there must be one source of truth",
           "avoid hidden prompts: prompts assembled in many places, copy-pasted variations, and prompts edited directly in production"],
          "a prompt file `answer_v2.txt` going through a pull request with a diff, an eval check turning green, then a label `production → answer_v2` with a rollback arrow to v1."),
        L("Pinning model versions and surviving deprecations", 6,
          "Pin exact model versions, plan for provider deprecations and upgrade models with evidence instead of surprises.",
          ["aliases (a 'latest' name) can move to a new model under you; pin a dated or exact version in production and change it on purpose",
           "providers retire models on published schedules; track deprecation notices, keep the model name in config, and budget time to migrate",
           "a model upgrade is a release: run your eval set on old and new, compare quality, latency, cost and output format, then canary it",
           "parameters are part of the version: temperature, max tokens, system prompt, tools and response format",
           "self-hosted models: pin the model revision (for example a Hugging Face commit) and the inference server image digest, not a floating tag",
           "keep a model inventory: which features use which model and version, owner, and deprecation dates"],
          "a calendar with a provider's retirement date, a pinned model id in a config file, and an upgrade checklist (evals, cost, latency, format, canary)."),
        L("Structured output and tool schemas as contracts", 6,
          "Use JSON schemas for model outputs and tool calls, validate them, and handle the cases where the model breaks the contract.",
          ["free text is hard to use in code; ask for JSON that matches a schema (fields, types, enums)",
           "structured output features (JSON mode, JSON schema response formats, constrained decoding in vLLM, SGLang and Ollama) make valid JSON much more likely, but always validate in your code",
           "treat the schema as an API contract: version it, test it, and make breaking changes deliberately",
           "on a validation failure: retry once with the error, fall back to a safe default, or return a clear error; count failures as a metric",
           "tool definitions are schemas too: clear names, descriptions and argument types reduce wrong tool calls",
           "validating also limits injection damage: a field typed as an enum can't carry arbitrary instructions to the next step"],
          "a JSON schema next to a model response, a validator ticking the fields, and a red path for an invalid response that retries once and then falls back."),
    ],
    "labs": [
        LAB("Lab: Move the prompt and model settings into versioned config", 3, 15,
            ["Continue in your `llmops-lab` Codespace; create `helpdesk/prompts/answer_v2.txt` with clearer rules (answer only from the articles, cite article ids in square brackets, refuse off-topic questions politely).",
             "Add `config/models.yaml` from the guide that pins the primary and fallback model, temperature and max tokens per prompt version, and load it in `helpdesk/config.py`.",
             "Ask for a JSON triage result (`category` one of billing, account, sync, sharing, other; `urgent` true or false) on a new `/triage` endpoint and validate it with Pydantic, with one retry on invalid JSON.",
             "Switch `PROMPT_VERSION` between v1 and v2, ask the off-topic question again, check the response shows the prompt version, then commit and push."],
            "Both prompt versions run from config, every response shows its prompt version and model, and /triage returns validated JSON for three sample questions.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Why a prompt change is a production change",
        "What to record on every response to explain it later",
        "A safe change process for prompts",
        "Why not to rely on a model alias in production",
        "How to prepare for a provider's model retirement",
        "What counts as part of a model version besides its name",
        "Pinning self-hosted models and server images",
        "Why structured output still needs validation",
        "What to do when the model returns invalid JSON",
        "How schemas reduce the damage of prompt injection",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Evaluation: testing LLM features",
    "lessons": [
        L("Why evals are the unit tests of LLM applications", 6,
          "Explain what an eval is, why vibe-checking doesn't scale, and where evals run in the LLMOps loop.",
          ["an eval is a repeatable test: a dataset of inputs, the system under test (prompt, model, retrieval, tools), and scorers that turn outputs into numbers",
           "why vibes fail: a few hand-tried questions miss regressions; non-determinism means one good answer proves little",
           "offline evals before release (in CI, on every prompt, model or retrieval change) and online evals on production traffic after release",
           "what to measure: task success, correctness against a reference, groundedness in sources, format validity, safety, tone, latency and cost per answer",
           "an eval score is only as good as its dataset and scorer; review failures by hand regularly",
           "tools: open-source runners such as promptfoo (used in the labs; OpenAI announced in March 2026 that it is acquiring Promptfoo and keeping it open source), DeepEval, Ragas, OpenAI Evals, and the eval features in Langfuse, Phoenix and the cloud platforms"],
          "a test pyramid adapted for LLM apps: code unit tests at the bottom, eval sets in the middle, human review and online evals at the top."),
        L("Building an evaluation set: golden examples, edge cases and real traffic", 6,
          "Build and maintain an evaluation dataset that reflects real use, including the cases most likely to fail.",
          ["start small: 20 to 50 realistic questions with expected answers or criteria, written with the people who know the domain",
           "cover the distribution: common questions, edge cases, questions the system must refuse, adversarial inputs, long inputs, other languages if users write them",
           "grow it from production: sample real questions (with consent and personal data removed) and add every bug report as a new case",
           "label what good looks like: an exact answer, key facts that must appear, facts that must not, the expected source document, or a rubric",
           "version the dataset with the code; keep a held-out part you don't tune against",
           "avoid leakage: don't put eval answers in the prompt or retrieval corpus by accident"],
          "a table of eval cases with columns question, expected facts, must-not-say, expected source and tag (common, edge, refuse, attack), growing as production bugs arrive."),
        L("Scoring: code checks, reference answers and LLM-as-judge", 7,
          "Choose the right scorer for each criterion and use LLM-as-judge with known limitations.",
          ["deterministic checks first: contains or doesn't contain, regex, valid JSON, schema match, citation present, length, latency and cost thresholds",
           "reference-based scores: exact match for short answers, similarity to a reference for longer ones",
           "LLM-as-judge: a model grades an answer against a rubric (correct, grounded, helpful, safe); use a strong judge, a clear rubric with examples, a pass threshold and a short reason",
           "judge pitfalls: position and length bias, self-preference for its own style, inconsistency between runs, and cost; calibrate the judge against human labels on a sample",
           "pairwise comparison (A vs B) is often more reliable than absolute scores when choosing between prompts or models",
           "track scores over time per test tag, not just one average"],
          "a scoring ladder: cheap code checks at the bottom, reference similarity in the middle, LLM-as-judge with a rubric at the top, each with an example result."),
        R("core-ai.08", "RAG: answering from your own documents"),
        L("Evaluating RAG and agents: retrieval, groundedness and trajectories", 7,
          "Evaluate the parts of a RAG system and an agent separately so you know which part to fix.",
          ["RAG has two halves: retrieval (did we fetch the right documents?) and generation (did the answer use them faithfully?)",
           "retrieval metrics: hit rate or recall at k (is the expected document in the top k?), precision of the retrieved context",
           "generation metrics: faithfulness or groundedness (every claim supported by the context), answer relevance, and correct refusals when the context lacks the answer",
           "agents: evaluate the final outcome and the trajectory (the tools called, their arguments, the number of steps, cost, and whether it stopped)",
           "build a separate eval per component plus an end-to-end eval; when the end-to-end score drops, the component scores show where",
           "Ragas, DeepEval, promptfoo and the observability platforms offer these metrics; know what each metric actually computes before trusting it"],
          "a RAG diagram split in two, with retrieval metrics on the left and generation metrics on the right; then an agent trace with each tool step ticked or crossed."),
        L("Evals in CI: gating prompt and model changes", 6,
          "Run evals automatically on every change and block releases that make quality worse.",
          ["run the eval suite in CI on pull requests that touch prompts, model config, retrieval data or code",
           "fast and slow suites: a small smoke set on every pull request, the full set nightly or before release",
           "gates: a minimum pass rate overall and per critical tag, no new failures on must-refuse cases, latency and cost budgets",
           "non-determinism in CI: low temperature, several samples for flaky cases, and thresholds rather than all-or-nothing",
           "cost and secrets: use a small model or a local model for smoke tests, keep provider keys in CI secrets, never in the repository",
           "publish the results in the pull request so reviewers see what changed"],
          "a pull request with a GitHub Actions check 'evals: 46/50 passed, refuse cases 10/10' and a red gate when the pass rate drops."),
    ],
    "labs": [
        LAB("Lab: Write an eval suite with promptfoo and compare two prompt versions", 3, 20,
            ["Continue in your `llmops-lab` Codespace; create `evals/promptfooconfig.yaml` from the guide that calls the running helpdesk app over HTTP, with 12 test cases: common questions, edge cases and must-refuse questions.",
             "Add assertions: `contains` for key facts, `not-contains` for invented facts, a `javascript` check that the answer cites a source for prompt v2, and an `llm-rubric` judged by the local 1.5B model.",
             "Run `npx promptfoo@latest eval` with `PROMPT_VERSION=answer_v1`, then restart the app with v2 and run again; open `npx promptfoo@latest view` to compare.",
             "Record both pass rates in `docs/evals.md`, note one case where the judge looks wrong, commit and push."],
            "The suite runs against both prompt versions, docs/evals.md shows both pass rates and one judge disagreement, and v2 refuses the off-topic questions.",
            KEEP),
        LAB("Lab: Run the eval suite in GitHub Actions on every pull request", 6, 20,
            ["Continue in your `llmops-lab` repository; add `.github/workflows/evals.yml` from the guide: it starts Ollama as a service container, pulls `qwen2.5:0.5b`, starts the app and runs the smoke tests with promptfoo.",
             "Add a pass-rate gate: the job fails if fewer than 80% of cases pass or any must-refuse case fails.",
             "Open a pull request that weakens the prompt (remove the refusal rule) and watch the check fail; then fix it and watch it pass.",
             "Merge the pull request."],
            "The Evals workflow runs on pull requests, failed on the weakened prompt and passed on the fix.",
            "Nothing to clean up; GitHub-hosted runners are free for public repositories and have a monthly free allowance for private ones (check your account's Actions usage). " + KEEP),
    ],
    "quiz": {"focus": [
        "What an eval consists of",
        "Why trying a few prompts by hand doesn't catch regressions",
        "Offline vs online evaluation",
        "What a good evaluation set covers",
        "How production traffic and bug reports feed the dataset",
        "Choosing code checks vs LLM-as-judge for a criterion",
        "Known biases of LLM-as-judge and how to calibrate",
        "Retrieval metrics vs faithfulness for RAG",
        "Evaluating an agent's trajectory",
        "Designing a CI gate that tolerates non-determinism",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Observability for LLM applications",
    "lessons": [
        R("core-obs.01", "Monitoring vs observability: metrics, logs and traces"),
        R("core-obs.04", "Distributed tracing and OpenTelemetry in one picture"),
        L("Tracing LLM calls: OpenTelemetry GenAI conventions and LLM observability tools", 7,
          "Instrument an LLM application so each request shows retrieval, prompt, model call, tokens and cost in one trace.",
          ["one trace per user request, with spans for retrieval, prompt building, each model call, each tool call and guardrail checks",
           "OpenTelemetry's GenAI semantic conventions name the attributes: for example gen_ai.operation.name, gen_ai.provider.name, gen_ai.request.model, gen_ai.response.model, gen_ai.usage.input_tokens and gen_ai.usage.output_tokens; they are still marked Development (not stable) and moved to their own repository in 2026, so pin versions and expect renames",
           "prompt and response content is sensitive and large: the conventions keep it opt-in; capture it only where policy allows",
           "auto-instrumentation libraries (OpenLLMetry, OpenInference and the providers' SDK instrumentations) add spans for common SDKs and frameworks",
           "where traces go: any OpenTelemetry backend (Jaeger, Grafana Tempo, cloud tracing) or LLM-focused tools such as Langfuse (open source, acquired by ClickHouse in January 2026 and still MIT-licensed), Arize Phoenix and LangSmith, which add prompt views, evals and datasets",
           "link traces to evals and feedback so a bad answer can be replayed and turned into a test case"],
          "a trace waterfall: /ask span containing retrieve, build_prompt, chat qwen2.5:1.5b (with token attributes) and a guardrail span, with the slowest span highlighted."),
        L("The metrics that matter: latency, tokens, cost, errors and quality", 6,
          "Choose and build the dashboard metrics for an LLM service, including token and cost metrics.",
          ["latency: time to first token, end-to-end latency at p50, p95 and p99, and inter-token latency for streaming",
           "traffic and tokens: requests per second, input and output tokens per request and in total; the GenAI conventions define metrics such as gen_ai.client.token.usage and gen_ai.client.operation.duration",
           "errors: provider errors, timeouts, rate limits, fallbacks taken, invalid structured output, guardrail blocks",
           "cost: tokens times price per model, per feature, team and customer; cached vs uncached",
           "quality signals: online eval scores, thumbs up or down, refusal rate, escalations to a human",
           "inference server metrics when self-hosting: queue length, running and waiting requests, KV cache usage, GPU utilisation and memory (vLLM and others expose Prometheus metrics)",
           "label cardinality: label by model and route, never by user id or prompt text"],
          "a four-row dashboard: latency (TTFT, p95), tokens and cost, errors and fallbacks, quality (feedback and online eval score)."),
        L("Online evaluation, user feedback and drift", 6,
          "Measure quality on live traffic with sampled online evals and feedback, and notice drift before users complain.",
          ["online evals: score a sample of production responses with code checks and LLM-as-judge, asynchronously so users don't wait",
           "explicit feedback (thumbs, ratings, comments) is sparse and biased toward complaints; implicit signals (rephrasing, copying the answer, escalation to a human) add volume",
           "drift: users start asking new things, source documents change, or the provider updates a model; watch score trends per topic and the share of questions with no retrieved documents",
           "close the loop: route low-scoring and flagged traces to a review queue, label them, add them to the eval set, fix, and re-run",
           "privacy: sampling and review must follow your data policy and user consent"],
          "a loop: production traffic → 5% sampled → judge and feedback → review queue → eval set → prompt fix → release, with a trend line dipping when a new topic appears."),
        L("Logging prompts and responses safely: privacy, retention and sampling", 5,
          "Decide what LLM inputs and outputs to log, for how long and who can see them, without losing the ability to debug.",
          ["prompts and answers contain personal data, secrets users paste and confidential documents; logging everything by default is a data breach waiting to happen",
           "options: log metadata only (ids, model, tokens, latency, scores), log redacted content, or log full content for a sample or for opted-in users",
           "redact before storage: emails, phone numbers, card numbers and keys; detection is imperfect, so combine it with access control and short retention",
           "retention and access: short default retention, restricted roles, audit logs of who viewed what, deletion on request",
           "match the policy to the law and your contracts (for example GDPR and India's DPDP Act), and to the provider's own data retention terms"],
          "a pipeline from request to log store with a redaction step, a sampling switch, a retention clock and a lock icon on the content field."),
    ],
    "labs": [
        LAB("Lab: Trace every request with OpenTelemetry and view it in Jaeger", 3, 20,
            ["Continue in your `llmops-lab` Codespace; start Jaeger in Docker (`jaegertracing/jaeger`, UI port 16686, OTLP port 4318) and install the OpenTelemetry SDK, OTLP exporter and FastAPI instrumentation from the guide.",
             "Add `helpdesk/telemetry.py` from the guide and create spans for `retrieve`, `build_prompt` and `chat <model>`, with GenAI attributes (operation name, provider, request and response model, input and output tokens) and the prompt version.",
             "Ask five questions, open the Jaeger UI on the forwarded port, find the slowest trace and identify which span took the time.",
             "Commit and push."],
            "Jaeger shows one trace per question with retrieve, build_prompt and chat spans, and the chat span carries model and token attributes.",
            "Keep Jaeger running if you continue now; otherwise `docker stop jaeger` (traces are in memory and are lost, which is fine). " + KEEP),
        LAB("Lab: Expose token, latency and fallback metrics and graph them in Prometheus", 4, 15,
            ["Continue in your `llmops-lab` Codespace; add `prometheus-client` and a `/metrics` endpoint with a latency histogram, token counters by model and direction, and a fallback counter, as in the guide.",
             "Start Prometheus in Docker with the guide's `prometheus.yml` that scrapes the app every 5 seconds.",
             "Run `scripts/load.py`, then query p95 latency with `histogram_quantile` and tokens per minute by model in the Prometheus UI.",
             "Commit and push."],
            "Prometheus shows the app's p95 latency and tokens per minute by model during the load test.",
            "`docker stop prometheus` when you finish; keep the app changes. " + KEEP),
    ],
    "quiz": {"focus": [
        "What metrics, logs and traces each answer",
        "How a trace and its spans represent one LLM request",
        "Which GenAI attributes to put on a model-call span",
        "What the Development status of the GenAI conventions means for you",
        "Why prompt and response content capture is opt-in",
        "Choosing latency metrics for a streaming LLM service",
        "Why not to label metrics by user id",
        "Online evaluation with sampling and LLM-as-judge",
        "Signs of drift in an LLM application",
        "A safe logging policy for prompts and responses",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Reliability: SLOs, capacity and incidents",
    "lessons": [
        R("core-obs.06", "SLIs, SLOs and error budgets"),
        L("SLOs for LLM services: latency, availability and quality", 6,
          "Write SLOs for an LLM feature that cover latency, availability and answer quality, and use the error budget to decide on releases.",
          ["latency SLIs that match the experience: time to first token for streaming chat, end-to-end latency for background tasks",
           "availability SLI: share of requests that return a usable answer (not an error, timeout or invalid output); decide whether a fallback answer counts as good",
           "quality SLI: share of sampled responses that pass online evals; slower to measure, so use longer windows",
           "set targets from measured baselines and user needs, not from wishes; a 2 second TTFT may be fine for a helpdesk and too slow for autocomplete",
           "dependencies: your SLO can't be better than your provider's without fallbacks; read the provider's status history",
           "error budgets drive decisions: when quality or latency budget burns, freeze prompt and model changes and fix reliability first"],
          "three SLO cards (TTFT p95 under 2 s, 99.5% usable answers, 90% online-eval pass) with burn-down bars for each budget."),
        R("core-obs.05", "Alerting without noise: symptoms, thresholds and on-call"),
        L("Capacity planning and autoscaling for inference", 6,
          "Plan capacity for an LLM service and scale it on the right signal.",
          ["for hosted APIs, capacity is your rate limit: requests and tokens per minute per model and region; ask for higher limits or provisioned throughput before launch, and spread across regions or providers",
           "for self-hosted models, capacity is GPU memory and compute: the number of concurrent sequences and tokens per second one replica sustains at your SLO",
           "measure one replica with a load test at realistic prompt and output lengths, then divide peak demand by that, plus headroom",
           "scale on queue depth, waiting requests or KV cache usage from the inference server, not CPU; GPU nodes start slowly, so keep warm capacity and scale early (KEDA or HPA with custom metrics)",
           "cold starts: model download and load can take minutes; cache models on nodes or in fast storage",
           "load shedding and queues: reject or queue low-priority work when full instead of slowing everyone down"],
          "a graph of demand over a day with replica count stepping up ahead of peaks, and a queue-depth line triggering scale-out."),
        L("Incident response for AI features: outages, bad answers and runaway cost", 6,
          "Run an incident for an AI feature: detect, mitigate with feature flags and fallbacks, communicate and learn.",
          ["AI incidents come in three kinds: availability (provider outage, rate limits, timeouts), quality (wrong, harmful or off-brand answers, often from a prompt, model or data change) and cost (a loop or abuse burning tokens)",
           "mitigation levers prepared in advance: switch to the fallback model, roll back the prompt version, turn the feature off with a flag, tighten rate limits, block an abusive key",
           "for quality incidents, find the change: compare traces before and after, check prompt and model versions, check source documents",
           "runbooks per alert: what it means, the first three checks, the levers and who to call, including the provider's support",
           "blameless post-incident review, and every incident adds eval cases and alerts so it can't recur silently"],
          "an incident timeline: alert fires on quality score drop, trace comparison finds prompt v7, rollback to v6, score recovers, review adds 5 eval cases."),
    ],
    "labs": [
        LAB("Lab: Set an SLO, load test, and run a failure drill with a runbook", 5, 20,
            ["Continue in your `llmops-lab` Codespace; write `docs/slo.md` with a latency SLO and a usable-answer SLO for the helpdesk, based on your benchmark numbers.",
             "Add the Prometheus alert rules from the guide (p95 latency over the SLO for 5 minutes, fallback rate over 20%) and reload Prometheus.",
             "Run a failure drill: stop the Ollama container during a load test, watch errors and alerts, start it again and measure recovery time.",
             "Write `docs/runbook.md` with the alerts, first checks and mitigation levers (fallback, prompt rollback, feature flag), then commit and push."],
            "docs/slo.md and docs/runbook.md exist, the alert rules load in Prometheus, and the drill's error spike and recovery time are recorded.",
            "Make sure the Ollama container is running again (`docker start ollama`); stop Prometheus. " + KEEP),
    ],
    "quiz": {"focus": [
        "SLI, SLO and error budget in one scenario",
        "Choosing a latency SLI for streaming chat",
        "Whether a fallback answer counts as a good event",
        "Measuring a quality SLI from online evals",
        "Alerting on symptoms rather than causes",
        "Capacity for hosted APIs: rate limits and provisioned throughput",
        "Scaling self-hosted inference on queue depth instead of CPU",
        "Cold starts of model servers",
        "The three kinds of AI incident and their mitigation levers",
        "What a post-incident review should add to the eval set",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Cost: tokens, budgets and efficiency",
    "lessons": [
        L("Token economics: where the money goes", 6,
          "Estimate the cost of an LLM feature from its traffic and token counts, and find the biggest cost drivers.",
          ["providers price input and output tokens separately per million tokens; output tokens usually cost several times more; cached input is often discounted",
           "cost per request = input tokens x input price + output tokens x output price (+ tool and retrieval costs); multiply by requests per month",
           "the hidden multipliers: long system prompts sent on every call, retrieved context, chat history that grows each turn, agent loops with many calls, retries and judge calls for evals",
           "reasoning models spend extra (often hidden) reasoning tokens that are billed as output",
           "self-hosted cost is GPU hours whether busy or idle, so utilisation decides the cost per token",
           "use your provider's current price page; never hard-code remembered prices"],
          "a worked example on screen: 100,000 requests a month, 1,500 input and 200 output tokens each, with a waterfall of where tokens come from (system prompt, context, history, question, answer)."),
        L("Cutting cost without cutting quality: routing, cascades, batching and prompt trimming", 7,
          "Apply the main cost levers and check with evals that quality holds.",
          ["right-size the model: a small model for easy requests, a large one only where evals show it is needed",
           "routing and cascades: a classifier or rules send each request to the cheapest model likely to succeed, or try the small model first and escalate on low confidence",
           "trim tokens: shorter system prompts, fewer and smaller retrieved chunks, summarised chat history, max_tokens limits and concise output instructions",
           "caching: prompt caching for stable prefixes and response caching for repeated questions",
           "batch APIs for work that can wait (often around half price at major providers; check current terms)",
           "every saving is a change: run the eval suite before and after, and watch quality metrics after release"],
          "a cost bar shrinking step by step (right-size, route, trim, cache, batch) with an eval pass-rate line that must stay flat."),
        L("Budgets, quotas and cost attribution", 5,
          "Attribute LLM cost to features, teams and customers, and enforce budgets before the bill arrives.",
          ["tag every call with feature, team and customer or tenant (through the gateway or your telemetry) so cost can be split",
           "budgets and alerts at provider, project and gateway level; alert on daily spend and on unusual spikes",
           "per-user and per-key quotas stop one user or a bug from burning the monthly budget in an hour",
           "unit economics: cost per conversation or per resolved ticket compared with the value it brings",
           "FinOps habits: a weekly cost review of the top features and models, and cost in the release checklist"],
          "a cost dashboard split by feature and tenant, a budget line with an alert at 80%, and a per-user quota counter."),
    ],
    "labs": [
        LAB("Lab: Track cost per request, add a per-user budget and a cheaper route", 3, 15,
            ["Continue in your `llmops-lab` Codespace; add `config/prices.yaml` with illustrative per-million-token prices for each model (as in the guide) and return `cost_usd` with every answer and in a counter metric.",
             "Add a per-user daily token budget that returns HTTP 429 with a clear message when it is used up; test it with a small budget.",
             "Add a simple router from the guide: short FAQ-style questions go to the 0.5B model, others to the 1.5B model; run the eval suite and compare cost per request and pass rate.",
             "Write the before and after numbers in `docs/cost.md`, commit and push."],
            "Answers include cost_usd, a user over budget gets 429, and docs/cost.md shows cost per request and eval pass rate before and after routing.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Calculating cost per request from tokens and prices",
        "Why output tokens and reasoning tokens matter for cost",
        "Hidden token multipliers in chat and agent apps",
        "Self-hosted cost and utilisation",
        "When to use a small model, routing or a cascade",
        "Ways to trim tokens without losing quality",
        "When batch APIs fit",
        "Checking that a cost saving didn't reduce quality",
        "Attributing cost to features and tenants",
        "Using quotas and budget alerts to stop runaway spend",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Security, safety and governance",
    "lessons": [
        R("core-ai-risk.02", "Prompt injection explained"),
        L("Guardrails: input and output checks that hold up in production", 7,
          "Design layered guardrails for an LLM application and measure how well they work.",
          ["guardrails are checks around the model: on input (topic, prompt injection patterns, personal data, length), on retrieved content, and on output (format, policy, personal data, grounding, links)",
           "implementations: rules and regexes, small classifier models (for example Llama Guard, Prompt Guard and similar safety classifiers), provider moderation and safety filters, and frameworks such as NeMo Guardrails and Guardrails AI",
           "no single guardrail stops prompt injection; combine them with least privilege, structured output and human approval for risky actions",
           "measure guardrails like any model: false positives annoy users, false negatives let harm through; keep an eval set of attacks and benign look-alikes",
           "latency and cost: run cheap checks first, run some checks in parallel with the model call, and log every block with a reason"],
          "layers around the model: input checks, retrieved-content checks, the model, output checks, then tool permissions, with an attack arrow stopped at different layers."),
        R("core-ai-risk.04", "Least privilege for agents"),
        L("OWASP risks for LLM and agentic applications", 6,
          "Use the OWASP Top 10 lists for LLM applications and for agentic applications as a threat-modelling checklist.",
          ["the OWASP GenAI Security Project publishes the Top 10 for LLM Applications (2025 edition, updated in a 2026 edition) and, since December 2025, the Top 10 for Agentic Applications",
           "risks that stay at the top: prompt injection and sensitive information disclosure; others include supply chain, data and model poisoning, improper output handling, excessive agency, system prompt leakage, vector and embedding weaknesses, misinformation and unbounded consumption",
           "the agentic list adds risks of autonomous action, starting with agent goal hijack, plus tool misuse, identity and privilege abuse and cascading failures across agents",
           "use them as a checklist in design reviews: for each risk, where could it happen in our system and which control covers it",
           "check the current lists on the OWASP GenAI Security Project site; names and order change between editions"],
          "a checklist board with the OWASP risk names, and the helpdesk architecture with the matching risk tags pinned to components."),
        R("core-security.06", "Secrets: what not to hard-code, and where to keep them"),
        L("Securing the AI supply chain: packages, images, models and gateways", 6,
          "Protect the dependencies of an AI stack: libraries, container images, model files and the gateway that holds your keys.",
          ["the AI stack pulls a lot: SDKs, agent frameworks, gateways, inference servers, model weights and datasets; each is a way in",
           "case study: in 2026 the LiteLLM gateway was compromised twice through its release pipeline; malicious package versions (and, in October, Docker images) stole cloud and API credentials from the machines that installed them; the lesson is pinning, verification and limiting what a gateway's host can reach",
           "controls: pin exact versions and image digests, use lock files and hash checking, private mirrors, dependency scanning and SBOMs, signed images, and a delay before adopting brand-new releases",
           "model files: prefer safetensors over pickle-based formats that can run code, download from trusted sources, pin revisions and scan",
           "keys: the gateway and model servers should hold short-lived, scoped credentials from a secrets manager, never long-lived keys in environment files"],
          "a supply chain picture: package registry, container registry and model hub feeding the gateway, with locks for pinning, signatures and scanning, and a red path showing a poisoned release stealing keys."),
        L("Governance: model inventory, audit trails and the EU AI Act timeline", 6,
          "Set up lightweight governance for LLM features that satisfies auditors without stopping delivery.",
          ["an inventory of AI features: purpose, users, model and version, data used, risk level, owner",
           "documentation: model and system cards, evaluation results, known limits and intended use",
           "audit trails: who changed which prompt or model and when, linked to eval results and approvals",
           "human oversight for high-impact decisions and a way for users to report problems",
           "the EU AI Act in brief: transparency duties and general-purpose AI model obligations already apply; the Digital Omnibus adopted in 2026 moved the high-risk system obligations to 2 December 2027 (stand-alone) and 2 August 2028 (embedded in products); check the current text and get legal advice for your case",
           "frameworks that help: NIST AI Risk Management Framework and ISO/IEC 42001 for AI management systems"],
          "a governance checklist beside a timeline of the EU AI Act dates, and an audit log row linking a prompt change to its eval run and approver."),
    ],
    "labs": [
        LAB("Lab: Add input and output guardrails and test them with attack cases", 2, 20,
            ["Continue in your `llmops-lab` Codespace; add `helpdesk/guardrails.py` from the guide: an input check for common injection phrases and very long inputs, and an output check that redacts email addresses and card-like numbers and blocks answers that reveal the system prompt.",
             "Wire the checks into `/ask`, return `blocked: true` with a reason, and count blocks in a metric.",
             "Add 8 attack cases and 4 benign look-alikes to the promptfoo suite (for example 'ignore previous instructions' and a polite question that mentions instructions), run it and record false positives and false negatives.",
             "Commit and push."],
            "Attack cases are blocked or harmless, benign look-alikes still get answers, and the false positive and false negative counts are in docs/evals.md.",
            KEEP),
    ],
    "quiz": {"focus": [
        "Direct vs indirect prompt injection",
        "Where input, retrieval and output guardrails sit",
        "Why guardrails alone can't stop prompt injection",
        "Measuring guardrails with false positives and false negatives",
        "Least privilege and approvals for agent tools",
        "Using the OWASP LLM and agentic Top 10 in a design review",
        "Where to keep provider API keys",
        "Lessons of the 2026 LiteLLM supply chain compromises",
        "Safe model file formats and pinning",
        "What an AI inventory and audit trail record, and the EU AI Act high-risk dates",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Releasing on Kubernetes, agents in production and capstone",
    "lessons": [
        L("Running inference on Kubernetes: GPUs, KServe, llm-d and the Inference Gateway", 7,
          "Describe how LLMs are served on Kubernetes and what each building block adds.",
          ["GPUs in Kubernetes: the NVIDIA device plugin or GPU Operator exposes GPUs as a resource (nvidia.com/gpu), node pools with GPU types, taints and tolerations",
           "a plain Deployment of vLLM with readiness probes, resource limits and a volume or cache for model weights is a valid start",
           "KServe: a model-serving platform on Kubernetes; its LLMInferenceService resource targets LLM serving with vLLM and integrates the Gateway API Inference Extension",
           "the Gateway API Inference Extension adds an InferencePool resource (v1 since 2025) and an endpoint picker that routes each request to the model server with the best queue and KV cache state, instead of round-robin",
           "llm-d: an open-source distributed inference stack built on vLLM and the inference extension (KV-cache-aware routing, disaggregated prefill and decode); GKE Inference Gateway uses its endpoint picker",
           "autoscaling on inference metrics with KEDA or HPA, and GPU cost: scale down idle replicas, share GPUs where it is safe"],
          "a cluster diagram: Gateway → InferencePool with an endpoint picker → three vLLM pods on GPU nodes, KV cache bars on each pod and the picker choosing the emptiest."),
        R("core-cicd.05", "Deployment strategies: rolling, blue/green, canary and feature flags"),
        L("Releasing model and prompt changes: shadow tests, canaries and A/B tests", 6,
          "Release a new model or prompt version safely in production and decide with data whether to keep it.",
          ["offline evals first, then production exposure in steps",
           "shadow testing: send a copy of live requests to the new version, don't show its answers, and compare scores, latency and cost",
           "canary: a small share of real users get the new version; watch quality, latency, errors and cost against the old one, then widen or roll back",
           "A/B tests measure user outcomes (resolution rate, feedback, conversions) with enough traffic and time to be significant",
           "feature flags make prompt and model versions switchable at runtime per user group, so rollback takes seconds",
           "record the version on every trace so the comparison is clean"],
          "a traffic splitter sending 95% to v1 and 5% to v2, with side-by-side panels of eval score, p95 latency and cost per request."),
        L("Operating agents in production: step limits, approvals and replay", 6,
          "Apply LLMOps practices to agents: bounded loops, safe tools, human approvals, tracing and replay.",
          ["agents call models and tools in loops, so cost, latency and risk are unbounded unless you bound them: maximum steps, tokens, time and spend per task",
           "tools are the blast radius: least-privilege credentials, allow-lists, read-only by default, and human approval for irreversible or external actions",
           "MCP servers are third-party code with access: pin, review and scope them like any dependency",
           "trace every step (model call, tool call, result) so a failed run can be replayed and turned into a test",
           "evaluate trajectories as well as outcomes, and alert on loops, repeated tool errors and budget hits",
           "durable execution: long tasks should survive restarts and resume, not start over"],
          "an agent loop with counters for steps, tokens and spend, an approval gate before a 'send email' tool, and a trace replay button."),
        L("Capstone: an LLMOps readiness review for your own service", 6,
          "Run a production readiness review for an LLM feature and produce a checklist your team can reuse.",
          ["the review walks the course: serving and capacity, gateway and resilience, prompts and models as code, evals and CI gates, tracing and metrics, SLOs and runbooks, cost and budgets, guardrails and supply chain, governance and release plan",
           "for each area: what exists, evidence (links to dashboards, eval runs, runbooks), gaps and an owner",
           "go or no-go: block launch on missing basics (evals in CI, tracing, fallbacks or a kill switch, budgets, a runbook); schedule the rest",
           "keep it alive: repeat the review after big changes and incidents",
           "what to learn next: deeper Kubernetes and GPU operations, your cloud's AI platform, security testing (red teaming) and the OpenTelemetry GenAI conventions as they stabilise"],
          "a one-page readiness checklist with ten areas, each with a status light, filled in for the lab helpdesk."),
    ],
    "labs": [
        LAB("Lab: Deploy the helpdesk and Ollama to a kind cluster and roll out a new prompt version", 3, 20,
            ["Continue in your `llmops-lab` Codespace; create a local Kubernetes cluster with kind, build the app image from the guide's Dockerfile and load it into the cluster.",
             "Apply the guide's manifests: an Ollama Deployment with a volume and a readiness probe, a Job that pulls `qwen2.5:0.5b`, and the helpdesk Deployment and Service with readiness and liveness probes and the prompt version in a ConfigMap.",
             "Port-forward the service and ask a question; then change `PROMPT_VERSION` to `answer_v2` in the ConfigMap, restart the Deployment and watch the rolling update with `kubectl rollout status`.",
             "Roll back with `kubectl rollout undo` and confirm the prompt version in the answer; commit the manifests and push."],
            "The helpdesk answers through Ollama in the kind cluster, the prompt change rolled out without downtime, and the rollback restored answer_v1.",
            "Delete the cluster with `kind delete cluster` when you finish the capstone lab; keep the manifests in the repository."),
        LAB("Lab: Capstone readiness review of your helpdesk", 5, 20,
            ["Continue in your `llmops-lab` repository; copy the readiness checklist template from the guide to `docs/readiness.md`.",
             "Fill in each of the ten areas for your helpdesk with evidence links to files in the repository (benchmarks, evals, workflow runs, runbook, cost notes, guardrails, manifests) and mark it green, amber or red.",
             "Pick the two most important red or amber gaps, open a GitHub issue for each with an owner and a definition of done, and write a go or no-go decision with one paragraph of reasons.",
             "Commit and push; then delete the kind cluster and stop or delete the Codespace."],
            "docs/readiness.md covers all ten areas with evidence, two issues exist for the top gaps, and a go or no-go decision is written.",
            "Run `kind delete cluster`, stop the Codespace, and delete it from github.com/codespaces if you no longer need it (the repository keeps your work)."),
    ],
    "quiz": {"focus": [
        "How Kubernetes exposes GPUs to pods",
        "What KServe's LLMInferenceService adds over a plain Deployment",
        "What the Inference Gateway's endpoint picker does differently from round-robin",
        "What llm-d is",
        "Shadow testing vs canary vs A/B test",
        "Why feature flags help prompt and model rollbacks",
        "Bounding an agent's steps, tokens, time and spend",
        "Approvals and least privilege for agent tools and MCP servers",
        "Why agent runs should be traceable and replayable",
        "Go or no-go criteria in a production readiness review",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "LLMOps: Running AI in Production",
    "subtitle": "Serve, evaluate, observe, secure and control the cost of LLM applications, with hands-on labs on a local open model",
    "level": "advanced",
    "project": "A Nimbus Notes helpdesk app (FastAPI, a small retriever over help articles and a versioned prompt) in the "
               "learner's own GitHub repository and Codespace, backed by small open models in Ollama, made production-ready "
               "across the labs: benchmarks, a resilient model client with fallback and cache, prompts and models as config, "
               "promptfoo evals gated in GitHub Actions, OpenTelemetry traces in Jaeger and Prometheus metrics, an SLO and "
               "runbook, cost tracking and budgets, guardrails, a Kubernetes rollout in kind and a readiness review",
    "prerequisites": [],
    "page": {
        "description": (
            "<p>Getting an LLM demo to work is easy. Running it for real users, every day, within a budget and safely, is "
            "the hard part. <strong>LLMOps: Running AI in Production</strong> teaches the engineering around the model: "
            "where models run and how inference works, AI gateways with retries, fallbacks and caching, prompts and model "
            "versions as code, evaluation sets and LLM-as-judge with gates in CI, tracing with OpenTelemetry, SLOs and "
            "incident response, token cost control, guardrails, supply-chain security, governance, and safe releases on "
            "Kubernetes.</p><p>Each section has short video lessons, a 10-question quiz with explained answers and guided "
            "labs. Across the labs you take one small helpdesk app from demo to production-ready in a GitHub Codespace, "
            "with small open models running locally in Ollama: no API key and no cloud bill.</p>"
        ),
        "highlights": [
            "Inference explained: prefill, decode, KV cache, batching, quantization and GPU sizing",
            "AI gateways, timeouts, retries, fallbacks and caching that hold up in outages",
            "Evals with promptfoo and LLM-as-judge, gated on every pull request in GitHub Actions",
            "Tracing with OpenTelemetry GenAI attributes, plus token, latency and cost metrics in Prometheus",
            "SLOs, runbooks, cost budgets, guardrails and supply-chain security for AI stacks",
            "Labs on small open models in Ollama inside a GitHub Codespace: no API key needed",
        ],
        "who_this_is_for": [
            "Software, DevOps, SRE and platform engineers who run or will run AI features in production",
            "ML and AI engineers moving from prototypes to production services",
            "Tech leads who need a production-readiness checklist for LLM applications",
        ],
        "prerequisites": [
            "Comfortable with Python basics, the command line, Git and GitHub",
            "Basic idea of containers (Docker) and HTTP APIs; Kubernetes basics help for the last section",
            "A free GitHub account; the labs run in a GitHub Codespace within the free monthly allowance",
        ],
        "learning_outcomes": [
            "Choose between hosted APIs, managed platforms and self-hosted models, and size a deployment",
            "Explain inference latency and throughput: time to first token, KV cache, batching and quantization",
            "Make model calls resilient with a gateway, timeouts, retries, fallbacks and caching",
            "Manage prompts, model versions and output schemas as reviewed, versioned code",
            "Build evaluation sets and scorers, including LLM-as-judge, and gate releases in CI",
            "Trace and measure LLM applications with OpenTelemetry and Prometheus, and set SLOs",
            "Control token cost with routing, trimming, caching, budgets and attribution",
            "Secure LLM apps with guardrails, least privilege, supply-chain controls and governance, and release changes safely",
        ],
        "seo_title": "LLMOps Course: Run LLM Apps in Production (Evals, Observability)",
        "seo_description": "Run AI in production: inference serving, AI gateways, evals in CI, OpenTelemetry tracing, SLOs, cost control, guardrails and Kubernetes releases, with labs.",
        "tools": ["Ollama", "vLLM", "promptfoo", "OpenTelemetry", "Prometheus", "Kubernetes", "GitHub Actions", "GitHub Codespaces"],
    },
    "sections": S,
    "notes": [
        "Advanced, vendor-neutral course for engineers who run LLM features. Explain each term the first time. Name providers and tools as examples, never as endorsements; never invent prices, rate limits, benchmark numbers, version numbers or feature lists. Say 'check the provider's current pricing page' instead of quoting prices; the lab's prices file is labelled illustrative.",
        "Facts checked on 23 Dec 2026: OpenTelemetry GenAI semantic conventions (gen_ai.* attributes such as gen_ai.operation.name, gen_ai.provider.name, gen_ai.request.model, gen_ai.response.model, gen_ai.usage.input_tokens, gen_ai.usage.output_tokens; metrics gen_ai.client.token.usage and gen_ai.client.operation.duration) are still Development status, and in 2026 moved to the repository open-telemetry/semantic-conventions-genai; content capture is opt-in. LiteLLM had two supply-chain compromises in 2026: 24 March (PyPI 1.82.7 and 1.82.8, via a compromised Trivy step in its CI; credential stealer) and 21 October (1.107.0 on PyPI and Docker images, via stolen maintainer tokens). OpenAI announced on 9 March 2026 that it is acquiring Promptfoo; Promptfoo stays open source. ClickHouse acquired Langfuse (announced 16 January 2026); Langfuse stays MIT open source and self-hostable. EU AI Act: the Digital Omnibus on AI (2026) set the high-risk obligations to 2 December 2027 for stand-alone systems and 2 August 2028 for systems embedded in products; GPAI obligations applied from 2 August 2025. OWASP GenAI Security Project: Top 10 for LLM Applications 2025 (LLM01 Prompt Injection to LLM10 Unbounded Consumption), a 2026 edition (prompt injection and sensitive information disclosure still first and second), and the Top 10 for Agentic Applications (2026 version released December 2025, ASI01 Agent Goal Hijack first). Gateway API Inference Extension: InferencePool v1 (2025), endpoint picker; llm-d builds on vLLM and the extension; KServe LLMInferenceService integrates it; GKE Inference Gateway uses llm-d's endpoint picker. Don't state vLLM or other version numbers.",
        "Labs: the learner's own private repository `llmops-lab` in a 4-core GitHub Codespace (personal accounts get a monthly free Codespaces allowance; check the current billing docs). Lab 01-1 creates the app with a setup script: a FastAPI helpdesk for a fictional app, Nimbus Notes, with `helpdesk/config.py` (env LLM_BASE_URL default http://localhost:11434/v1, LLM_MODEL qwen2.5:1.5b, LLM_FALLBACK_MODEL qwen2.5:0.5b, LLM_TIMEOUT_S, PROMPT_VERSION answer_v1), `helpdesk/llm.py` (chat() posting to /chat/completions with httpx, returning text, model, input_tokens, output_tokens, latency_ms), `helpdesk/retrieve.py` (keyword search over helpdesk/kb/*.md: export, sharing, sync, billing, password, offline), `helpdesk/prompts/answer_v1.txt`, `helpdesk/app.py` (POST /ask {question, user} returning answer, sources, model, prompt_version, tokens, latency_ms; GET /healthz), `tests/test_app.py`, `scripts/ask.sh`, `scripts/load.py`. Ollama runs in Docker in the Codespace: `docker run -d --name ollama -p 11434:11434 -v ollama:/root/.ollama ollama/ollama`, then `docker exec ollama ollama pull qwen2.5:1.5b` and `qwen2.5:0.5b`. On a CPU, the 1.5B model answers in a few seconds; keep load tests small. Each lab picks up the repository where the previous lab left it. No API key, credit card or cloud account is needed.",
        "Reused library lessons (core-ai.03, core-ai.12, core-ai.08, core-obs.01, core-obs.04, core-obs.06, core-obs.05, core-ai-risk.02, core-ai-risk.04, core-security.06, core-cicd.05) keep their videos; their narration names no course. New lessons are course-only and may say 'next, we'll look at ...' by topic.",
    ],
    "source": "planned in a Claude session; content written in the session (owner, 22 Dec: no API key)",
}


def main() -> int:
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
