# Optimising agents for performance, reliability and cost

Your support-desk agent passes its evalset. Then the first bill arrives, and users say a simple ticket question can take many seconds to answer. Optimising means cutting latency and cost, and raising reliability, without making the answers worse. On the exam, these questions usually give you a symptom and ask which change fixes it with the least risk.

## Find the problem before you fix it

Start with evidence, not guesses. Two sources tell you most of what you need.

- **Traces** in Cloud Trace show every model call and tool call in one request, with the time each one took. A latency bottleneck is the longest span.
- **Evaluations** show quality problems across many cases. A failing tool trajectory points to a **logic error**: the wrong tool, the wrong arguments, or the same tool called again and again. A low groundedness score points to a **hallucination**, an answer that the retrieved sources do not support.

Read them together. A hallucination often lines up with a trace where the retrieval step returned nothing relevant, so the model filled the gap. The fix then belongs in retrieval or in the instruction ("if the sources don't answer it, say so"), not in a bigger model.

Rank what you find by cost and latency per request, and fix the biggest item first.

## Right-size the model per step

Many agents use one large model for every step, even steps that only sort a ticket into a category.

- Keep a strong model for planning and hard reasoning.
- Use a smaller, faster tier (for example a Flash model) for routing, classifying and extracting fields.
- In the Agent Development Kit (ADK), each agent sets its own `model`, so a classifier sub-agent in a workflow can use a different model from the coordinator.

Model names change often. Check Model Garden and the current documentation for the models available to you.

## Trim the context

Every token you send costs money and time, on every call.

- Keep system instructions short and specific.
- Summarise or drop old conversation turns that no longer matter.
- Make tools return only the fields the model needs, not the whole record.
- Retrieve the top few passages, not whole documents.

## Cache what repeats

| Cache | What it stores | Good for | Watch out for |
|---|---|---|---|
| Memorystore for Redis | Tool results you choose to cache | Repeated lookups of the same data | Stale data; set a time to live (TTL); reached through your VPC network; the instance bills while it runs |
| Context caching for Gemini | A long prompt prefix shared by many requests | Long instructions or policy documents reused across requests | Minimum size, cache lifetime and its own pricing; check the current documentation |

Memorystore for Redis is a managed Redis service. A function tool checks the cache first and only calls the slow system on a miss:

```python
import json, os, redis
cache = redis.Redis(host=os.environ["REDIS_HOST"], port=6379)

def lookup_ticket(ticket_id: str) -> dict:
    """Stand-in for a slow call to your ticket system."""
    return {"ticket_id": ticket_id, "status": "open"}

def get_ticket_status(ticket_id: str) -> dict:
    """Return the current status of a support ticket by its id."""
    key = f"ticket:{ticket_id}"
    cached = cache.get(key)
    if cached:
        return json.loads(cached)
    result = lookup_ticket(ticket_id)
    cache.set(key, json.dumps(result), ex=60)
    return result
```

`ex=60` makes the entry expire after 60 seconds. Keep the time short for data that changes often, like ticket status. On Cloud Run, the service reaches Memorystore through your VPC network; check the current documentation for the connection options.

## Concurrency, timeouts and graceful fallbacks

- **Run independent calls in parallel.** If two tool calls don't depend on each other, a `ParallelAgent` (or parallel tool calls) means you wait for the slowest one, not both.
- **Put a timeout on every tool.** A tool that hangs holds the whole request.
- **Fall back gracefully.** Return a clear error the model can act on, serve a cached answer, or offer a hand-off to a person.
- **Minimum instances on Cloud Run** avoid cold starts, but you pay for those instances while they wait. It is a cost decision.

```python
import requests

def get_order_status(order_id: str) -> dict:
    """Return the shipping status of an order."""
    try:
        resp = requests.get(f"https://orders.example.com/v1/orders/{order_id}", timeout=3)
        resp.raise_for_status()
        return {"status": "ok", "order": resp.json()}
    except requests.Timeout:
        return {"status": "error", "message": "The order system is slow. Ask the user to try again in a few minutes."}
    except requests.RequestException:
        return {"status": "error", "message": "The order system is unavailable. Offer to create a follow-up ticket."}
```

The three-second timeout is illustrative. Pick a value from what your traces show.

## Measure every change against the evalset

A cheaper, faster agent is only better if quality holds.

1. Record a baseline: evalset scores, plus latency and cost per request from your metrics.
2. Make one change at a time.
3. Run the same evalset again and compare.
4. Keep the change only if the scores hold. Otherwise revert it.

One change at a time tells you which change caused any drop.

## Worked example

The support-desk triage agent uses one large model everywhere, sends full ticket records to the model, and looks up the same tickets repeatedly. The trace shows the two classifier steps and the repeated ticket lookups take most of the time. Three changes follow, each checked against the evalset:

| Before | After |
|---|---|
| One large model everywhere | Small model for the classifiers |
| Full records in context | Only the fields needed |
| Every lookup hits the ticket system | Repeat lookups served from cache |
| Evalset run | Same evalset run, scores held |

## Try it

1. In Cloud Shell, open your ADK agent folder and record a baseline: `adk eval ./support_agent ./support_agent/support_desk.evalset.json` (use your own folder and evalset file names). Note which cases pass.
2. If you deployed the agent, open Trace Explorer, pick a recent request and write down the slowest span.
3. Make one change: shorten the instruction, or make the ticket tool return only the status field.
4. Run the same `adk eval` command again and compare the results with your baseline.
5. Clean up: if any case now fails, undo your edit. Nothing was created in your project.

## Exam tips

- Read the symptom first: slow span points to latency work, failed trajectory to a logic error, low groundedness to retrieval or instructions.
- A bigger model is rarely the answer to cost or latency questions; right-sizing per step usually is.
- Memorystore for Redis caches tool results; context caching reuses a long shared prompt prefix. Don't mix them up.
- Any optimisation answer that skips re-running the evaluation is weaker than one that measures against the evalset.
- Minimum instances trade cost for fewer cold starts.

## Key terms

- **Latency bottleneck**: the step that takes the most time in a request, seen as the longest span in a trace.
- **Right-sizing**: choosing the smallest model that still meets quality for a given step.
- **Memorystore for Redis**: Google Cloud's managed Redis service, used here to cache tool results.
- **Context caching**: reusing a long, shared prompt prefix across Gemini requests.
- **TTL (time to live)**: how long a cached entry stays valid.
- **Graceful fallback**: a planned, useful response when a call fails or times out.
- **Baseline**: the scores and metrics you record before a change, to compare against.
