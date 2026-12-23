# Caching: prompt caching, response caching and semantic caching

Hundreds of users ask the helpdesk how to export their notes. Each time, the model reads the same long instructions and writes almost the same answer, and you pay for all of it. Caching can cut that cost and latency, but there are three different kinds of cache, each with its own risks.

| Cache | Where it lives | What it reuses | Main risk |
|---|---|---|---|
| Prompt (prefix) caching | Inside the provider or model server | Processing of a shared prompt prefix | Little; you just miss savings if the prefix changes |
| Exact response cache | Your app or gateway | The full answer to an identical request | Stale answers; leaking personal data |
| Semantic cache | Your app or gateway | The answer to a similar question | Wrong answer to a near-miss question |

## Prompt caching

A long, stable prefix (system prompt, rules, examples, fixed documents) is processed once and reused by later requests that start with exactly the same tokens. Self-hosted servers such as vLLM call this prefix caching; hosted providers call it prompt caching. Cached input tokens are usually cheaper and faster. Some providers cache automatically and others need you to mark the prefix; check your provider's current documentation and pricing.

To benefit:

- put stable content first and the changing part (the question, retrieved context for this question) last;
- keep timestamps, request ids and user names out of the start of the prompt;
- change the prefix deliberately, as a versioned prompt change.

## Exact response caching

If an identical request arrives again, return the stored answer without calling the model. The key must include everything that changes the answer:

```python
import hashlib, json

key = hashlib.sha256(json.dumps({
    "model": model,
    "prompt_version": prompt_version,
    "params": {"temperature": 0.2, "max_tokens": 400},
    "question": " ".join(question.lower().split()),  # normalised input
}, sort_keys=True).encode()).hexdigest()
```

- **Model and prompt version** in the key: otherwise a prompt or model change keeps serving old answers.
- **Parameters** such as temperature and max tokens.
- **Normalised input**: trimming spaces and lower-casing so trivial differences still hit.
- If retrieved documents feed the answer, invalidate when they change (or include a document version in the key).

Exact caching is safe for deterministic, non-personal questions, such as FAQs.

## Semantic caching

A semantic cache embeds each question (turns it into a vector of numbers that captures meaning) and returns the stored answer of the nearest cached question if it is close enough. It saves more, because people ask the same thing in different words. It can also return the wrong answer: "How do I delete a note?" and "How do I delete my account?" are close in wording, but the answers differ and one is destructive.

To limit the risk:

- use a strict similarity threshold and tune it with an eval set of near-miss pairs;
- restrict it to low-risk topics;
- log cache hits with the matched question so you can review them.

## Rules for every response cache

- **Never share answers across users** when they contain personal or tenant data. Scope the key to the user or tenant, or don't cache.
- **Time to live (TTL)** on every entry, and **invalidation** when source documents, prompts or models change.
- **Measure** hit rate, latency saved and cost saved. A cache nobody hits is only complexity.

## Worked example

The helpdesk adds an in-memory cache keyed on model, prompt version and the normalised question, with a TTL of five minutes (`CACHE_TTL_S=300`). "How do I export my notes?" and "how do i export my notes? " now share an entry. The second request returns in milliseconds with `cached: true`. When the team ships `answer_v2`, the key changes, so no old answers are served. The lab's cache only sees general product questions; once the helpdesk answers account-specific questions ("Why was I charged twice?"), those must not be cached at all, or only with the user in the key.

## Try it

1. Write three pairs of questions for the helpdesk that look similar but need different answers.
2. Write three pairs that look different but need the same answer.
3. Decide for each pair what an exact cache and a semantic cache would do.
4. Keep the pairs: they are a ready-made eval set for any semantic cache.

## Common mistakes

- Leaving the prompt version or model out of the cache key.
- Caching answers that contain one user's data and serving them to another.
- No TTL, so answers outlive the documents they came from.
- Loose semantic thresholds that nobody has evaluated.
- Changing the top of the prompt on every request and losing prompt caching.

## Key terms

- **Prompt (prefix) caching**: reusing the processing of an identical prompt start.
- **Exact response cache**: returning a stored answer for an identical request.
- **Semantic cache**: returning a stored answer for a similar question.
- **Embedding**: a vector that represents the meaning of text.
- **TTL**: how long an entry may be reused.
