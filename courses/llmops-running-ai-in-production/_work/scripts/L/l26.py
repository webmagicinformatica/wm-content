import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.26"
TITLE = "Cutting cost without cutting quality: routing, cascades, batching and prompt trimming"
notes = r'''
# Cutting cost without cutting quality: routing, cascades, batching and prompt trimming

Finance asks you to halve the helpdesk's model bill. The quickest way is to switch everything to the smallest model and cut the prompt in half. You would hit the target, and a week later support tickets would double. Cost work on LLM features is only done when quality is shown to hold. This page covers the main levers and how to prove each one is safe.

## Right-size the model

The biggest lever is usually the model itself. Prices per token can differ by an order of magnitude or more between small and large models from the same provider. Many requests, such as short FAQ answers, classification or extraction, don't need the largest model.

- Run your eval set against a smaller model, per tag, not just overall.
- Use the large model only for the tags where evals show it is needed.
- Re-check when providers release new small models; the trade-off moves over time.

## Routing and cascades

| Approach | How it works | Trade-off |
|---|---|---|
| **Routing** | Rules or a small classifier send each request to the cheapest model likely to succeed | The router can misjudge; evaluate it as its own component |
| **Cascade** | Try the small model first; escalate to the large model when confidence is low or a check fails | Escalated requests pay twice and wait longer |

A simple router for the helpdesk:

```python
FAQ_TOPICS = {"export", "password", "offline"}

def pick_model(question: str, topic: str) -> str:
    if len(question.split()) <= 12 and topic in FAQ_TOPICS:
        return "qwen2.5:0.5b"   # short FAQ-style question
    return "qwen2.5:1.5b"       # everything else
```

A cascade adds a check after the small model's answer, for example "is the JSON valid?", "does it cite a source?", or a confidence score, and calls the larger model only when the check fails. Track the escalation rate: if most requests escalate, the cascade costs more than calling the large model directly.

## Trim tokens

Every token you add to each request is paid on every request:

- **Shorter system prompts**: remove duplicated rules and long examples the model doesn't need; test each removal with evals.
- **Fewer, smaller retrieved chunks**: three good chunks often beat eight mediocre ones, for both cost and quality.
- **Summarised chat history**: keep the last few turns verbatim and a short summary of the rest, instead of resending everything.
- **`max_tokens` limits** on output, and instructions to answer concisely; output tokens are the expensive ones.

## Caching

Two caches, covered in more depth with caching:

- **prompt caching** for a long, stable prefix: keep the system prompt and fixed content first so the discounted cached rate applies;
- **response caching** for repeated questions, with the model and prompt version in the key.

## Batch APIs

Work that can wait, such as nightly summaries, tagging old tickets or offline evals, can go through a provider's **batch API**: you submit many requests at once and get results later, within a stated window. Major providers often price batch work at around half the normal rate; check your provider's current terms and limits. Batch suits work with no user waiting; never interactive chat.

## Every saving is a change

Each lever changes behaviour, so treat it like any release:

1. Run the eval suite **before and after** and compare pass rate per tag, not only overall.
2. Compare cost per request and latency on the same eval run.
3. Release behind a flag or canary and watch the online quality score.
4. Keep the change only if quality holds; otherwise adjust or revert.

## Worked example

The helpdesk team tries three changes in turn and records them in `docs/cost.md`:

| Change | Cost per request | Eval pass rate |
|---|---|---|
| Baseline (all 1.5B) | 100% | 11/12 |
| Router: short FAQs to 0.5B | about 70% | 11/12 |
| Also cut retrieved chunks from 4 to 2 | about 55% | 9/12 |

The router keeps quality; cutting chunks loses two cases about sharing. They keep the router, revert the chunk change and try trimming the system prompt instead. The numbers are illustrative; yours come from your own eval runs.

## Try it

1. Pick a feature and estimate which share of its requests are simple enough for a small model.
2. Write a routing rule for them and an eval tag to check it.
3. List three ways to trim its input tokens.
4. Decide which of its workloads could use a batch API.

## Common mistakes

- Switching models with no eval run, then finding out from users.
- Looking at the overall pass rate while one tag collapses.
- Cascades that escalate almost everything.
- Cutting retrieved context that the answers depended on.
- Using batch APIs for work someone is waiting for.

## Key terms

- **Routing**: sending each request to a chosen model by rules or a classifier.
- **Cascade**: trying a cheap model first and escalating on failure or low confidence.
- **Prompt trimming**: reducing the tokens sent with each request.
- **Batch API**: asynchronous bulk processing at a lower price, with delayed results.
- **Escalation rate**: the share of cascade requests that need the larger model.
'''
lines = [
 ("t1","title","Finance asks you to halve the model bill. The fastest way is to switch everything to the smallest model and cut the prompt in half. A week later, support tickets double."),
 ("t2","title","Cost work is only finished when you've shown quality holds. Here are the main levers, and how to prove each one is safe."),
 ("m1","levers","The biggest lever is usually the model itself. Prices per token can differ hugely between small and large models from the same provider."),
 ("m2","levers","Many requests, such as short FAQ answers, classification or extraction, don't need the largest model. Run your eval set against a smaller one, per tag, and use the large model only where evals show it's needed."),
 ("m3","levers","The other levers are routing, trimming tokens, caching and batching. We'll take them in turn."),
 ("r1","routing","Routing means rules or a small classifier send each request to the cheapest model likely to succeed. In the helpdesk, the router looks at the question's length and topic."),
 ("r2","routing","Short questions about export, passwords or offline use go to the half billion parameter model. Everything else goes to the one and a half billion model.", {"say":"Short questions about export, passwords or offline use go to the half billion parameter model. Everything else goes to the one and a half billion model."}),
 ("r3","routing","The router can misjudge, so evaluate it as its own component, with eval cases for the questions it should and shouldn't send to the small model."),
 ("r4","routing","The rule is deliberately simple. A small classifier can do better later, but a rule you can read is easy to test and explain."),
 ("c1","cascade","A cascade works the other way round. It tries the small model first, checks the answer, and escalates to the large model only when the check fails or confidence is low."),
 ("c2","cascade","Escalated requests pay twice and wait longer, so track the escalation rate. If most requests escalate, the cascade costs more than calling the large model directly."),
 ("c3","cascade","Good checks are cheap ones: is the JSON valid, does the answer cite a source, did the model say it doesn't know."),
 ("k1","trim","Next, trim tokens, because every token you add is paid on every request. Shorten the system prompt, and test each removal with evals."),
 ("k2","trim","Send fewer and smaller retrieved chunks; three good ones often beat eight mediocre ones. Summarise older chat history instead of resending it all."),
 ("k3","trim","And limit output with max tokens and an instruction to be concise, since output tokens are the expensive ones. Caching helps too: prompt caching for stable prefixes, response caching for repeated questions."),
 ("b1","trim","For work that can wait, such as nightly summaries or offline evals, use a provider's batch API. Major providers often price it at around half the normal rate; check the current terms."),
 ("b2","trim","Batch suits work with no user waiting. Never put interactive chat through it, because results can take hours."),
 ("e1","results","Every saving is a change, so run the eval suite before and after. Here's what the helpdesk team recorded."),
 ("e2","results","The router cut cost per request to about seventy percent, and the pass rate stayed at eleven of twelve.", {"cap":"The router cut cost per request to about 70%, and the pass rate stayed at 11 of 12."}),
 ("e3","results","Cutting retrieved chunks from four to two saved more, but the pass rate fell to nine of twelve, losing two sharing questions. So they kept the router and reverted the chunk change.", {"cap":"Cutting retrieved chunks from 4 to 2 saved more, but the pass rate fell to 9 of 12, losing two sharing questions. So they kept the router and reverted the chunk change."}),
 ("e4","results","After release, watch the online quality score too, and compare per tag, not just overall. These numbers are illustrative; yours come from your own runs."),
 ("q1","quiz","Quick question. A cascade sends ninety percent of requests on to the large model. Is it saving money?"),
 ("q2","quiz","Probably not. Most requests pay for both models and wait longer. Improve the small model's success rate or route directly instead."),
 ("x1","recap","So, right-size the model per task, and use routing or a cascade backed by evals."),
 ("x2","recap","Trim system prompts, context, history and output, use caching, and batch work that can wait."),
 ("x3","recap","Treat every saving as a release: evals before and after, per tag, and online quality afterwards."),
 ("o1","outro","Next, we'll look at budgets, quotas and cost attribution."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Spend less, and prove quality held"]},
 {"id":"levers","template":"bullets","title":"The cost levers",
  "items":["**Right-size** the model","**Route** or **cascade**","**Trim** tokens and **cache**","**Batch** what can wait"],
  "cues":[("m1","model"),("m3","routing"),("m3","trimming"),("m3","batching")]},
 {"id":"routing","template":"code","title":"A simple router","language":"python",
  "code":"FAQ_TOPICS = {\"export\", \"password\", \"offline\"}\n\ndef pick_model(question: str, topic: str) -> str:\n    if len(question.split()) <= 12 and topic in FAQ_TOPICS:\n        return \"qwen2.5:0.5b\"   # short FAQ-style question\n\n    return \"qwen2.5:1.5b\"       # everything else",
  "items":["Evaluate the **router** itself"],
  "cues":[("r1","length"),("r2","everything")]},
 {"id":"cascade","template":"diagram","title":"A cascade",
  "items":["Question -> Small model -> Check answer","Check answer -> Answer: passes","Check answer -> Large model: fails or low confidence"],
  "cues":[("c1","small"),("c1","checks"),("c1","escalates")]},
 {"id":"trim","template":"bullets","title":"Trim, cache and batch",
  "items":["Shorter **system prompt**","Fewer **chunks**, summarised **history**","**max_tokens** and concise output","**Batch API** for work that can wait"],
  "cues":[("k1","system"),("k2","chunks"),("k3","max"),("b1","batch")]},
 {"id":"results","template":"compare","title":"Measure every saving",
  "items":["Router: small model for FAQs | Fewer retrieved chunks","Cost about 70% | Cost about 55%","Pass rate 11/12 | Pass rate 9/12","Kept | Reverted"],
  "cues":[("e2","router"),("e3","cutting"),("e3","reverted")]},
 {"id":"quiz","template":"quiz","title":"A cascade escalates 90% of requests to the large model. Is it saving money?",
  "items":["Yes, small models are always cheaper","Probably not: most requests pay twice","Yes, as long as latency is unchanged","Only if the batch API is used"],"answer":"B",
  "cues":[("q2","both")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["**Right-size**; route or cascade with evals","**Trim**, **cache** and **batch**","Every saving is a **release**"],
  "cues":[("x1","right-size"),("x2","trim"),("x3","release")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: budgets, quotas and cost attribution"]},
]
s = scenes
yt = {"summary":"Cutting LLM cost is easy; cutting it without hurting answers takes evidence. This lesson covers right-sizing models, routing and cascades, trimming prompts, context, history and output, caching and batch APIs, and how to check every saving with evals per tag before and after release.",
      "hashtags":["LLMOps","FinOps"],
      "tags":["LLM cost optimisation","model routing","LLM cascade","prompt trimming","batch API","small language models","LLM evals","LLM cost","LLMOps"]}
build(KEY, notes, "Routing, cascades, trimming and batching, checked with evals", lines, scenes, yt, "llmops-cost-levers")
