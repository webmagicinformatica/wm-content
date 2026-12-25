# Better retrieval with reranking: cross-encoders, rerank APIs and LLMs

A customer asks, "Can I return hiking boots I wore on one trek?" Hybrid search brings back fifteen candidates. The passage that answers it, the returns policy line "Footwear that has been worn outdoors cannot be returned, unless it has a manufacturing defect", is among them, but at rank nine, below boot-care tips and the sizing page. The assistant only reads the top four, so it never sees the answer.

The right passage was retrieved. It was ranked too low. That is the job of a **reranker**.

## Retrieve wide, then rerank

A two-stage pipeline:

1. **Retrieve wide and fast**: hybrid search returns 20 to 50 candidates in milliseconds.
2. **Rerank with a stronger model**: score each candidate against the question.
3. **Keep the best few**: 3 to 8 passages go into the prompt.

The first stage is tuned for **recall** (don't miss the right passage); the reranker is tuned for **precision** (put the right passage first).

## Why a reranker is more accurate

- An embedding model is a **bi-encoder**: it encodes the question and each passage **separately**, then compares two vectors. It's fast, because passage vectors are computed once, at indexing time, but the question and the passage never "see" each other.
- A **cross-encoder** reads the question and the passage **together**, as one input, and outputs a relevance score. It can notice that "worn on one trek" relates to "worn outdoors", and that a boot-care tip doesn't answer a returns question. It is slower, because it runs once per candidate at query time, but it is much more accurate.

## Your options

| Option | Examples | Trade-offs |
|---|---|---|
| Open cross-encoder models, run locally | Rerankers on model hubs, run with a library such as sentence-transformers | No per-call price; needs CPU or GPU capacity; you host it |
| Hosted rerank APIs | Cohere Rerank, Voyage AI, rerankers on cloud AI platforms | One API call per query; per-call price; data leaves your system |
| An LLM asked to score relevance | Any chat model with a short scoring prompt | Flexible, no new service; slowest and most expensive per candidate |

Check each provider's current models, limits and pricing before you choose.

An LLM reranker can be as simple as: "Rate from 0 to 10 how well this passage answers the question. Reply with the number only." Divide the number by 10 to get a score from 0 to 1, run it for each candidate, or ask for scores for all candidates in one call with structured output. Small local models judge a plain yes or no more reliably than a 0 to 10 scale, so a reranker built on one often asks "is this passage relevant, yes or no?" instead; the lab does that.

## Costs, and when it is worth it

Reranking adds **latency** (one more model step before the answer) and **cost** (a price per call, or compute). It is worth it when your evaluation shows a specific pattern: **the right passage is retrieved, but ranked too low**. If the right passage isn't in the candidates at all, reranking can't help; fix parsing, chunking or search first. If it's already at rank one, reranking adds cost for nothing.

## A relevance threshold

A reranker gives you something hybrid search doesn't: a meaningful **relevance score**. Use it to set a **threshold**. If no candidate scores above it, the passages don't answer the question, and the assistant should **say it doesn't know** (and offer a human or a link) instead of answering from weak passages. Set the threshold from your evaluation data: check which scores the right passages get and which scores off-topic questions get.

## Measure before and after

Run the same evaluation set with and without the reranker and compare:

- **hit rate at your cut-off** (is the right passage in the top 4?);
- answer correctness;
- latency and cost per question.

Keep the reranker only if the improvement is worth what it costs.

## Worked example: the boots question

```text
hybrid search (15 candidates)          LLM score / 10
 1 care-boots#1  Cleaning               returns-policy#4  0.9   kept
 2 sizing#1      Hiking boots           returns-policy#3  0.8   kept
 ...                                    returns#1         0.6   kept
 9 returns-policy#4  Items we cannot    care-boots#1      0.2   dropped
   accept                               sizing#1          0.1   dropped
```

Before reranking, the right passage is ninth and never reaches the model. After reranking, it is first, and the threshold drops the boot-care and sizing chunks. The answer is now correct: worn footwear can't be returned unless it has a manufacturing defect. For an off-topic question such as "What's the best trek near Manali?", every candidate scores below the threshold, and the assistant says it doesn't know.

## Try it

1. Take five questions where you know the right passage.
2. Retrieve 15 candidates for each and note the right passage's rank.
3. Score each candidate with a short LLM prompt (0 to 10) and re-sort.
4. Compare the ranks before and after, and choose a threshold that drops off-topic passages. Nothing to clean up.

## Common mistakes

- Adding a reranker before checking whether the right passage is retrieved at all.
- Reranking only the top 3, which leaves nothing for the reranker to fix.
- Using no threshold, so the model always gets four passages, even irrelevant ones.
- Forgetting the latency and cost, especially with an LLM scoring many candidates.
- Not measuring before and after on the same evaluation set.

## Key terms

- **Reranker**: a model that reorders retrieved candidates by relevance to the question.
- **Bi-encoder**: a model that embeds the question and passages separately.
- **Cross-encoder**: a model that reads the question and a passage together and scores them.
- **Relevance threshold**: the minimum score a passage needs to be used.
