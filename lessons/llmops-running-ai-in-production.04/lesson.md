# How inference works: prefill, decode, the KV cache and batching

Send a long question to a model and you notice two things: a pause before anything appears, and then a steady stream of words. They come from two different phases of inference. Knowing them explains most of what you will measure later: latency, GPU memory and throughput.

An analogy: prefill is reading the whole exam question; decode is writing the answer one word at a time while remembering everything said so far.

## Prefill and decode

- **Prefill** processes all prompt tokens in parallel and produces the first output token. It is compute-heavy, and its cost grows with prompt length.
- **Decode** generates one token at a time. Each new token needs another forward pass through the model. Each step is small, and is limited mostly by how fast the GPU can read the model's weights and cached data from memory.

## Two parts of latency

- **Time to first token (TTFT)**: mostly prefill, plus any time waiting in a queue. It grows with the prompt length.
- **Time per output token (TPOT)**, also called inter-token latency: how fast text streams once it starts.
- **Total latency** ≈ TTFT + output tokens × time per output token.

Illustrative example: with 0.5 s to the first token and 50 ms per token, a 200-token answer takes about 0.5 + 200 × 0.05 = 10.5 s. Halving the answer length saves far more time than trimming a few prompt tokens. You will measure both numbers for real in the lab.

## The KV cache

In a transformer, each new token "attends" to all earlier tokens using their attention **keys and values**. Recomputing them every step would be wasteful, so the server stores them in the **KV cache**.

- It lives in **GPU memory**, next to the model weights.
- It grows with **context length** (prompt plus output so far) and with the **number of concurrent requests**.
- It is the reason long contexts and many simultaneous users run out of memory even when the weights fit easily.

## Batching

A single request leaves most of a GPU idle during decode, so servers run many requests together.

| Static batching | Continuous batching |
|---|---|
| Waits until the whole batch finishes | Adds and removes requests at every step |
| Short requests wait for long ones | Finished requests leave at once |
| GPU idles at the end of a batch | GPU stays busy |

**Paged attention**, introduced by vLLM, stores the KV cache in small fixed-size blocks, like pages of virtual memory. Less memory is wasted on reserved but unused space, so more requests fit in a batch.

## Prefix caching

Many requests share the same beginning: a long system prompt, fixed instructions, or the same document. **Prefix caching** keeps the KV cache of that shared prefix and reuses it, so prefill only processes the new part. Hosted providers offer a similar feature, usually called prompt caching.

To benefit:

- put stable content first (system prompt, rules, examples) and the changing part (the user's question) last;
- avoid putting timestamps, request ids or user names at the top of the prompt;
- change the prefix deliberately, as a versioned prompt change.

## Throughput versus latency

Bigger batches raise the total tokens per second a server produces, which lowers cost per token, but each user's tokens may arrive more slowly. Tune batch size and concurrency against your latency target (for example a TTFT goal at the 95th percentile), not for the highest throughput figure.

**Streaming** returns tokens as they are generated. It doesn't make the model faster, but users see the first words at TTFT instead of waiting for the full answer, so perceived latency improves greatly.

## Worked example

The helpdesk adds three help articles to each prompt. Before, prompts were about 300 tokens; now they are about 1,500. Answers stay around 150 tokens. TTFT rises because prefill has more to process; time per output token stays about the same; KV cache use per request rises, so fewer requests fit at once on a GPU. Moving the articles after a fixed system prompt lets prefix caching reuse the system prompt, but not the articles, because they differ per question.

## Try it

With Ollama running in your Codespace, stream a response and watch it:

```bash
curl -N http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen2.5:0.5b", "stream": true,
       "messages": [{"role": "user", "content": "Explain sync conflicts in three sentences."}]}'
```

1. Run it and notice the pause before the first chunk, then the steady flow.
2. Run it again with a much longer message (paste a few paragraphs first) and compare the pause.
3. Ask for "one sentence" and then "ten sentences" and compare the total time.
4. Nothing to clean up.

## Common mistakes

- Reporting one average latency number instead of TTFT and time per token.
- Assuming a model "fits" because its weights fit, and forgetting the KV cache.
- Putting changing data at the start of the prompt and losing prefix caching.
- Tuning for maximum throughput and missing the user-facing latency target.

## Key terms

- **Prefill**: processing the prompt in parallel to produce the first token.
- **Decode**: generating output one token at a time.
- **TTFT**: time to first token.
- **KV cache**: stored attention keys and values for processed tokens.
- **Continuous batching**: changing the batch at every decode step.
- **Prefix caching**: reusing the KV cache of a shared prompt prefix.
