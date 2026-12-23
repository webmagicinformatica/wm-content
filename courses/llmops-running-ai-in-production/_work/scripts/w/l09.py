from h import *
L = Lesson("09", "llmops-caching", "Three caches, three different risks")
L.l("t1","title","Every day, hundreds of users ask your helpdesk how to export their notes. Each time, the model reads the same long instructions and writes almost the same answer, and you pay for all of it.")
L.l("t2","title","Caching can cut that cost and latency. But there are three very different kinds of cache, and each one can go wrong in its own way.")
L.l("k1","kinds","The first kind is prompt caching, also called prefix caching. It happens inside the provider or the model server, and it reuses work on the start of the prompt.")
L.l("k2","kinds","The second is an exact response cache. If the same request arrives again, you return the stored answer without calling the model at all.")
L.l("k3","kinds","The third is a semantic cache. If a new question is close in meaning to one you already answered, you return that earlier answer.")
L.l("p1","prompt","Start with prompt caching. A long, stable prefix, such as the system prompt and fixed documents, is processed once and then reused by later requests.")
L.l("p2","prompt","Providers usually charge less for cached input tokens and respond faster. Check your provider's current documentation for how caching is enabled and priced.")
L.l("p3","prompt","The rule is simple. Keep the stable part first, and the changing part, such as the user's question, last. A timestamp at the top of the prompt breaks the cache for every request.")
L.l("p4","prompt","And treat the prefix as part of a versioned prompt. Change it on purpose, not by accident.")
L.l("e1","exact","Next, the exact response cache. The key is a hash of everything that changes the answer: the model, the prompt version, the parameters, and the normalised input.")
L.l("e2","exact","Normalising means small clean-ups, such as trimming spaces and lower-casing, so trivial differences still hit the cache.")
L.l("e3","exact","The model and the prompt version must be in the key. Leave them out, and after a prompt change the cache keeps serving answers from the old prompt.")
L.l("e4","exact","An exact cache is safe for deterministic, non-personal questions, such as frequently asked questions about the product.")
L.l("e5","exact","In the lab, a repeated question comes back in a few milliseconds, marked as cached. When you ship a new prompt version, the key changes, so no old answers are served.")
L.l("s1","semantic","A semantic cache goes further. It turns each question into an embedding, a list of numbers that captures meaning, and looks for a cached question nearby.")
L.l("s2","semantic","That saves money, because many people ask the same thing in different words. But it can return the wrong answer to a subtly different question.")
L.l("s3","semantic","How do I delete a note, and how do I delete my account, look close. The answers are very different, and one of them is destructive.")
L.l("s4","semantic","So use a strict similarity threshold, evaluate the cache with near-miss pairs like these, and keep it away from risky topics.")
L.l("r1","rules","Some rules apply to every response cache. Never share cached answers across users when they contain personal or tenant data. Scope the key to the user or tenant, or don't cache.")
L.l("r2","rules","Set a time to live on every entry, and invalidate entries when the source documents change. Otherwise users get yesterday's answer about today's product.")
L.l("r2b","rules","In the helpdesk, a question like why was I charged twice is about one account, so it is never cached at all.")
L.l("r3","rules","And measure. Track the hit rate, the latency saved and the cost saved. A cache nobody hits is just extra complexity and one more thing that can go wrong.")
L.l("q1","quiz","Quick question. You ship prompt version two, but users keep getting answers in the old style for hours. What is the likely cause?")
L.l("q2","quiz","The response cache key doesn't include the prompt version, so old answers still match. Add the model and prompt version to the key.")
L.l("c1","recap","So, prompt caching reuses a stable prefix: put fixed content first and the question last.")
L.l("c2","recap","An exact cache key needs the model, prompt version, parameters and normalised input.")
L.l("c3","recap","Semantic caches need strict thresholds and evals, and no cache may share personal data across users.")
L.l("o9","outro","Next, we'll look at prompts as code: versioning, templates and review.")

L.s("title","title","Caching: prompt caching, response caching and semantic caching",["Save cost and time, without wrong answers"])
L.s("kinds","bullets","Three kinds of cache",["**Prompt caching**: prefix reused in the server","**Exact cache**: same request, stored answer","**Semantic cache**: similar question, stored answer"],
    [("k1","prompt"),("k2","exact"),("k3","semantic")])
L.s("prompt","bullets","Prompt caching",["Stable **prefix** processed once, reused","Cheaper, faster **cached input**","**Stable first**, changing part last"],
    [("p1","prefix"),("p2","cached"),("p3","stable")])
L.s("exact","code","An exact cache key",["Key includes **model** and **prompt version**","Safe for **FAQs**, not personal data"],
    code="key = hashlib.sha256(json.dumps({\n    \"model\": model,\n    \"prompt_version\": prompt_version,\n    \"params\": {\"temperature\": 0.2, \"max_tokens\": 400},\n\n    \"question\": \" \".join(question.lower().split()),\n}, sort_keys=True).encode()).hexdigest()",
    language="python", cues=[("e1","hash"),("e2","normalising")])
L.s("semantic","compare","Exact vs semantic cache",["Exact cache | Semantic cache","Same request, same answer | Similar question, same answer","Hash lookup | Embedding similarity","Safe for FAQs | Risk: near-miss questions"],
    [("s1","embedding"),("s1","nearby"),("s2","wrong")])
L.s("rules","bullets","Rules for every response cache",["Never share **personal or tenant** answers","**Time to live** and invalidation","Measure **hit rate** and savings"],
    [("r1","personal"),("r2","live"),("r3","hit")])
L.s("quiz","quiz","After shipping prompt v2, users get old-style answers for hours. Likely cause?",["The model server ran out of GPU memory","The cache key lacks the prompt version","Prompt caching is turned off","The time to live is set to zero"],[("q2","cache")],answer="B")
L.s("recap","recap","Quick recap",["Prompt caching: **stable prefix first**","Exact key: model, **prompt version**, params, input","Semantic: **strict threshold**; no shared personal data"],
    [("c1","prompt"),("c2","exact"),("c3","semantic")])
L.s("outro","outro","Thanks for learning with us",["Next: prompts as code"])

NOTES = r"""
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

The helpdesk adds an in-memory cache keyed on model, prompt version and the normalised question, with a TTL of one hour. "How do I export my notes?" and "how do i export my notes? " now share an entry. The second request returns in milliseconds with `cached: true`. When the team ships `answer_v2`, the key changes, so no old answers are served. Answers to account-specific questions ("Why was I charged twice?") are not cached at all.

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
"""
L.save(NOTES, "There are three kinds of cache for LLM applications: prompt caching inside the model server, exact response caching and semantic caching. You will learn how to order a prompt for prompt caching, what must go into a response cache key, why semantic caches can return wrong answers to near-miss questions, and the privacy rules every cache needs.",
 ["LLMOps","Caching"], ["prompt caching","semantic caching","LLM response cache","cache key design","prefix caching","LLM cost reduction","LLM latency","LLMOps"])
