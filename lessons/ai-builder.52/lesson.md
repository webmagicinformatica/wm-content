# Run AI models locally with Ollama: commands, hardware and the OpenAI-compatible API

You want to try three open models on your evaluation set this afternoon, without a provider account, a credit card or sending any data outside your laptop. Ollama makes that a few commands.

## What Ollama does

**Ollama** runs open models on **macOS, Windows and Linux**, and in **Docker**. It downloads models in a **quantised** format (weights stored in fewer bits, so they fit in less memory), loads them on demand, and serves them over HTTP on **`localhost:11434`**. It uses a GPU when it finds a supported one and falls back to the CPU otherwise.

In Docker:

```bash
docker run -d --name ollama -p 11434:11434 -v ollama:/root/.ollama ollama/ollama
docker exec ollama ollama pull qwen2.5:1.5b
```

The volume keeps downloaded models when the container is replaced.

## The commands

| Command | What it does |
|---|---|
| `ollama pull qwen2.5:1.5b` | download a model (name and tag) |
| `ollama run qwen2.5:1.5b` | chat in the terminal, pulling first if needed |
| `ollama list` | models on disk, with their sizes |
| `ollama ps` | models loaded in memory, their size, and whether they run on CPU or GPU |
| `ollama stop qwen2.5:1.5b` | unload a model from memory |
| `ollama rm qwen2.5:0.5b` | delete a model from disk |
| `ollama show qwen2.5:1.5b` | details: parameters, quantisation, context length, licence |
| `ollama create name -f Modelfile` | build a customised model |

The tag after the colon usually names the size (`0.5b`, `1.5b`, `7b`) and sometimes the quantisation.

## The Modelfile

A **Modelfile** customises a model: a base, a system prompt and parameters. It doesn't retrain anything; it saves a configuration under a new name.

```text
FROM qwen2.5:1.5b
SYSTEM """You are the TrailMart support assistant. Answer briefly and politely.
If you are not sure, say so."""
PARAMETER temperature 0.2
PARAMETER num_ctx 4096
```

Build it with `ollama create trailmart-copilot -f Modelfile` and run it with `ollama run trailmart-copilot`.

## Hardware

Memory is the main limit. As a rough guide for common 4-bit quantised models:

| Model size | Approximate memory for weights | Where it runs well |
|---|---|---|
| 0.5B to 1.5B | about 0.4 to 1.2 GB | any laptop, fine on CPU |
| 3B to 4B | about 2 to 3 GB | most laptops; CPU is usable for short answers |
| 7B to 8B | about 4 to 6 GB | 8 GB or more of free RAM; much faster on a GPU |
| 14B and up | 9 GB and more | a GPU with enough memory, or a large Apple silicon machine |

Add memory for the context window: longer contexts need more. A **GPU** (or Apple silicon's unified memory) speeds up generation many times over, but small models are perfectly usable on CPU for development. `ollama ps` shows how much memory a loaded model takes and whether it runs on CPU or GPU.

## Two APIs

- **Native API**: `POST /api/chat`, `/api/generate`, `/api/embed` and more, with Ollama-specific options.
- **OpenAI-compatible API** at **`/v1`**: `POST /v1/chat/completions`, `/v1/embeddings`, `GET /v1/models`. Clients written for OpenAI-style APIs work by changing the base URL; Ollama ignores the API key, but most clients require one, so pass any value such as `ollama`.

This is why your application reads `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` from settings: the same code calls a local model in development and a hosted model in production.

## Worked example

```bash
curl -s http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen2.5:1.5b", "messages": [{"role": "user", "content": "Say hello in five words."}]}'
```

The response has the OpenAI shape: `choices[0].message.content` holds the text and `usage` holds the token counts. In Python with httpx, only the base URL changes between local and hosted:

```python
import httpx, os

base = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
key = os.environ.get("LLM_API_KEY", "ollama")
r = httpx.post(f"{base}/chat/completions", headers={"Authorization": f"Bearer {key}"},
               json={"model": "qwen2.5:1.5b", "messages": [{"role": "user", "content": "Hi"}]}, timeout=60)
print(r.json()["choices"][0]["message"]["content"])
```

## Other local options

- **LM Studio**: a desktop app with a model browser and a local OpenAI-compatible server.
- **llama.cpp**: the C/C++ engine behind many local tools, with its own server; runs GGUF model files.
- **vLLM**: a high-throughput server for GPUs, built for serving many users at scale.

## When local models help

Use them for **development** (no keys, no cost per call), **privacy-sensitive tasks** where data must stay on the machine, and as **evaluation baselines**: if a small local model already passes most of your test cases, a large hosted model has to earn its price.

## Try it

1. Install Ollama or start the Docker container above.
2. Pull `qwen2.5:0.5b` and run `ollama run qwen2.5:0.5b "What is a Modelfile?"`.
3. Run `ollama ps` while it is loaded and note the memory and processor.
4. Send the curl request above and find the token counts in `usage`.
5. Clean up: `ollama rm qwen2.5:0.5b` if you don't need it.

## Common mistakes

- Pulling a model bigger than your free memory, then wondering why it is so slow.
- Hard-coding `localhost:11434` in the app instead of reading the base URL from settings.
- Expecting a Modelfile to teach the model new knowledge; it only sets prompts and parameters.
- Comparing a local 1.5B model with a frontier model on hard tasks, instead of on the task you need.

## Key terms

- **Quantised model**: weights stored in fewer bits to save memory.
- **Modelfile**: Ollama's recipe for a customised model.
- **OpenAI-compatible API**: an endpoint shaped like OpenAI's chat completions API.
- **GGUF**: a file format for quantised models used by llama.cpp and Ollama.
