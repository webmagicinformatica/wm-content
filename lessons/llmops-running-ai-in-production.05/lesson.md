# Inference servers: vLLM, SGLang, Ollama and NVIDIA's stack

The helpdesk runs well on Ollama in a Codespace. Could the same setup serve thousands of support agents on real GPUs? That depends on the inference server: the software that loads a model, schedules requests on the hardware and exposes an API.

## vLLM

vLLM is an open-source serving engine built for high throughput. It is the most common default for production self-hosting.

- **Paged attention**: manages KV cache memory in blocks, so little is wasted and more requests fit.
- **Continuous batching**: requests join and leave the running batch at every step.
- **Prefix caching**: reuses the KV cache of shared prompt prefixes.
- **Quantized models** in several formats.
- **Tensor and pipeline parallelism**: splits a model across several GPUs when it doesn't fit on one.
- **OpenAI-compatible server**: `vllm serve <model>` starts an API on port 8000 by default.

## SGLang

SGLang is an open-source engine for fast serving. Its prefix cache, **RadixAttention**, keeps cached prefixes in a tree and shares them across requests. It is strong for **structured output** (forcing JSON that matches a schema) and **multi-turn agent workloads**, where the same long context returns many times. It also offers an OpenAI-compatible API.

## Ollama

Ollama makes local and edge serving easy. It runs quantized models in the GGUF format, building on llama.cpp, on laptops, CPUs and single GPUs, and pulls models with one command. It exposes an OpenAI-compatible endpoint at `/v1`. It is excellent for development, demos and labs; it is not built for high-concurrency production traffic.

## NVIDIA's stack

- **TensorRT-LLM**: compiles models into optimised engines for NVIDIA GPUs.
- **NVIDIA Dynamo**: a framework for distributed and disaggregated serving, where prefill and decode run on separate groups of GPUs.
- **NVIDIA NIM**: microservices that package models and engines as supported containers, for teams that want vendor support.

For very large, multi-node deployments on Kubernetes there is also **llm-d**, an open-source distributed inference stack built on vLLM. You will meet it again when we look at Kubernetes.

## A simple decision tree

| Situation | Start with |
|---|---|
| Laptop, edge device, development or labs | Ollama |
| Production GPUs, many concurrent users | vLLM (or SGLang) |
| Agents and structured output dominate | SGLang |
| You want NVIDIA's enterprise support | NIM with TensorRT-LLM |
| Very large, multi-node serving | Dynamo or llm-d |

This is a starting point, not a rule. Benchmark your own model and prompts on the hardware you will use.

## What to compare

- An **OpenAI-compatible API**, so your client code doesn't change.
- A **metrics endpoint** for Prometheus (queue length, running and waiting requests, KV cache usage, tokens per second).
- **Supported model families** and **quantization formats**.
- **Multi-GPU** support (tensor and pipeline parallelism).
- **LoRA adapters**: serving small fine-tuned add-ons on top of one base model.
- **Structured output** support.
- Licence, community activity and support options.

## Worked example: vLLM on a GPU server

```bash
# Start an OpenAI-compatible server (port 8000)
vllm serve Qwen/Qwen2.5-1.5B-Instruct

# Same request format as Ollama
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "Qwen/Qwen2.5-1.5B-Instruct",
       "messages": [{"role": "user", "content": "Hello"}]}'

# Prometheus metrics
curl http://localhost:8000/metrics
```

Your helpdesk would only need `LLM_BASE_URL=http://<server>:8000/v1` and the new model name. The `/metrics` output is what you will scrape into Prometheus and use for autoscaling later.

## Pin versions

These projects release often, and behaviour, defaults and supported models change between releases. In production:

- pin the server version and the container **image digest**, not a floating tag such as `latest`;
- pin the model revision you download;
- read the release notes and run your benchmarks and evals before upgrading.

## Try it

In your Codespace, with Ollama running:

1. List the local models: `docker exec ollama ollama list`.
2. Call the OpenAI-compatible endpoint: `curl http://localhost:11434/v1/models`.
3. Note which features from the comparison list Ollama offers and which it doesn't, using the official documentation.
4. Nothing to clean up.

## Common mistakes

- Taking a laptop tool such as Ollama straight to high-concurrency production.
- Choosing a server from a benchmark chart instead of testing your own model, prompts and hardware.
- Running a floating image tag, so an upgrade happens without anyone deciding it.
- Forgetting to scrape the server's metrics, then scaling on CPU instead of queue depth.

## Key terms

- **Inference server**: software that serves a model behind an API.
- **Tensor parallelism**: splitting each layer of a model across GPUs.
- **Disaggregated serving**: running prefill and decode on separate GPU groups.
- **GGUF**: a quantized model file format used by llama.cpp and Ollama.
- **LoRA adapter**: a small set of fine-tuned weights applied on top of a base model.
