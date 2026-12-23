from h import *
L = Lesson("06", "llmops-quantization-gpu-sizing", "How much GPU memory a model really needs")
L.l("t1","title","You want to self-host an eight billion parameter model. The cloud offers GPUs with different amounts of memory, and the prices differ a lot. Which one do you need?", cap="You want to self-host an 8 billion parameter model. The cloud offers GPUs with different amounts of memory, and the prices differ a lot. Which one do you need?")
L.l("t2","title","You can estimate it in a minute with simple arithmetic, then confirm it with a load test. Quantization is the main lever, and it comes with a trade-off.")
L.l("w1","weights","Start with the weights. Their memory is the number of parameters times the bytes used for each parameter.")
L.l("w2","weights","At sixteen-bit precision, each parameter takes two bytes. At eight-bit it takes one byte, and at four-bit about half a byte.", cap="At 16-bit precision, each parameter takes 2 bytes. At 8-bit it takes 1 byte, and at 4-bit about half a byte.")
L.l("w3","weights","So a model with seven to eight billion parameters needs about sixteen gigabytes in sixteen-bit, about eight in eight-bit, and about four to five in four-bit.", cap="So a model with 7 to 8 billion parameters needs about 16 GB in 16-bit, about 8 GB in 8-bit, and about 4 to 5 GB in 4-bit.")
L.l("w4","weights","Four-bit lands a little above the simple estimate, because some parts usually stay at higher precision and the format stores scaling data too.")
L.l("m1","more","But weights are not the whole story. The KV cache sits next to them, and it grows with context length, with the number of requests in the batch, and with the model's shape.")
L.l("m2","more","Then add overhead for activations, the temporary values during computation, and for the runtime itself.")
L.l("m3","more","So a model whose weights just fit will run, but with almost no room for the KV cache. It serves only a few short requests at a time.")
L.l("j1","formats","Quantization shrinks the weights by storing them at lower precision. Think of saving a photo as a smaller JPEG. It is much lighter, and usually good enough.")
L.l("j2","formats","Eight-bit formats include FP8 and INT8. Four-bit formats include AWQ, GPTQ and the Q4 variants of GGUF, the format Ollama uses.")
L.l("j3","formats","But lower precision can cost quality, often in ways a quick chat won't show: maths, code, rare languages, or following long instructions.")
L.l("j4","formats","So, just like with the photo, check it on the pictures you care about. Run your own eval set on the quantized model before you switch.")
L.l("h1","hardware","Now choose the hardware. If you can, fit the model plus its KV cache on one GPU, with headroom to spare.")
L.l("h2","hardware","When it doesn't fit, split the model across several GPUs with tensor parallelism. That works, but it adds cost and communication between GPUs.")
L.l("h3","hardware","And try small models first. A well-prompted small model often handles routine requests. The lab's half-billion and one-and-a-half-billion parameter models even answer on a CPU.", cap="And try small models first. A well-prompted small model often handles routine requests. The lab's 0.5B and 1.5B models even answer on a CPU.")
L.l("x1","measure","Arithmetic gives you a first guess. To be sure, measure. Run a load test at your expected concurrency and with realistic prompt and output lengths.")
L.l("x2","measure","Watch GPU memory, time to first token and tokens per second as the load rises.")
L.l("x3","measure","The right size is the smallest setup that meets your latency target at peak load, with some headroom left.")
L.l("e1","example","Here is a worked example. A team wants to serve an eight billion parameter model to about fifty users at once, with prompts of about two thousand tokens.", cap="Here is a worked example. A team wants to serve an 8 billion parameter model to about 50 users at once, with prompts of about 2,000 tokens.")
L.l("e2","example","At sixteen-bit, the weights alone take about sixteen gigabytes. The KV cache for fifty long sequences adds a large amount on top, which depends on the model's shape.", cap="At 16-bit, the weights alone take about 16 GB. The KV cache for 50 long sequences adds a large amount on top, which depends on the model's shape.")
L.l("e3","example","Option one is a larger GPU at sixteen-bit. Option two is an eight-bit version, which frees about eight gigabytes more for the KV cache on the same GPU.", cap="Option one is a larger GPU at 16-bit. Option two is an 8-bit version, which frees about 8 GB more for the KV cache on the same GPU.")
L.l("e4","example","They run their eval set on both. The eight-bit version keeps the same pass rate, so they load test it, confirm the time to first token at peak, and choose it.", cap="They run their eval set on both. The 8-bit version keeps the same pass rate, so they load test it, confirm the time to first token at peak, and choose it.")
L.l("q1","quiz","Quick question. Roughly how much memory do the weights of a fourteen billion parameter model need at sixteen-bit precision?", cap="Quick question. Roughly how much memory do the weights of a 14 billion parameter model need at 16-bit precision?")
L.l("q2","quiz","About twenty-eight gigabytes: fourteen billion parameters times two bytes. And the KV cache and overhead come on top of that.", cap="About 28 GB: 14 billion parameters times 2 bytes. And the KV cache and overhead come on top of that.")
L.l("r1","recap","So, weights memory is parameters times bytes per parameter: about two bytes at sixteen-bit, one at eight-bit, half a byte at four-bit.", cap="So, weights memory is parameters times bytes per parameter: about 2 bytes at 16-bit, 1 at 8-bit, half a byte at 4-bit.")
L.l("r2","recap","The KV cache and overhead come on top, and grow with context and concurrency.")
L.l("r3","recap","Quantization saves memory but can cost quality, so evaluate it. Then confirm the size with a load test.")
L.l("o9","outro","Next, we'll look at the AI gateway: one front door for every model.")

L.s("title","title","Quantization, GPU memory and sizing a deployment",["Estimate, quantize, then measure"])
L.s("weights","bullets","Weights memory",["Memory = **parameters × bytes** each","16-bit: **2 bytes**, 8-bit: **1 byte**, 4-bit: **½ byte**","7–8B model: **~16 GB**, ~8 GB, ~4–5 GB","4-bit adds a little for **scales**"],
    [("w1","parameters"),("w2","sixteen-bit"),("w3","billion"),("w4","scaling")])
L.s("more","bullets","More than the weights",["**KV cache**: context, batch, model shape","**Activations** and runtime overhead","Just fits = **few requests** at a time"],
    [("m1","KV"),("m2","activations"),("m3","few")])
L.s("formats","bullets","Quantization formats",["**8-bit**: FP8, INT8","**4-bit**: AWQ, GPTQ, GGUF Q4","Lower precision can **cost quality**","**Evaluate** on your own tasks"],
    [("j2","FP8"),("j2","AWQ"),("j3","quality"),("j4","eval")])
L.s("hardware","bullets","Choosing hardware",["Fit model + KV cache on **one GPU**","**Tensor parallelism** when it doesn't fit","**Small models first** for routine requests"],
    [("h1","GPU"),("h2","tensor"),("h3","small")])
L.s("measure","diagram","Measure, don't guess",["Realistic load test -> Memory, TTFT, tokens/s: watch","Memory, TTFT, tokens/s -> Smallest setup meeting the SLO"],
    [("x1","load"),("x3","smallest")])
L.s("example","diagram","Worked example: 8B model, 50 users",["16-bit weights: ~16 GB","16-bit weights: ~16 GB -> Larger GPU","16-bit weights: ~16 GB -> 8-bit version: frees ~8 GB","8-bit version -> Evals and load test: choose"],
    [("e1","worked"),("e3","larger"),("e3","eight-bit"),("e4","eval")])
L.s("quiz","quiz","Weights of a 14B model at 16-bit: roughly how much memory?",["About 7 GB","About 14 GB","About 28 GB","About 56 GB"],[("q2","twenty-eight")],answer="C")
L.s("recap","recap","Quick recap",["Weights = **parameters × bytes**","KV cache and overhead **on top**","**Evaluate** quantization, then **load test**"],
    [("r1","weights"),("r2","KV"),("r3","quantization")])
L.s("outro","outro","Thanks for learning with us",["Next: the AI gateway"])

NOTES = r"""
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
"""
L.save(NOTES, "You can estimate a model's GPU memory from its parameter count and precision, then add the KV cache and overhead. This lesson explains 8-bit and 4-bit quantization formats, why lower precision must be checked with evals, how to choose hardware, and why a load test settles the size.",
 ["LLMOps","GPU"], ["LLM GPU memory calculation","quantization explained","AWQ vs GPTQ","GGUF","FP8","sizing LLM deployment","KV cache memory","LLMOps"])
