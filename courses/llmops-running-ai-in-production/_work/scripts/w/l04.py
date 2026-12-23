from h import *
L = Lesson("04", "llmops-how-inference-works", "Why latency has two parts, and what keeps a GPU busy")
L.l("t1","title","You send a long question to a model. Nothing happens for a moment, then the answer streams out word by word at a steady pace.")
L.l("t2","title","That pause and that pace come from two different phases of inference. Once you can tell them apart, latency, memory and throughput start to make sense.")
L.l("p1","phases","Picture a student in an exam. First they read the whole question. Then they write the answer one word at a time, while remembering everything said so far.")
L.l("p2","phases","The model works the same way. The first phase is called prefill. The model reads the whole prompt, processing all its tokens in parallel, and produces the first output token.")
L.l("p3","phases","The second phase is decode. The model generates one token at a time, and each new token needs another pass through the model.")
L.l("p4","phases","Prefill is heavy on compute, because many tokens are processed at once. Decode is many small steps, each limited mostly by how fast the GPU can read the model's weights from memory.")
L.l("l1","latency","So latency has two parts. Time to first token, or TTFT, is mostly prefill, and it grows with the length of the prompt.")
L.l("l2","latency","Time per output token, also called inter-token latency, sets how fast the text streams once it starts.")
L.l("l3","latency","Total latency is roughly the time to first token, plus the number of output tokens times the time per token. Long answers are slow answers.")
L.l("l4","latency","For example, with half a second to the first token and fifty milliseconds per token, a two hundred token answer takes about ten and a half seconds.", cap="For example, with 0.5 s to the first token and 50 ms per token, a 200-token answer takes about 10.5 s.")
L.l("k1","kv","During decode, each new token has to look back at every token before it. Recomputing all of that every step would be wasteful.")
L.l("k2","kv","So the server keeps a KV cache. It stores the attention keys and values for every token already processed, so they are computed once and reused.")
L.l("k3","kv","The KV cache lives in GPU memory, next to the model weights. It grows with the context length and with the number of requests running at the same time.")
L.l("k4","kv","That is why long contexts and many concurrent users run out of GPU memory, even when the model itself fits comfortably.")
L.l("b1","batching","One request alone leaves most of a GPU idle during decode. Servers run many requests together in a batch.")
L.l("b2","batching","Older static batching waited for the whole batch to finish, so short requests waited for long ones, and the GPU idled at the end.")
L.l("b3","batching","Continuous batching adds and removes requests from the running batch at every step. A finished request leaves at once, a new one joins, and the GPU stays busy.")
L.l("b4","batching","vLLM added paged attention, which manages the KV cache in small blocks, like pages of virtual memory, so little memory is wasted and more requests fit.")
L.l("x1","prefix","There is one more trick. Many requests start with the same long prefix, such as a system prompt and fixed instructions.")
L.l("x2","prefix","Prefix caching reuses the KV cache of that shared prefix across requests, so prefill only has to process the new part.")
L.l("x3","prefix","This is why a stable prompt prefix is cheaper and faster. Put the fixed text first and the changing question last, and don't change the prefix casually.")
L.l("v1","tradeoff","Batching also creates a trade-off. Bigger batches raise the total tokens per second the server produces, but each user's tokens can arrive more slowly.")
L.l("v2","tradeoff","So you tune batch size and concurrency for your latency target, not for the highest throughput number.")
L.l("v3","tradeoff","And streaming the response helps users a lot. They see the first words at the time to first token, instead of waiting for the full answer.")
L.l("q1","quiz","Quick question. You add three long help articles to every prompt. Answers are the same length as before. Which number grows the most?")
L.l("q2","quiz","Time to first token. A longer prompt means more prefill work, while the time per output token stays roughly the same.")
L.l("r1","recap","So, prefill reads the whole prompt and sets the time to first token. Decode writes one token at a time and sets the streaming speed.")
L.l("r2","recap","The KV cache avoids recomputing past tokens, and it fills GPU memory as contexts and users grow.")
L.l("r3","recap","Continuous batching keeps the GPU busy, and prefix caching rewards a stable prompt prefix.")
L.l("o9","outro","Next, we'll look at inference servers: vLLM, SGLang, Ollama and NVIDIA's stack.")

L.s("title","title","How inference works: prefill, decode, the KV cache and batching",["Read the question, then write the answer"])
L.s("phases","diagram","Two phases of inference",["Prompt -> Prefill: all tokens in parallel","Prefill -> First token","First token -> Decode: one token per step"],
    [("p2","prefill"),("p2","output"),("p3","decode")])
L.s("latency","bullets","Two parts of latency",["**TTFT** grows with prompt length","**Time per output token** sets streaming speed","Total ≈ TTFT + output tokens × time per token","0.5 s + 200 × 50 ms ≈ **10.5 s**"],
    [("l1","TTFT"),("l2","streams"),("l3","total"),("l4","example")])
L.s("kv","bullets","The KV cache",["Stores **keys and values** of past tokens","Computed once, **reused** every step","Lives in **GPU memory**","Grows with **context** and **concurrency**"],
    [("k2","stores"),("k2","reused"),("k3","GPU"),("k4","contexts")])
L.s("batching","compare","Static vs continuous batching",["Static batching | Continuous batching","Waits for the whole batch | Joins and leaves every step","Short requests wait | Finished requests leave at once","GPU idles at the end | GPU stays busy"],
    [("b2","static"),("b2","short"),("b3","busy")])
L.s("prefix","diagram","Prefix caching",["Request A -> Shared prefix: computed once","Request B -> Shared prefix: KV cache reused","Request B -> New question only: prefill"],
    [("x1","many"),("x2","reuses"),("x2","new")])
L.s("tradeoff","compare","Throughput vs latency",["Server throughput | User latency","Bigger batches, more tokens/s | Each user may wait longer","Good for cost | Good for experience","Tune to your latency target | Stream to show words early"],
    [("v1","bigger"),("v2","tune"),("v3","streaming")])
L.s("quiz","quiz","Three long articles added to every prompt, same answer length. What grows most?",["Time per output token","Time to first token","Number of output tokens","Model weight memory"],[("q2","time")],answer="B")
L.s("recap","recap","Quick recap",["**Prefill** sets time to first token","**Decode** sets streaming speed","The **KV cache** fills GPU memory","**Continuous batching** and **prefix caching** raise efficiency"],
    [("r1","prefill"),("r1","decode"),("r2","cache"),("r3","continuous")])
L.s("outro","outro","Thanks for learning with us",["Next: inference servers"])

NOTES = r"""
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
"""
L.save(NOTES, "LLM inference has two phases: prefill reads the whole prompt and sets the time to first token, and decode writes one token at a time and sets the streaming speed. You will see what the KV cache stores and why it fills GPU memory, how continuous batching and paged attention keep a GPU busy, and why prefix caching rewards stable prompt prefixes.",
 ["LLMOps","LLMInference"], ["prefill and decode","time to first token","KV cache explained","continuous batching","paged attention","prefix caching","LLM latency","LLM inference","LLMOps"])
