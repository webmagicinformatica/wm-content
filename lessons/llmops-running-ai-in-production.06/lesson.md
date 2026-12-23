# Quantization, GPU memory and sizing a deployment

You want to self-host an 8 billion parameter model, and the cloud offers GPUs with very different memory sizes and prices. You can estimate what you need with simple arithmetic, then confirm it with a load test. Quantization is the main lever for making a model smaller, and it has a cost you must check.

## Weights memory

Weights memory = number of parameters × bytes per parameter.

| Precision | Bytes per parameter | 7–8B model (approx.) |
|---|---|---|
| 16-bit (FP16, BF16) | 2 | about 16 GB |
| 8-bit (FP8, INT8) | 1 | about 8 GB |
| 4-bit (AWQ, GPTQ, GGUF Q4) | about 0.5 | about 4–5 GB |

4-bit models come out a little larger than the simple estimate, because some layers usually stay at higher precision and the format stores scaling factors.

## Everything else on the GPU

- **KV cache**: grows with context length, with the number of concurrent sequences in the batch, and with the model's shape (number of layers, attention heads and their size). For long contexts and many users it can rival or exceed the weights.
- **Activations**: temporary values during computation.
- **Runtime overhead**: the inference server, CUDA libraries and memory fragmentation.

A model whose weights only just fit will start, but it leaves little room for the KV cache, so it serves only a few short requests at a time. Inference servers such as vLLM reserve a share of GPU memory up front and use what is left after the weights for the KV cache.

## Quantization in plain words

Quantization stores weights (and sometimes activations or the KV cache) at lower precision. It is like saving a photo as a smaller JPEG: much lighter, usually good enough, but check it on the pictures you care about.

- **8-bit**: FP8 (on GPUs that support it) and INT8. Usually a small quality change.
- **4-bit**: AWQ and GPTQ for GPU servers; GGUF Q4 variants for llama.cpp and Ollama. Bigger savings, more risk.

Quality losses often hide in places a quick chat won't reveal: arithmetic, code, less common languages, long instructions, or strict output formats. So:

1. Run your own eval set on the full-precision and quantized versions.
2. Compare pass rates per test tag, not only the average.
3. Compare latency and throughput too: smaller weights often speed up decode, because less data moves from memory per token.

## Choosing hardware

- Fit the model **plus** KV cache, with headroom, on one GPU if you can. One GPU is simpler and avoids communication overhead.
- When it doesn't fit, use **tensor parallelism** to split the model across several GPUs in one machine.
- Try **small models first**. A well-prompted small model often handles routine requests. The lab's `qwen2.5:0.5b` and `qwen2.5:1.5b` run on a CPU in a Codespace. Ollama's default model tags are typically 4-bit quantized; check the tag details on the model's page.

## Measure, don't guess

Arithmetic gives a first estimate. Then run a load test:

- use your expected concurrency and realistic prompt and output lengths;
- watch GPU memory, KV cache usage, time to first token and tokens per second;
- raise the load until latency breaks your target.

The right size is the smallest setup that meets your latency target at peak load, with headroom.

## Worked example

A team wants to serve an 8B model to about 50 concurrent users with prompts of about 2,000 tokens.

1. Weights at 16-bit: 8 billion × 2 bytes ≈ 16 GB.
2. The KV cache for 50 sequences of a few thousand tokens adds a large, model-dependent amount; check the model card's architecture and the server's logs, which report how many tokens of KV cache fit.
3. Option A: one larger-memory GPU at 16-bit. Option B: an 8-bit version, which frees about 8 GB more for the KV cache on the same GPU.
4. They run the eval set on both. The 8-bit version keeps the same pass rate on their tags, so they load test it, confirm TTFT at peak, and choose it.

## Try it

In your Codespace:

1. Run `docker exec ollama ollama list` and note the size of each model.
2. Run `docker exec ollama ollama show qwen2.5:1.5b` and find the parameter count and quantization level.
3. Check the arithmetic: parameters × bytes per parameter for that quantization, compared with the size on disk.
4. Nothing to clean up.

## Common mistakes

- Sizing for the weights only and forgetting the KV cache and overhead.
- Switching to 4-bit because "it seemed fine in a chat", without running evals.
- Splitting a model across GPUs when a quantized version would fit on one.
- Choosing hardware from spec sheets instead of a load test at realistic concurrency.

## Key terms

- **Precision**: how many bits store each number (16, 8, 4).
- **Quantization**: storing weights at lower precision to save memory.
- **AWQ, GPTQ**: 4-bit quantization methods for GPU serving.
- **GGUF**: the model format used by llama.cpp and Ollama.
- **Headroom**: spare capacity kept for peaks and the KV cache.
