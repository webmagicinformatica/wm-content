from h import *
L = Lesson("05", "llmops-inference-servers", "What each serving engine is built for")
L.l("t1","title","Your helpdesk runs well on Ollama in a Codespace. Now a manager asks whether the same setup can serve five thousand support agents on real GPUs.")
L.l("t2","title","The honest answer depends on the inference server. Here is what the main ones are built for, and how to pick between them.")
L.l("v1","vllm","An inference server loads a model and turns it into an API. The most common default for production self-hosting is vLLM, an open-source project built for high throughput.")
L.l("v2","vllm","It brought paged attention for KV cache memory, and it uses continuous batching to keep the GPU busy with many users at once.")
L.l("v3","vllm","It supports prefix caching, quantized models, and tensor and pipeline parallelism, which split a model that is too big for one GPU across several.")
L.l("v4","vllm","And it ships an OpenAI-compatible server. One command, vllm serve with a model name, gives you the same chat completions API your code already uses.")
L.l("s1","sglang","SGLang is another open-source engine for fast production serving. Its prefix caching, called RadixAttention, shares cached prefixes across many requests in a tree.")
L.l("s2","sglang","That makes it strong for structured output and for multi-turn agent workloads, where the same long context comes back again and again.")
L.l("s2b","sglang","Like vLLM, it offers an OpenAI-compatible API, so switching between the two is mostly a configuration change.")
L.l("s3","sglang","Ollama is built for something else: easy local and edge serving. It runs quantized models in the GGUF format, building on llama.cpp, on laptops, CPUs and single GPUs.")
L.l("s4","sglang","It is great for development and for labs like ours. It is not built for high-concurrency production traffic.")
L.l("n1","nvidia","NVIDIA has its own stack. TensorRT-LLM compiles models into optimised engines for NVIDIA GPUs.")
L.l("n2","nvidia","NVIDIA Dynamo handles distributed and disaggregated serving, where prefill and decode run on separate groups of GPUs.")
L.l("n3","nvidia","And NIM microservices package models and engines as supported containers, for teams that want enterprise support rather than assembling the parts themselves.")
L.l("d1","decide","Put together, the choice often looks like a short decision tree. On a laptop or at the edge, use Ollama.")
L.l("d2","decide","On production GPUs with many users, start with vLLM. Consider SGLang when agents and structured output dominate the workload.")
L.l("d3","decide","If you want NVIDIA's enterprise support, look at NIM with TensorRT-LLM. And for very large, multi-node deployments, look at Dynamo or llm-d, a distributed stack built on vLLM.")
L.l("d4","decide","Treat this tree as a starting point, not a rule. Benchmark your own model and your own prompts on the hardware you will actually use, before you commit.")
L.l("c1","compare","Whichever you shortlist, compare the same features. Does it offer an OpenAI-compatible API, and a metrics endpoint that Prometheus can scrape?")
L.l("c2","compare","Does it support your model family and the quantization format you want? Can it use several GPUs, and serve LoRA adapters, small fine-tuned add-ons to a base model?")
L.l("c3","compare","And does it support structured output, so you can force answers to match a JSON schema?")
L.l("e1","example","Here is vLLM in practice. You start the server with one command, and it listens on port eight thousand by default.", cap="Here is vLLM in practice. You start the server with one command, and it listens on port 8000 by default.")
L.l("e2","example","Then you send the same chat completions request you would send to Ollama, only with a different base URL and model name.")
L.l("e3","example","And the metrics path returns Prometheus metrics, such as running and waiting requests and KV cache usage, which you will graph later.")
L.l("e4","example","One rule for all of these: versions move fast. Pin the server version and the image digest, and read the release notes before you upgrade.")
L.l("q1","quiz","Quick question. A team needs to serve an open model to thousands of concurrent users on its own GPUs, with an OpenAI-compatible API. Which server is the usual default?")
L.l("q2","quiz","vLLM. Ollama is excellent for local development, but vLLM is built for high-throughput serving with continuous batching and paged attention.")
L.l("r1","recap","So, vLLM is the common production default, and SGLang shines for structured output and agents.")
L.l("r2","recap","Ollama is for laptops, edge and labs. NVIDIA offers TensorRT-LLM, Dynamo and supported NIM containers.")
L.l("r3","recap","Compare servers on the same features, and pin versions and image digests before you deploy.")
L.l("o9","outro","Next, we'll look at quantization, GPU memory and sizing a deployment.")

L.s("title","title","Inference servers: vLLM, SGLang, Ollama and NVIDIA's stack",["From a laptop to thousands of users"])
L.s("vllm","bullets","vLLM: the production default",["**Paged attention** and continuous batching","Prefix caching and **quantized** models","Tensor and pipeline **parallelism**","OpenAI-compatible: `vllm serve <model>`"],
    [("v2","paged"),("v3","quantized"),("v3","parallelism"),("v4","OpenAI-compatible")])
L.s("sglang","compare","SGLang vs Ollama",["SGLang | Ollama","Fast production serving | Easy local and edge serving","RadixAttention prefix caching | GGUF models, built on llama.cpp","Structured output and agents | Laptops, CPUs, single GPUs","Many concurrent users | Development and labs"],
    [("s1","production"),("s1","RadixAttention"),("s2","structured"),("s4","development")])
L.s("nvidia","bullets","NVIDIA's stack",["**TensorRT-LLM**: optimised engines","**NVIDIA Dynamo**: distributed, disaggregated serving","**NIM**: packaged, supported containers"],
    [("n1","TensorRT-LLM"),("n2","Dynamo"),("n3","NIM")])
L.s("decide","diagram","Which server?",["Laptop or edge -> Ollama","Production GPUs -> vLLM","Agents, structured output -> SGLang","Enterprise support -> NIM"],
    [("d1","Ollama"),("d2","vLLM"),("d2","SGLang"),("d3","NIM")])
L.s("compare","bullets","What to compare",["**OpenAI-compatible** API","**Metrics** endpoint for Prometheus","Model families and **quantization** formats","**Multi-GPU** and LoRA adapters","**Structured output**"],
    [("c1","OpenAI-compatible"),("c1","metrics"),("c2","quantization"),("c2","LoRA"),("c3","structured")])
L.s("example","code","vLLM in practice",["Port **8000** by default","Pin the **version** and image digest"],
    code="# Start an OpenAI-compatible server (port 8000)\nvllm serve Qwen/Qwen2.5-1.5B-Instruct\n\n# Same request format as Ollama\ncurl http://localhost:8000/v1/chat/completions \\\n  -H \"Content-Type: application/json\" \\\n  -d '{\"model\": \"Qwen/Qwen2.5-1.5B-Instruct\",\n       \"messages\": [{\"role\": \"user\", \"content\": \"Hello\"}]}'\n\n# Prometheus metrics\ncurl http://localhost:8000/metrics",
    language="bash", cues=[("e1","command"),("e2","request"),("e3","metrics")])
L.s("quiz","quiz","Open model, thousands of concurrent users, own GPUs, OpenAI-compatible API. Usual default?",["Ollama","vLLM","llama.cpp on a CPU","A Jupyter notebook"],[("q2","vLLM")],answer="B")
L.s("recap","recap","Quick recap",["**vLLM** is the common production default","**SGLang** for structured output and agents","**Ollama** for laptops, edge and labs","Pin **versions** and image digests"],
    [("r1","vLLM"),("r1","SGLang"),("r2","Ollama"),("r3","pin")])
L.s("outro","outro","Thanks for learning with us",["Next: quantization, GPU memory and sizing"])

NOTES = r"""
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
"""
L.save(NOTES, "An inference server turns a model into an API, and each one is built for a different job. This lesson compares vLLM, SGLang, Ollama and NVIDIA's TensorRT-LLM, Dynamo and NIM, gives a simple decision tree, and lists the features to compare and why you should pin versions and image digests.",
 ["LLMOps","vLLM"], ["vLLM vs SGLang","vLLM vs Ollama","inference server comparison","NVIDIA NIM","TensorRT-LLM","llm-d","self-hosted LLM serving","LLMOps"])
