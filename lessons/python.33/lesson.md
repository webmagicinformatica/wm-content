# AI in automation: costs, caching, testing and human review

A team adds an AI step to its nightly job: summarise the failed checks and suggest a fix. It works well in the demo. A month later the bill has tripled because the job retries the same log a hundred times, one summary confidently names a server that doesn't exist, and a provider outage makes the whole job fail. None of that is the model's fault. It is how the step was built. Treat the model like a talented new intern: fast and helpful, but its work is checked before it goes out.

## Good fits and poor fits

| Good fits | Poor fits |
|---|---|
| Summarising logs, incidents and long threads | Anything that must be exactly right with no check |
| Drafting messages, release notes and tickets | Calculations, counts and totals (use code) |
| Classifying tickets or alerts by type | Decisions that change production on their own |
| Extracting fields from messy text | Lookups a database or an API can answer exactly |

A useful test: if a wrong answer would be caught by a person or a later check, an AI step can save a lot of time. If it would quietly cause damage, it needs a different design.

## A safe pipeline

```text
input -> redaction -> cache check -> model -> validation -> human approval -> action
                                       |
                            fallback path when anything fails
```

- **Redaction**: remove secrets, tokens and personal data before anything leaves your systems.
- **Cache**: don't pay twice for the same question.
- **Validation**: parse the reply into a model (for example with Pydantic) and reject anything that doesn't fit.
- **Human approval**: AI suggests; a person approves anything that changes production.
- **Fallback**: when the API is down, slow or returns something invalid, the job continues on a simpler path (rules, a plain report, "needs manual triage").

## Configuration, versioning and logging

Keep the **prompt** and the **model ID** in configuration files under version control, not scattered through code. Give the prompt a version (`triage-v3`). Then a change to either is reviewed like any other change, and you can tell which version produced which output.

For every call, **log** the prompt version, model ID, input and output token counts, latency and whether validation passed. Never log secrets or the personal data you redacted.

## Controlling cost

- **Smaller models first.** Many classification and extraction jobs work well on a smaller, cheaper model; move up only when measured quality requires it.
- **Cap output** with the maximum tokens setting.
- **Cache repeated answers** yourself: the same log line and prompt version should not be sent twice.
- **Provider prompt caching**: providers can cache a long, unchanging prefix (such as instructions and examples) and charge less when it is reused; keep that part identical between calls.
- **Batch APIs** for bulk work that can wait: providers offer lower prices for jobs that complete within hours instead of seconds. Check the current pricing pages.
- **Send less**: only the relevant lines, not the whole log.

## Worked example

```python
import hashlib
from collections.abc import Callable
from typing import Literal
from pydantic import BaseModel, ValidationError

PROMPT_VERSION = "triage-v3"

class AIUnavailable(Exception):
    """Raised by ask when the provider SDK fails: a timeout, an outage, a bad key."""
cache: dict[str, "Triage"] = {}

class Triage(BaseModel):
    severity: Literal["low", "medium", "high"]
    likely_cause: str

def triage(log_text: str, ask: Callable[[str], str]) -> Triage | None:
    key = hashlib.sha256(f"{PROMPT_VERSION}:{log_text}".encode()).hexdigest()
    if key in cache:
        return cache[key]

    try:
        result = Triage.model_validate_json(ask(redact(log_text)))
    except (ValidationError, AIUnavailable) as err:
        log.warning("AI triage unavailable, using rules: %s", err)
        return None                     # the caller takes the rule-based path

    cache[key] = result
    return result
```

`ask` is any function that sends a prompt and returns the reply text: a thin wrapper around a provider SDK in production, and a fake in tests. The wrapper turns the SDK's own errors (`anthropic.APIError`, `openai.APIError`, which include their timeouts) into one `AIUnavailable`, because they are not Python's built-in `TimeoutError`. The cache key includes the prompt version, so a new prompt never reuses old answers. (Here `redact` replaces e-mail addresses and `token=...` values, and `log` is a module logger.)

## Testing

- **Unit tests** inject a fake `ask` and check the code around the model: a valid reply is parsed, a reply that isn't JSON triggers the fallback, the cache prevents a second call, redaction removes an e-mail address. No network, no key, no cost.

  ```python
  def test_invalid_reply_falls_back() -> None:
      assert triage("ERROR disk full", lambda prompt: "Sorry, I am not sure.") is None
  ```

- An **evaluation set** checks the model itself: a few dozen real, redacted examples with the expected result (`("ERROR web-01 disk 97% full", "high")`). Run it whenever you change the prompt or the model, and compare the score with the last run before you switch.

## Same input, different output

Models are not deterministic: the same input can give a different answer on another run. Some models let you reduce randomness with a temperature setting, and some newer models don't accept that setting at all, so don't build on it. Design for variation instead: validate every reply, test with an evaluation set rather than one example, and keep a person in the loop where it matters.

## Try it

1. Copy the `Triage` model and `triage` function into a file, with a simple `redact` and a module logger.
2. Write three pytest tests with fake `ask` functions: a valid reply, a non-JSON reply, and a check that a second identical call doesn't call `ask` again.
3. Write a five-line evaluation set of log lines and expected severities, and a loop that prints the score using your fake.
4. Clean up: nothing was created outside your project folder.

## Common mistakes

- Letting the AI step change production with no human approval.
- No fallback, so a provider outage stops the whole job.
- Prompts and model IDs hard-coded, with no record of which version produced an output.
- Paying again and again for identical requests.
- Changing the prompt or model without re-running an evaluation set.

## Key terms

- **Redaction**: removing secrets and personal data before sending text out.
- **Prompt version**: a label that identifies exactly which prompt produced an output.
- **Prompt caching**: a provider feature that charges less for a reused, identical prompt prefix.
- **Batch API**: a cheaper way to send many requests that can be answered later.
- **Evaluation set**: real examples with expected results, used to measure a prompt or model.
- **Fallback**: the simpler path the job takes when the AI step fails.
- **Human in the loop**: a person who reviews or approves the AI's suggestion before it acts.
