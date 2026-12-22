# Troubleshooting agents: drift, slow tools, reasoning loops and failures

A user reports that the support-desk agent took forty seconds to reply, and that its answer was different from the one a colleague got last week. Nothing in your code changed. Where do you start?

An agent is harder to debug than an ordinary service. One request can include several model calls and tool calls, and the model decides the path at run time. The good news is that most problems fall into four groups, and each group leaves a recognisable pattern in your traces or your evaluation scores. If you learn to read those patterns, you can move from symptom to fix quickly.

## Four symptoms and the pattern that reveals each

| Symptom | What the user sees | What the trace or evaluation shows | First fix |
|---|---|---|---|
| Drift | The same question gets a different answer over time | Single traces look normal; evaluation scores fall after a change | Pin versions and re-evaluate |
| Slow tool | A long wait before the reply | One long tool span in the waterfall | Timeouts, caching, parallel calls |
| Reasoning loop | A very slow reply, or no useful reply | The same tool span repeated, often with the same arguments, and a rising token count | Step limits and clear tool errors |
| System failure | An error or a fallback message | Error spans: a 429 for quota, timeouts, failed calls to a dependency | Retries with backoff, then stop |

## Drift

Drift means the agent's answers change while your code does not. Three things usually cause it:

- **Data changes**: documents in your retrieval index are added, edited or removed.
- **Prompt changes**: someone edits a system instruction or a tool description.
- **Model version changes**: a model name that works like an alias starts pointing at a newer model, or an old version is retired.

A single trace rarely shows drift, because each run looks healthy. You find it by comparing evaluation scores before and after a change, and by checking the model name recorded on model-call spans and in your logs. The fix is discipline: pin an explicit model version rather than a name that moves (check the current model names in the documentation), keep prompts and tool descriptions in version control, and re-run your evalset after every change to data, prompts or models.

## Slow tools (tool-invocation latency)

Open the slow request in Trace Explorer and read the waterfall. A slow tool shows up as one tool span much wider than the model calls around it. Sometimes the problem is many short tool spans running one after another when they could run together.

- Add a **timeout** to every external call, so one slow dependency cannot hold the whole reply.
- **Cache** results that rarely change, such as product lists or policy text.
- Run **independent calls in parallel**, for example with a ParallelAgent, instead of one after another.

## Reasoning loops

A reasoning loop is when the agent calls the same tool again and again without making progress. In a trace you see the same tool span repeated, often with identical arguments, while the token count keeps climbing. The usual causes are a vague tool error ("failed") that gives the model nothing to act on, or a tool description that does not say when to use the tool.

There are two layers of defence:

- **Step limits** as a safety net. In ADK, a run configuration can cap the number of model calls in one run, and a LoopAgent takes a maximum number of iterations. Check the current ADK documentation for the exact setting names.
- **Clear tool errors** as the real fix: say what went wrong and what to do next ("No such ticket. Ask the user to check the id.").

```python
from google.adk.agents.run_config import RunConfig

# Cap the number of model calls in one run; pass this to the runner
run_config = RunConfig(max_llm_calls=25)
```

## System failures

System failures come from outside the agent's reasoning: quota limits (a 429 or resource exhausted error), timeouts and outages in services the agent depends on. They appear as error spans in the trace and as error entries in Cloud Logging.

Separate two kinds of error:

- **Transient errors**, such as quota limits, timeouts and brief outages, often succeed on a later attempt. Retry them with **exponential backoff**: wait longer after each attempt, add a little random **jitter** so many clients do not retry at the same moment, and give up after a few tries.
- **Permanent errors**, such as a missing record, bad arguments or a permission denied, fail the same way every time. Do not retry them. Return a clear error so the model can ask the user or choose another path.

## A troubleshooting order

Follow the same order every time:

1. **Reproduce**: run the exact input with the same model version and data.
2. **Trace**: open the request in Trace Explorer and read the waterfall.
3. **Isolate**: run the slow tool on its own, or replay the turn with one change at a time.
4. **Fix**: apply the fix that matches the pattern.
5. **Add a test**: turn the failing input into a new case in your evalset, so the problem cannot quietly come back.

## Worked example: a tool that fails well

This ticket lookup tool has a five second timeout, retries transient errors with backoff and jitter, returns a permanent error at once, and stops after three attempts with an instruction that prevents a loop.

```python
import random, time
import requests

def get_ticket_status(ticket_id: str) -> dict:
    """Return the status of a support ticket, for example T-1001."""
    url = f"https://tickets.example.com/api/tickets/{ticket_id}"
    for attempt in range(3):
        try:
            resp = requests.get(url, timeout=5)
        except (requests.Timeout, requests.ConnectionError):
            time.sleep(2 ** attempt + random.random())
            continue
        if resp.status_code == 404:
            return {"status": "error", "message": "No such ticket. Ask the user to check the id."}
        if resp.ok:
            return {"status": "ok", "ticket": resp.json()}
        if resp.status_code != 429 and resp.status_code < 500:
            return {"status": "error", "message": f"Request refused ({resp.status_code}). Do not retry."}
        time.sleep(2 ** attempt + random.random())
    return {"status": "error", "message": "Ticket system unavailable. Tell the user. Do not retry."}
```

Only transient failures are retried: a timeout, a 429 or a 5xx response waits with backoff and tries again. Other 4xx responses, such as a permission denied, are permanent, so they return at once.

## Try it

Use any ADK agent with a function tool, such as the support-desk agent. The only cost is a few small model calls.

1. In Cloud Shell, open your agent folder and activate its virtual environment.
2. Edit `get_ticket_status` so it always returns `{"status": "error", "message": "failed"}`.
3. Run `adk web`, open the web preview on port 8000 and ask: `What is the status of ticket T-1001?`
4. Open the events panel and count the calls to `get_ticket_status`. Note what the agent tells the user.
5. Change the message to `Ticket system unavailable. Tell the user to try later. Do not retry.`, start a new session, ask again and compare the number of calls.
6. Clean up: restore the original function and stop `adk web` with Ctrl+C.

## Exam tips

- Map the pattern to the cause: one long tool span means latency; the same tool span repeated with the same arguments means a reasoning loop.
- Answers that change after a model update point to drift: pin the version and re-run the evalset, rather than only rewriting the prompt.
- Retry only transient errors (quota, timeouts, brief outages), with exponential backoff and a cap on attempts.
- A step limit is a safety net; the lasting fix for a loop is a clear tool error or a better tool description.
- A complete fix ends with a new test case built from the failing input.

## Key terms

- **Drift**: a change in an agent's answers over time caused by changes in data, prompts or model versions.
- **Span**: one timed step inside a trace, such as a model call or a tool call.
- **Reasoning loop**: repeated tool or model calls that make no progress.
- **Step limit**: a cap on model calls or loop iterations in one run.
- **Exponential backoff**: waiting longer after each failed attempt before retrying.
- **Jitter**: a small random delay added to backoff so clients do not retry together.
- **Transient error**: an error that may succeed on a later attempt.
