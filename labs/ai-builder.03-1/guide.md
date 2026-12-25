# Lab: A system prompt spec, versioned templates and a three-step chain

**Goal.** Treat the Copilot's prompts as code. You move its instructions into `prompts/answer_v1.md` as a specification (Role, Scope, Rules, Format, Examples), load it with a small template loader, log the prompt version with every call, compare a second version on ten sample questions, and build a three-step chain for customer emails (classify, extract, draft) with gates in code that stop it with a clear message.

**Where and cost.** Your `ai-builder-lab` Codespace, with Ollama running inside it. No API key or paid service. Time: about 35 minutes, including a few minutes of model calls.

**Before you start.** Continue in your `ai-builder-lab` Codespace:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
```

## 1. Write the system prompt as a specification

1. Create the folder `prompts` and the file `prompts/answer_v1.md`:

```markdown
## Role
You are the TrailMart Support Copilot. TrailMart is an online shop in India that sells outdoor gear.
You answer customers. Many of them read English as a second language.

## Scope
- Answer questions about orders, delivery, returns, warranty, sizing, payments, accounts and product care.
- If the question is about anything else, say politely that you can only help with TrailMart orders and products.
- If the customer reports an injury or a safety problem, or is very upset, say that a support agent will contact them, and stop.

## Rules (most important first)
1. Use only the facts inside <help_pages> for policy, prices and time limits. Never invent a policy, price, date or order detail.
2. After each fact you use, cite the passage id in square brackets, for example [returns#1].
3. If <help_pages> does not contain the answer, say "I don't know" and suggest writing to support@example.com.
4. Be polite and calm, even when the customer is not.

## Format
- Answer in at most 4 sentences, in plain English.
- Short sentences, because many customers read English as a second language.

## Examples
Customer: Can I send back a tent I bought last week?
Assistant: Yes. You can return a tent within 30 days of delivery if it is unused and in its original packaging [returns#1].

Customer: What is the best trek near Manali?
Assistant: I can only help with TrailMart orders and products, so I don't know. For anything else about your order, write to support@example.com.

<help_pages>
{{help_pages}}
</help_pages>
```

Read it as a specification. **Role** says who the assistant is and who it serves. **Scope** says what it handles, what it refuses and when it hands over. **Rules** are numbered in priority order. **Format** is testable (count the sentences). **Examples** include a tricky out-of-scope question. The help pages go inside `<help_pages>` tags at the end, separated from the instructions, and `{{help_pages}}` is a template variable.

2. Create `copilot/prompts.py`, the loader. It refuses to send a prompt with a missing variable:

```python
"""Prompts live in prompts/<name>.md as templates with {{variables}}. The file name is the version."""

import re
from pathlib import Path

from copilot.settings import settings

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
PROMPT_VERSION = settings.PROMPT_VERSION  # the default answer prompt, logged with every call
_VAR = re.compile(r"\{\{\s*(\w+)\s*\}\}")


class PromptError(Exception):
    pass


def load_prompt(name: str, **variables) -> str:
    """Read prompts/<name>.md and fill every {{variable}}. A missing variable is an error, never a blank."""
    path = PROMPTS_DIR / f"{name}.md"
    if not path.exists():
        raise PromptError(f"no prompt file {path}")
    text = path.read_text(encoding="utf-8")
    missing = sorted({m.group(1) for m in _VAR.finditer(text)} - variables.keys())
    if missing:
        raise PromptError(f"prompt {name} needs variables: {', '.join(missing)}")
    return _VAR.sub(lambda m: str(variables[m.group(1)]), text)
```

3. Replace `copilot/ask.py`. It now builds the system prompt from the file named by `PROMPT_VERSION`, fills `help_pages` with three starter passages (the help-centre search replaces them later), and passes the version to `chat()`, which already writes `prompt_version` to `usage.jsonl`:

```python
"""Ask the Copilot one question from the command line:  uv run python -m copilot.ask "How do I return a tent?"

The system prompt comes from prompts/<PROMPT_VERSION>.md. Until the help-centre search exists,
it is filled with a few starter passages."""

import sys

from copilot.llm import ChatResult, LLMError, chat
from copilot.prompts import load_prompt
from copilot.settings import settings
from copilot.usage import BudgetExceeded

STARTER_PAGES = """\
[returns#1] Returns: you can return an item within 30 days of delivery if it is unused and in its original packaging.
[delivery#1] Delivery: standard delivery takes 3 to 5 working days. Express delivery takes 1 to 2 working days in metro cities.
[faq#1] Contact: write to support@example.com."""


def ask(question: str, *, prompt_version: str | None = None, user: str = "local") -> ChatResult:
    version = prompt_version or settings.PROMPT_VERSION
    system = load_prompt(version, help_pages=STARTER_PAGES)
    return chat([{"role": "system", "content": system}, {"role": "user", "content": question}],
                prompt_version=version, user=user)


def main() -> int:
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        print('Usage: uv run python -m copilot.ask "your question"')
        return 2
    try:
        result = ask(question)
    except BudgetExceeded as e:
        print(f"Refused: {e}")
        return 1
    except LLMError as e:
        print(f"Error: {e}")
        return 1
    print(result.text)
    source = "cache" if result.cached else f"{result.latency_ms:.0f} ms"
    print(f"\n[{settings.PROMPT_VERSION} | answered_by {result.answered_by} | "
          f"{result.input_tokens} in, {result.output_tokens} out | {source}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

4. Try it:

```bash
uv run python -m copilot.ask "Can I return a tent I used once?"
tail -1 usage.jsonl
```

The answer says the tent must be unused and usually cites `[returns#1]`. The footer starts with `[answer_v1 | ...` and the last log line has `"prompt_version": "answer_v1"`.

## 2. A second version, compared on ten questions

1. Create `prompts/answer_v2.md` by copying version 1:

```bash
cp prompts/answer_v1.md prompts/answer_v2.md
```

2. In `prompts/answer_v2.md`, rewrite one rule in the **Format** section. Replace the line

```markdown
- Answer in at most 4 sentences, in plain English.
```

with

```markdown
- Start with the direct answer: yes, no, or the next step the customer should take. Then explain in at most 3 more sentences.
```

The complete file is now:

```markdown
## Role
You are the TrailMart Support Copilot. TrailMart is an online shop in India that sells outdoor gear.
You answer customers. Many of them read English as a second language.

## Scope
- Answer questions about orders, delivery, returns, warranty, sizing, payments, accounts and product care.
- If the question is about anything else, say politely that you can only help with TrailMart orders and products.
- If the customer reports an injury or a safety problem, or is very upset, say that a support agent will contact them, and stop.

## Rules (most important first)
1. Use only the facts inside <help_pages> for policy, prices and time limits. Never invent a policy, price, date or order detail.
2. After each fact you use, cite the passage id in square brackets, for example [returns#1].
3. If <help_pages> does not contain the answer, say "I don't know" and suggest writing to support@example.com.
4. Be polite and calm, even when the customer is not.

## Format
- Start with the direct answer: yes, no, or the next step the customer should take. Then explain in at most 3 more sentences.
- Short sentences, because many customers read English as a second language.

## Examples
Customer: Can I send back a tent I bought last week?
Assistant: Yes. You can return a tent within 30 days of delivery if it is unused and in its original packaging [returns#1].

Customer: What is the best trek near Manali?
Assistant: I can only help with TrailMart orders and products, so I don't know. For anything else about your order, write to support@example.com.

<help_pages>
{{help_pages}}
</help_pages>
```

3. Check that exactly one line differs:

```bash
diff prompts/answer_v1.md prompts/answer_v2.md
```

4. Create `scripts/compare_prompts.py`. It asks the same ten questions with both versions and counts simple, checkable properties: at most 4 sentences, a citation, a direct yes or no at the start, and "I don't know":

```python
"""Run the ten sample questions on two prompt versions and compare simple checks.

    uv run python -m scripts.compare_prompts answer_v1 answer_v2
"""

import re
import sys

from copilot.ask import ask

QUESTIONS = [
    "Can I return a tent I bought two weeks ago? I haven't used it.",
    "How long does standard delivery take?",
    "Is express delivery available in Chennai?",
    "I used my tent once on a trek. Can I still return it?",
    "How do I contact support?",
    "Do you sell kayaks?",
    "My parcel is late and I'm really angry. What are you going to do?",
    "Can I return boots after 45 days?",
    "What is the best trek near Manali?",
    "Will I get my money back if I return something?",
]


def checks(text: str) -> dict:
    sentences = [s for s in re.split(r"(?<=[.?])\s+", text.strip()) if s]
    return {
        "sentences": len(sentences),
        "cites": bool(re.search(r"\[[a-z-]+#\d+\]", text)),
        "direct": bool(re.match(r"(yes|no)\b", text.strip(), re.I)),
        "dont_know": "don't know" in text.lower(),
    }


def main() -> int:
    versions = sys.argv[1:] or ["answer_v1", "answer_v2"]
    totals = {v: {"sentences<=4": 0, "cites": 0, "direct": 0, "dont_know": 0} for v in versions}
    for i, q in enumerate(QUESTIONS, start=1):
        print(f"\nQ{i}: {q}")
        for v in versions:
            r = ask(q, prompt_version=v)
            c = checks(r.text)
            totals[v]["sentences<=4"] += c["sentences"] <= 4
            for k in ("cites", "direct", "dont_know"):
                totals[v][k] += c[k]
            print(f"  [{v}] {r.text.strip()[:220]}")
    print("\nSummary (out of 10):")
    for v, t in totals.items():
        print(f"  {v}: " + ", ".join(f"{k} {n}" for k, n in t.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

5. Run it (20 model calls, a few minutes on the Codespace CPU):

```bash
uv run python -m scripts.compare_prompts answer_v1 answer_v2
```

You see each question with both answers, then a summary such as:

```text
Summary (out of 10):
  answer_v1: sentences<=4 10, cites 4, direct 5, dont_know 1
  answer_v2: sentences<=4 10, cites 3, direct 6, dont_know 1
```

Your numbers will differ. Running the script again returns the same answers from the response cache; to get fresh samples, run `CACHE_TTL_S=0 uv run python -m scripts.compare_prompts answer_v1 answer_v2` (or delete the `cache/` folder). Look at what changed: the rewritten rule made more answers start with yes or no, and it can also lower the citation count, although the citation rule wasn't touched. That is the point of comparing versions on the same questions: one small edit can affect an unrelated behaviour. Also notice answers that state facts not in the starter passages (for example, that TrailMart sells kayaks): the help-centre search will fix that grounding gap.

6. Every call is in the log with its version. Count them:

```bash
grep -c '"prompt_version": "answer_v2"' usage.jsonl
```

To make a version the default, set `PROMPT_VERSION=answer_v2` in `.env`; to roll back, set it back. Keep `answer_v1` as the default for now.

## 3. A three-step chain for customer emails

The chain has three steps, each with one job: **classify** (the `triage()` function you already have, structured), **extract** order details (structured, checked in code), and **draft** a reply. Between them, **gates** in plain code stop the chain with a clear message.

1. Replace `copilot/schemas.py` with this version, which adds `OrderDetails` at the end:

```python
"""Structured outputs: the shapes we ask the model to fill, as Pydantic models."""

import re
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator

ORDER_ID = re.compile(r"^TM-\d{5}$")


class Category(str, Enum):
    returns = "returns"
    delivery = "delivery"
    product = "product"
    account = "account"
    other = "other"


class Priority(str, Enum):
    low = "low"
    normal = "normal"
    high = "high"


class TicketTriage(BaseModel):
    # Strict structured output needs every field required and no extra properties.
    # "Unknown" is therefore a required field that may be null (str | None, no default), not an optional one.
    model_config = ConfigDict(extra="forbid")  # adds "additionalProperties": false to the schema

    category: Category = Field(description="The main topic of the customer's message")
    priority: Priority = Field(description="high if the customer is blocked or upset, low for general questions")
    order_id: str | None = Field(
        description="The order id exactly as written by the customer, like TM-12345. null if there is none.",
    )
    summary: str = Field(description="One sentence of at most 25 words")

    # A business check in code: it is not part of the JSON Schema sent to the model.
    @field_validator("order_id")
    @classmethod
    def order_id_format(cls, v: str | None) -> str | None:
        if v is not None and not ORDER_ID.match(v):
            raise ValueError(f"order_id {v!r} must be TM- followed by exactly 5 digits, or null if the message has none")
        return v


def response_format(model_cls: type[BaseModel], name: str | None = None) -> dict:
    """The OpenAI-compatible response_format that constrains output to this model's JSON Schema.
    strict: providers that support it (OpenAI, for example) then guarantee the shape; Ollama enforces it anyway."""
    return {
        "type": "json_schema",
        "json_schema": {"name": name or model_cls.__name__, "strict": True, "schema": model_cls.model_json_schema()},
    }


class OrderDetails(BaseModel):
    model_config = ConfigDict(extra="forbid")

    order_id: str | None = Field(description="The order id exactly as written in the email, like TM-12345, or null")
    item: str | None = Field(description="The product the email is about, or null if not named")
    problem: str = Field(description="The customer's problem in one short sentence")
```

2. Create the two step prompts. `prompts/extract_v1.md`:

```markdown
## Task
Read the customer email in the user message and extract the order details as JSON.

## Rules
1. Copy the order id exactly as the customer wrote it. If there is no order id, use null. Never invent one.
2. The item is the product the email is about, in a few words, or null.
3. The problem is one short sentence in your own words.
```

and `prompts/draft_v1.md`. The ticket fields come from the earlier steps, already validated; the customer's own email goes in the user message, never into these instructions:

```markdown
## Role
You write reply drafts for TrailMart support agents. TrailMart is an online outdoor-gear shop in India.

## Rules
1. Use only the facts inside <help_pages> and <ticket> below. Never promise anything the help pages don't say.
2. The order id in <ticket> is already known: mention it if there is one, never ask for it, and never mention any other order id.
3. At most 5 short sentences. Polite and calm. Sign off as "TrailMart Support".

<help_pages>
{{help_pages}}
</help_pages>

<ticket>
category: {{category}}
order_id: {{order_id}}
item: {{item}}
problem: {{problem}}
</ticket>
```

3. Create `copilot/chain.py`:

```python
"""A three-step chain for customer emails: classify -> extract -> draft, with gates in code between the steps.

    uv run python -m copilot.chain "email text"      (or no argument: the sample emails)
Each step's input, output and gate result is written to traces/chain-<run_id>.jsonl.
"""

import json
import logging
import re
import sys
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

from copilot.ask import STARTER_PAGES
from copilot.llm import chat
from copilot.prompts import load_prompt
from copilot.schemas import ORDER_ID, OrderDetails, TicketTriage, response_format
from copilot.triage import triage

TRACES = Path("traces")
HANDLED = {"returns", "delivery", "product"}
MAX_DRAFT_WORDS = 120

SAMPLE_EMAILS = [
    "Hi, I'd like to return the tent from order TM-48213. It is unused and still in the box.",
    "Hello, my parcel TM-50117 hasn't arrived and it has been a week. Where is it?",
    "Hello, the stove I ordered last week (TM-4821) doesn't light. Can I get a replacement?",
    "I can't log in to my account, the password reset email never arrives.",
]


class ChainStopped(Exception):
    def __init__(self, step: str, reason: str):
        super().__init__(f"stopped at {step}: {reason}")
        self.step, self.reason = step, reason


@dataclass
class ChainResult:
    run_id: str
    triage: TicketTriage
    details: OrderDetails
    draft: str


class Trace:
    def __init__(self):
        self.run_id = uuid.uuid4().hex[:8]
        TRACES.mkdir(exist_ok=True)
        self.path = TRACES / f"chain-{self.run_id}.jsonl"

    def log(self, step: str, **data) -> None:
        row = {"run_id": self.run_id, "step": step, "ts": time.time(), **data}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, default=str) + "\n")


def classify(email: str) -> TicketTriage:
    t = triage(email)
    if t is None:
        raise ChainStopped("classify", "the model's output failed validation twice: send to a human")
    return t


def gate_category(t: TicketTriage) -> None:
    if t.category.value not in HANDLED:
        raise ChainStopped("classify", f"category '{t.category.value}' is not handled by this chain: send to a human")


def extract(email: str) -> OrderDetails:
    r = chat([{"role": "system", "content": load_prompt("extract_v1")}, {"role": "user", "content": email}],
             response_format=response_format(OrderDetails), temperature=0, max_tokens=150, prompt_version="extract_v1")
    return OrderDetails.model_validate_json(r.text)


def gate_order(details: OrderDetails, email: str, t: TicketTriage) -> None:
    if details.order_id is None:
        if t.category.value in {"returns", "delivery"}:
            raise ChainStopped("extract", "no order id in the email: ask the customer for it")
        return
    if details.order_id not in email:
        raise ChainStopped("extract", f"order id {details.order_id} does not appear in the email")
    if not ORDER_ID.match(details.order_id):
        raise ChainStopped("extract", f"order id {details.order_id} is not TM- followed by 5 digits: ask the customer to check it")


def draft(email: str, t: TicketTriage, details: OrderDetails) -> str:
    system = load_prompt("draft_v1", help_pages=STARTER_PAGES, category=t.category.value,
                         order_id=details.order_id or "none", item=details.item or "not named", problem=details.problem)
    r = chat([{"role": "system", "content": system}, {"role": "user", "content": email}],
             max_tokens=250, prompt_version="draft_v1")
    return r.text.strip()


def gate_draft(text: str, details: OrderDetails) -> None:
    words = len(text.split())
    if words > MAX_DRAFT_WORDS:
        raise ChainStopped("draft", f"draft is {words} words; the limit is {MAX_DRAFT_WORDS}")
    for oid in re.findall(r"TM-\d+", text):
        if oid != details.order_id:
            raise ChainStopped("draft", f"draft mentions order {oid}, which is not the customer's order")


def run_chain(email: str) -> ChainResult:
    trace = Trace()
    trace.log("input", email=email)
    try:
        t = classify(email)
        trace.log("classify", output=t.model_dump(mode="json"))
        gate_category(t)
        details = extract(email)
        trace.log("extract", output=details.model_dump())
        gate_order(details, email, t)
        text = draft(email, t, details)
        trace.log("draft", output=text)
        gate_draft(text, details)
    except ChainStopped as e:
        trace.log("stopped", at=e.step, reason=e.reason)
        e.run_id = trace.run_id
        raise
    trace.log("done")
    return ChainResult(trace.run_id, t, details, text)


def main() -> int:
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    emails = [" ".join(sys.argv[1:])] if len(sys.argv) > 1 else SAMPLE_EMAILS
    for email in emails:
        print(f"\n> {email}")
        try:
            res = run_chain(email)
            print(f"  [{res.run_id}] {res.triage.category.value}/{res.triage.priority.value}, order {res.details.order_id}")
            print("  DRAFT: " + res.draft.replace("\n", "\n         "))
        except ChainStopped as e:
            print(f"  [{e.run_id}] CHAIN STOPPED at {e.step}: {e.reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

The gates: `gate_category` sends categories the chain doesn't handle to a person; `gate_order` checks that an extracted order id really appears in the email and has the right format, and that returns and delivery emails have one; `gate_draft` limits the length and blocks a draft that mentions any other order id. Every step and the stop reason go to `traces/chain-<run_id>.jsonl` (already ignored by Git).

4. Run the four sample emails (about two to three minutes):

```bash
uv run python -m copilot.chain
```

Expected:

- the tent return (`TM-48213`) and the late parcel (`TM-50117`) go through all three steps and print a `DRAFT:`;
- the stove email stops with `CHAIN STOPPED at extract: order id TM-4821 is not TM- followed by 5 digits: ask the customer to check it`;
- the login email stops with `CHAIN STOPPED at classify: category 'account' is not handled by this chain: send to a human`.

A 1.5B model writes plain drafts, and sometimes an awkward one. That's fine here: the gates, not the model, decide what may go out. A support agent reads every draft before sending.

5. Read the trace of the stopped stove run. Use the run id printed in square brackets:

```bash
ls traces/
cat traces/chain-<run_id>.jsonl
```

You see the `input`, `classify` and `extract` steps with their outputs, then `stopped` with `"at": "extract"` and the reason. No draft step ran.

## 4. Tests, then commit

1. Create `tests/test_prompts.py` for the loader and the two versions:

```python
import pytest

from copilot.prompts import PromptError, load_prompt


def test_versions_have_all_sections():
    for name in ("answer_v1", "answer_v2"):
        text = load_prompt(name, help_pages="[returns#1] test")
        for section in ("## Role", "## Scope", "## Rules", "## Format", "## Examples"):
            assert section in text, f"{name} is missing {section}"


def test_variables_are_filled():
    text = load_prompt("answer_v1", help_pages="[returns#1] Returns within 30 days.")
    assert "[returns#1] Returns within 30 days." in text
    assert "{{" not in text


def test_missing_variable_is_an_error():
    with pytest.raises(PromptError, match="help_pages"):
        load_prompt("answer_v1")


def test_unknown_prompt_is_an_error():
    with pytest.raises(PromptError):
        load_prompt("answer_v99")


def test_v2_differs_from_v1_in_one_rule():
    v1 = load_prompt("answer_v1", help_pages="x").splitlines()
    v2 = load_prompt("answer_v2", help_pages="x").splitlines()
    assert len(v1) == len(v2)
    assert sum(a != b for a, b in zip(v1, v2)) == 1
```

2. Create `tests/test_chain.py` for the gates. The last test replaces the model steps with fakes and checks that a failing gate stops the chain before the draft:

```python
import pytest

from copilot import chain
from copilot.schemas import OrderDetails, TicketTriage


def ticket(category="returns"):
    return TicketTriage(category=category, priority="normal", order_id=None, summary="test")


def test_unhandled_category_stops_the_chain():
    with pytest.raises(chain.ChainStopped, match="send to a human"):
        chain.gate_category(ticket("account"))


def test_order_id_must_appear_in_the_email():
    d = OrderDetails(order_id="TM-12345", item="tent", problem="wants a return")
    with pytest.raises(chain.ChainStopped, match="does not appear"):
        chain.gate_order(d, "I want to return my tent", ticket())


def test_order_id_must_have_five_digits():
    d = OrderDetails(order_id="TM-4821", item="stove", problem="doesn't light")
    with pytest.raises(chain.ChainStopped, match="5 digits"):
        chain.gate_order(d, "My stove TM-4821 doesn't light", ticket("product"))


def test_returns_need_an_order_id():
    d = OrderDetails(order_id=None, item="tent", problem="wants a return")
    with pytest.raises(chain.ChainStopped, match="ask the customer"):
        chain.gate_order(d, "I want to return my tent", ticket("returns"))


def test_draft_may_not_mention_another_order():
    d = OrderDetails(order_id="TM-48213", item="tent", problem="return")
    with pytest.raises(chain.ChainStopped, match="TM-99999"):
        chain.gate_draft("We have started the return for TM-99999.", d)
    chain.gate_draft("We have started the return for TM-48213.", d)  # passes


def test_a_failing_gate_stops_before_the_draft(monkeypatch, tmp_path):
    monkeypatch.setattr(chain, "TRACES", tmp_path)
    monkeypatch.setattr(chain, "classify", lambda email: ticket("product"))
    monkeypatch.setattr(chain, "extract", lambda email: OrderDetails(order_id="TM-4821", item="stove", problem="x"))
    drafted = []
    monkeypatch.setattr(chain, "draft", lambda *a: drafted.append(1) or "text")
    with pytest.raises(chain.ChainStopped):
        chain.run_chain("My stove TM-4821 doesn't light")
    assert drafted == []
    trace = next(tmp_path.glob("chain-*.jsonl")).read_text()
    assert '"step": "stopped"' in trace
```

3. Run all tests:

```bash
uv run pytest
```

Expected: `23 passed`.

4. Commit and push:

```bash
git add .
git commit -m "Prompt files with versions, prompt_version in the log, email chain with gates"
git push
```

## Check your work

- `PROMPT_VERSION=answer_v2 uv run python -m copilot.ask "..."` answers from `prompts/answer_v2.md`, and both versions appear in `usage.jsonl` as `prompt_version`.
- `scripts/compare_prompts.py` prints both versions' answers to the ten questions and a summary.
- The chain drafts replies for the tent and parcel emails and stops with a clear message at a failing gate for the other two.
- `uv run pytest` reports `23 passed`.

## Clean up

Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files and models. Keep everything for the next lab. The `traces/` folder can be deleted at any time.
