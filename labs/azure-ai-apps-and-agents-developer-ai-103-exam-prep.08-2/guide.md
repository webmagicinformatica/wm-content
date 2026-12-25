# Lab: Tune prompts and parameters, add a self-critique loop and route with rules before the model

**Goal:** improve answers without changing the model: compare a weak and a structured prompt, adjust reasoning effort, verbosity and output length and measure the token cost, add a draft–critique–revise loop, and put a cheap rules engine in front of the model so simple requests never reach it.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell. About 35 minutes. Around 30 short requests cost a few US cents at most.

**Before you start:** have the `~/ai103` virtual environment with `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` exported (a gpt-5 family or other reasoning model, as in the first lab). Run `source ~/ai103/bin/activate && mkdir -p ~/tune && cd ~/tune`.

## 1. A shared helper

```bash
cat > llm.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

_client = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()).get_openai_client()

def ask(instructions, text, effort="low", verbosity="medium", max_tokens=1500):
    r = _client.responses.create(
        model=os.environ["MODEL_DEPLOYMENT"], instructions=instructions, input=text,
        reasoning={"effort": effort}, text={"verbosity": verbosity}, max_output_tokens=max_tokens)
    u = r.usage
    reasoning = getattr(u.output_tokens_details, "reasoning_tokens", 0) if u.output_tokens_details else 0
    return r.output_text, f"in {u.input_tokens}, out {u.output_tokens} (reasoning {reasoning})"
PY
```

Reasoning models such as the gpt-5 family don't accept `temperature` or `top_p`. Their main controls are `reasoning.effort` (how much the model thinks before answering), `text.verbosity` (how long the visible answer is) and `max_output_tokens` (a hard cap that includes reasoning tokens).

## 2. Weak prompt versus structured prompt

```bash
cat > prompts.py <<'PY'
from llm import ask

EMAIL = ("My E-Ride 2 battery stopped charging after two months. I bought it on 3 October, order A1001. "
         "I need it for commuting and I'm pretty annoyed. What can you do?")

WEAK = "Reply to the customer."
STRUCTURED = """You are a support agent for a bike shop.
Policy: batteries have a 2-year warranty; we replace a faulty battery after a free check at any store.
Rules:
- Start by acknowledging the problem in one sentence.
- Give the next step as a numbered list of at most 3 items.
- Mention the order number. Never promise a refund.
- At most 90 words.
Example of the style: "Sorry your lights failed so soon. 1. Bring the bike to any store... (order A0999)"
"""
if __name__ == "__main__":
    for name, instructions in [("weak", WEAK), ("structured", STRUCTURED)]:
        text, usage = ask(instructions, EMAIL)
        print(f"--- {name} [{usage}]\n{text}\n")
PY
python prompts.py
```

Expected: the weak prompt gives a generic, longer reply that may promise things the shop doesn't offer; the structured one follows the policy, the list format, the order number and the word limit. The structured prompt uses the patterns from the lessons: a role, grounding facts, explicit rules and a one-shot example.

## 3. Change the parameters and measure

```bash
cat > params.py <<'PY'
from llm import ask
from prompts import STRUCTURED, EMAIL

for effort, verbosity in [("low", "low"), ("low", "high"), ("high", "medium")]:
    text, usage = ask(STRUCTURED, EMAIL, effort=effort, verbosity=verbosity)
    print(f"--- effort={effort} verbosity={verbosity} [{usage}] words={len(text.split())}")
text, usage = ask(STRUCTURED, EMAIL, max_tokens=60)
print(f"--- max_output_tokens=60 [{usage}]\n{text!r}")
PY
python params.py
```

Expected: `verbosity=high` gives more words than `low`; `effort=high` uses many more reasoning tokens for a small gain on an easy task; a cap of 60 tokens can leave the answer empty or cut off, because reasoning tokens count towards it. Note the cheapest setting that still gives a good answer: that's the one to use.

## 4. Add a self-critique loop

Ask for a draft, have the model critique it against the rules, and revise only if the critique finds a problem:

```bash
cat > critique.py <<'PY'
import json
from llm import ask
from prompts import STRUCTURED, EMAIL

draft, _ = ask("You are a support agent for a bike shop. Reply to the customer.", EMAIL)
print("--- draft\n", draft)
critique, _ = ask(
    "You are a strict reviewer. Check the reply against these rules and policy, then output JSON only: "
    '{"pass": true|false, "problems": ["..."]}.\n' + STRUCTURED,
    f"Customer email:\n{EMAIL}\n\nReply to review:\n{draft}")
print("--- critique\n", critique)
result = json.loads(critique)
if not result["pass"]:
    final, _ = ask(STRUCTURED, f"Customer email:\n{EMAIL}\n\nRewrite this reply to fix these problems: "
                   f"{result['problems']}\n\nReply:\n{draft}")
    print("--- revised\n", final)
PY
python critique.py
```

Expected: the critique lists concrete problems in the draft (for example, no numbered steps, no order number, too long, or a refund promise) and the revised reply fixes them. Reflection costs extra calls, so use it where quality matters more than latency, and log the critique so you can see what it catches. If `json.loads` fails, the reviewer added text around the JSON: tighten its instruction or use a strict JSON schema as in the text analysis lab.

## 5. Put rules in front of the model

Many requests don't need a model at all. A rules engine answers them instantly and for free, and sends the rest to the model:

```bash
cat > router.py <<'PY'
import re
from llm import ask
from prompts import STRUCTURED

RULES = [
    (re.compile(r"\bopening hours?\b|\bwhen are you open\b", re.I), "We're open 9:00 to 18:00, Monday to Saturday."),
    (re.compile(r"\bwhere is order (A\d{4})\b", re.I), None),  # handled by an order lookup, not the model
]
ORDERS = {"A1001": "delivered on Monday", "A1002": "out for delivery today"}

def handle(message):
    for pattern, answer in RULES:
        m = pattern.search(message)
        if m and answer:
            return "rules", answer
        if m:
            return "lookup", f"Order {m.group(1).upper()} is {ORDERS.get(m.group(1).upper(), 'not found')}."
    text, usage = ask(STRUCTURED, message)
    return f"model [{usage}]", text

for msg in ["What are your opening hours?", "Where is order A1002?",
            "My brakes squeak since the last service, order A1001. Is that covered?"]:
    route, answer = handle(msg)
    print(f"{route}: {msg}\n  {answer}\n")
PY
python router.py
```

Expected: the first two messages are answered by `rules` and `lookup` with no tokens used; only the third goes to the model. In production, the same pattern lets a small model or a classifier pick the route, and sends only hard cases to a large model.

## Check your work

- You have token counts for the weak and structured prompts and for three parameter settings, and you picked the cheapest good setting.
- `critique.py` printed a critique with at least one problem and a revised reply that fixes it.
- `router.py` answered two messages without the model.

## Clean up

Nothing to delete: the lab used your existing chat deployment. Keep `~/tune` if you want the scripts.

## Troubleshooting

- **`Unsupported parameter: 'reasoning.effort'` or `'text.verbosity'`:** your deployment isn't a reasoning model. Remove those two arguments from `llm.py` and try `temperature` (0 and 1) instead.
- **The answer is empty with `max_output_tokens=60`:** that's the point of the test: reasoning used the whole budget. Raise the cap.
- **`json.decoder.JSONDecodeError` in `critique.py`:** run it again, or ask the reviewer for JSON with no other text in its instructions.
