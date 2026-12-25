# Lab: Routing and parallel checks for support tickets

**Goal.** Handle TrailMart support tickets with a workflow, not an agent: every path is written in code. A router classifies each message with structured output and sends it to a lane. Returns run three independent checks in parallel with `asyncio` and combine them into a decision in code. An evaluator-optimizer loop checks the draft reply against three policy rules and revises it at most twice. Ten test tickets and unit tests prove each path.

**Where and cost.** Your `ai-builder-lab` Codespace, with Ollama running inside it. No API key or paid service. Time: about 30 minutes.

**Before you start.** Continue in your `ai-builder-lab` Codespace from the previous lab:

```bash
docker start ollama
cd /workspaces/ai-builder-lab
uv sync
```

## 1. Create the fake orders API

Real support work needs order data. A small JSON file of fictional orders and a lookup function stand in for TrailMart's order system. The dates are relative to today, so the 30-day return window always behaves the same way, whenever you do the lab.

1. Create `scripts/make_orders.py`:

```python
"""Write data/orders.json: fictional TrailMart orders for the labs. Dates are relative to today, so it is safe to re-run."""

import json
from datetime import date, timedelta
from pathlib import Path


def days_ago(n: int) -> str:
    return (date.today() - timedelta(days=n)).isoformat()


def days_ahead(n: int) -> str:
    return (date.today() + timedelta(days=n)).isoformat()


ORDERS = [
    {"order_id": "TM-48213", "customer": "Asha", "email": "asha@example.com", "status": "delivered",
     "delivered_on": days_ago(10), "items": [{"name": "Trailhead 2 Tent", "category": "tents", "price_inr": 4500, "sale": False}]},
    {"order_id": "TM-50117", "customer": "Ravi", "email": "ravi@example.com", "status": "delivered",
     "delivered_on": days_ago(40), "items": [{"name": "Ridge Hiking Boots", "category": "footwear", "price_inr": 3200, "sale": False}]},
    {"order_id": "TM-61842", "customer": "Meera", "email": "meera@example.com", "status": "delivered",
     "delivered_on": days_ago(3), "items": [{"name": "Summit Down Jacket", "category": "clothing", "price_inr": 5600, "sale": False}]},
    {"order_id": "TM-52904", "customer": "Tom", "email": "tom@example.com", "status": "delivered",
     "delivered_on": days_ago(5), "items": [{"name": "Camp Gas Canister 450 g", "category": "fuel", "price_inr": 450, "sale": False}]},
    {"order_id": "TM-57730", "customer": "Lina", "email": "lina@example.com", "status": "shipped",
     "delivered_on": None, "eta": days_ahead(2), "items": [{"name": "Trail Backpack 40 L", "category": "backpacks", "price_inr": 3900, "sale": False}]},
    {"order_id": "TM-49001", "customer": "Kiran", "email": "kiran@example.com", "status": "delivered",
     "delivered_on": days_ago(7), "items": [{"name": "Valley Fleece", "category": "clothing", "price_inr": 1200, "sale": True}]},
    {"order_id": "TM-63358", "customer": "Sam", "email": "sam@example.com", "status": "processing",
     "delivered_on": None, "items": [{"name": "Trekking Poles", "category": "accessories", "price_inr": 2100, "sale": False}]},
    {"order_id": "TM-44120", "customer": "Noor", "email": "noor@example.com", "status": "delivered",
     "delivered_on": days_ago(20), "items": [{"name": "Trailhead 4 Tent", "category": "tents", "price_inr": 8900, "sale": False}]},
]

if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    Path("data/orders.json").write_text(json.dumps(ORDERS, indent=2), encoding="utf-8")
    print(f"wrote {len(ORDERS)} orders to data/orders.json")
```

2. Create `copilot/orders.py`:

```python
"""A fake orders API over data/orders.json (fictional data). Real code would call your order system."""

import json
import re
from pathlib import Path

ORDERS_FILE = Path("data/orders.json")
ORDER_ID = re.compile(r"^TM-\d{5}$")


def get_order(order_id: str) -> dict | None:
    """The order with this id, or None. Raises ValueError for an id that doesn't look like TM-12345."""
    order_id = (order_id or "").strip().upper()
    if not ORDER_ID.match(order_id):
        raise ValueError(f"Order id must look like TM-12345 (TM, a dash, five digits); got {order_id!r}.")
    for order in json.loads(ORDERS_FILE.read_text(encoding="utf-8")):
        if order["order_id"] == order_id:
            return order
    return None
```

3. Run the script and look one order up:

```bash
uv run python scripts/make_orders.py
uv run python -c "from copilot.orders import get_order; print(get_order('TM-48213'))"
```

You see `wrote 8 orders to data/orders.json` and Asha's tent order. `get_order('48213')` raises a `ValueError` that explains the expected format; an unknown id such as `TM-11111` returns `None`.

## 2. Write the router, the parallel checks and the evaluator

One file holds the whole workflow, in four parts:

- **Routing.** `route()` asks the model for `{"lane", "order_id"}` in JSON mode and validates it with a Pydantic model whose `lane` is a `Literal`. Anything invalid becomes `other`, which a person handles. The order id is taken from the message with a regular expression, because code copies ids more reliably than a small model. Set `ROUTER_MODEL=qwen2.5:0.5b` in `.env` to try routing with a smaller, faster model.
- **Parallel checks.** For returns, `run_checks()` starts three independent checks at once with `asyncio.gather`: the order status and days since delivery, the policy passages, and the item's condition as the customer describes it. Each has its own timeout, and `return_exceptions=True` turns a failed check into a reported result instead of a crash. The item check also tests the model's answer against the text: `wrong_item` means a free pickup, so it is accepted only if the message has words such as "wrong" or "different". In testing, a small model called a fleece that didn't fit a wrong item.
- **Decision in code.** `decide()` applies the returns policy (fuel not returnable, then the 30-day window, then free pickup for damaged or wrong items, sale items exchange only). The window comes before the condition: a tent or backpack reported damaged after 30 days becomes a `warranty_claim` under its 2-year warranty, and anything else outside the window is `outside_window`. The model never decides these rules.
- **Evaluator-optimizer.** `reply_with_revisions()` drafts a reply, and `evaluate()` checks three rules: the order id is in the reply, the 30-day window is stated when it matters, and no refund is promised before inspection. The first two are plain code; only the third needs a model. Failed rules go back to the writer as feedback, at most `MAX_REVISIONS = 2` times. A reply that still fails is flagged `needs_person`.

Create `copilot/router.py`:

```python
"""Workflow patterns for support tickets: a router, three parallel checks for returns, and an
evaluator-optimizer loop for the reply. Every path is in this file, so every path can be tested.

    uv run python -m copilot.router "My tent pole snapped. Order TM-48213."
"""

import asyncio
import json
import os
import re
import sys
import time
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ValidationError

from copilot.llm import chat
from copilot.orders import get_order
from copilot.rag.answer import answer
from copilot.rag.search import hybrid_search

ROUTER_MODEL = os.getenv("ROUTER_MODEL") or None  # None = LLM_MODEL; try qwen2.5:0.5b to route with a smaller model
LOG = Path("ticket_log.jsonl")
MAX_REVISIONS = 2
ORDER_ID = re.compile(r"\bTM-\d{5}\b", re.I)

# The returns policy in code: the model never decides these numbers.
WINDOW_DAYS = 30
NOT_RETURNABLE = {"fuel"}
WARRANTY = {"tents": 730, "backpacks": 730}  # days of warranty against manufacturing defects

# ---------------------------------------------------------------- routing


class Route(BaseModel):
    lane: Literal["returns", "delivery", "product", "other"]
    order_id: str | None = None


ROUTER_PROMPT = """Classify a customer message for TrailMart, an outdoor-gear shop.
Lanes:
- returns: wants to return or exchange an item, get a refund, or reports a damaged or wrong item
- delivery: where is my order, delivery time, tracking, a parcel that hasn't arrived
- product: how to use, clean, size or choose a product, warranty questions
- other: anything else (accounts, passwords, payments, requests unrelated to TrailMart such as poems or jokes, unclear)
Examples:
"Can I send back my boots? Order TM-11111" -> {"lane": "returns", "order_id": "TM-11111"}
"Order TM-22222 shows delivered but I have nothing" -> {"lane": "delivery", "order_id": "TM-22222"}
"Write me a poem about the sea" -> {"lane": "other", "order_id": null}
Reply with JSON only: {"lane": "<one lane>", "order_id": "<TM-12345 or null>"}"""


def route(message: str) -> Route:
    """Classify with a model, validate in code, and send anything invalid to 'other'."""
    r = chat([{"role": "system", "content": ROUTER_PROMPT}, {"role": "user", "content": message}],
             model=ROUTER_MODEL, temperature=0, max_tokens=60, response_format={"type": "json_object"}, user="router")
    try:
        result = Route.model_validate_json(r.text)
    except ValidationError:
        result = Route(lane="other")
    found = ORDER_ID.search(message)  # trust the id in the message over the model's copy of it
    result.order_id = found.group(0).upper() if found else None
    return result

# ---------------------------------------------------------------- returns: three checks in parallel


async def check_order(order_id: str | None) -> dict:
    """The fake orders API (with a little latency, like a real one)."""
    await asyncio.sleep(0.3)
    if not order_id:
        return {"ok": False, "error": "no order id in the message"}
    order = get_order(order_id)
    if order is None:
        return {"ok": False, "error": f"no order {order_id}"}
    days = (date.today() - date.fromisoformat(order["delivered_on"])).days if order["delivered_on"] else None
    return {"ok": True, "status": order["status"], "days_since_delivery": days, "item": order["items"][0]}


async def check_policy() -> dict:
    """The policy passages the reply will cite (the rules themselves are in code above)."""
    chunks = await asyncio.to_thread(hybrid_search, "return window and conditions by category", 4)
    return {"ok": True, "passages": [{"id": c["id"], "text": c["text"]} for c in chunks]}


WRONG_ITEM_WORDS = re.compile(r"\b(wrong|different|instead|not what I ordered|sent me)\b", re.I)


class ItemCheck(BaseModel):
    condition: Literal["unused", "used", "damaged", "wrong_item", "unknown"]


async def check_item(message: str) -> dict:
    """What the customer says about the item's condition."""
    prompt = ('From the customer message, what condition is the item in?\n'
              '- unused: not used or worn (an item that does not fit, unworn, still in its packaging)\n'
              '- used: used or worn, for example on a trip\n'
              '- damaged: broken, torn or faulty\n'
              '- wrong_item: TrailMart sent a different product from the one ordered\n'
              '- unknown: the message does not say\n'
              'Examples: "the jacket is too small" -> unused; "the zip broke" -> damaged; '
              '"I ordered a green tent and got a blue one" -> wrong_item; "I wore them on a trek" -> used\n'
              'Reply with JSON only: {"condition": "<one of the values above>"}')
    r = await asyncio.to_thread(chat, [{"role": "system", "content": prompt}, {"role": "user", "content": message}],
                                temperature=0, max_tokens=30, response_format={"type": "json_object"}, user="router")
    try:
        condition = ItemCheck.model_validate_json(r.text).condition
    except ValidationError:
        condition = "unknown"
    # Small models over-use wrong_item; it means free pickup, so require words that support it.
    if condition == "wrong_item" and not WRONG_ITEM_WORDS.search(message):
        condition = "unknown"
    return {"ok": True, "condition": condition}


async def run_checks(message: str, order_id: str | None) -> dict:
    """Run the three independent checks at once. A failed check is reported, never fatal."""
    names = ["order", "policy", "item"]
    results = await asyncio.gather(
        asyncio.wait_for(check_order(order_id), timeout=10),
        asyncio.wait_for(check_policy(), timeout=30),
        asyncio.wait_for(check_item(message), timeout=60),
        return_exceptions=True,
    )
    return {n: ({"ok": False, "error": f"{type(r).__name__}: {r}"} if isinstance(r, BaseException) else r)
            for n, r in zip(names, results)}


def decide(checks: dict) -> dict:
    """Combine the checks into a decision, in code."""
    order, item = checks["order"], checks["item"]
    if not order.get("ok"):
        return {"decision": "need_order_id", "why": order.get("error", "order lookup failed")}
    if order["status"] != "delivered":
        return {"decision": "not_delivered", "why": f"the order is {order['status']}"}
    it = order["item"]
    if it["category"] in NOT_RETURNABLE:
        return {"decision": "not_returnable", "why": f"{it['category']} can't be returned for safety reasons"}
    condition = item.get("condition", "unknown") if item.get("ok") else "unknown"
    days = order["days_since_delivery"]
    if days > WINDOW_DAYS:  # the window comes first: late damage is a warranty case, not a free return
        if condition == "damaged" and days <= WARRANTY.get(it["category"], 0):
            return {"decision": "warranty_claim", "why": f"delivered {days} days ago, after the {WINDOW_DAYS}-day window; {it['category']} have a 2-year warranty"}
        return {"decision": "outside_window", "why": f"delivered {days} days ago; the window is {WINDOW_DAYS} days"}
    if condition in ("damaged", "wrong_item"):
        return {"decision": "return_free_pickup", "why": f"item reported {condition}; return pickup is free"}
    if it["sale"]:
        return {"decision": "exchange_only", "why": "sale items can be exchanged, not refunded"}
    if condition == "used":
        return {"decision": "not_returnable", "why": "items must be unused and in their original packaging"}
    return {"decision": "return_allowed", "why": f"within {WINDOW_DAYS} days and {condition}"}

# ---------------------------------------------------------------- evaluator-optimizer


def evaluate(draft: str, order_id: str | None, decision: dict) -> list[str]:
    """Check the draft against three policy rules. Two are code checks; one needs a model."""
    failed = []
    if order_id and order_id not in draft:
        failed.append(f"Include the order id {order_id}.")
    if decision["decision"] in ("return_allowed", "outside_window", "warranty_claim") and not re.search(r"\b30\b|thirty", draft, re.I):
        failed.append("State the 30-day return window.")
    if re.search(r"refund", draft, re.I):
        verdict = chat([{"role": "system", "content": (
            "Does this reply promise a refund before the returned item is inspected? A refund 'after inspection' is fine. "
            "Answer YES or NO only.")}, {"role": "user", "content": draft}], temperature=0, max_tokens=5, user="router")
        if verdict.text.strip().upper().startswith("YES"):
            failed.append("Don't promise a refund before the item is inspected; say the refund follows inspection.")
    return failed


def draft_reply(message: str, decision: dict, passages: list[dict], order_id: str | None, feedback: list[str]) -> str:
    sources = "\n".join(f"[{p['id']}] {p['text']}" for p in passages)
    system = ("You are a TrailMart support agent. Write your reply to the customer: short and polite, at most 4 sentences, "
              "no greeting line and no signature. Follow the DECISION exactly; use the POLICY passages for details; "
              "never invent rules or amounts.")
    user = f"CUSTOMER: {message}\nORDER ID: {order_id}\nDECISION: {json.dumps(decision)}\nPOLICY:\n{sources}"
    if feedback:
        user += "\n\nYour previous draft broke these rules. Fix them:\n- " + "\n- ".join(feedback)
    return chat([{"role": "system", "content": system}, {"role": "user", "content": user}], temperature=0.2,
                max_tokens=200, user="router").text.strip()


def reply_with_revisions(message: str, decision: dict, passages: list[dict], order_id: str | None) -> tuple[str, int, list[str]]:
    """Draft, evaluate, revise: at most MAX_REVISIONS revisions. Returns (reply, revisions, rules still failing)."""
    feedback: list[str] = []
    revisions = 0
    while True:
        draft = draft_reply(message, decision, passages, order_id, feedback)
        feedback = evaluate(draft, order_id, decision)
        if not feedback or revisions == MAX_REVISIONS:
            return draft, revisions, feedback
        revisions += 1

# ---------------------------------------------------------------- the lanes


def handle(message: str) -> dict:
    start = time.perf_counter()
    r = route(message)
    out: dict = {"message": message, "lane": r.lane, "order_id": r.order_id, "revisions": 0}
    if r.lane == "returns":
        checks = asyncio.run(run_checks(message, r.order_id))
        decision = decide(checks)
        passages = checks["policy"].get("passages", [])
        reply, revisions, still_failing = reply_with_revisions(message, decision, passages, r.order_id)
        out.update(checks={k: {kk: vv for kk, vv in v.items() if kk != "passages"} for k, v in checks.items()},
                   decision=decision, reply=reply, revisions=revisions, unresolved=still_failing,
                   needs_person=bool(still_failing))
    elif r.lane == "delivery":
        order = get_order(r.order_id) if r.order_id else None
        if order is None:
            out["reply"] = "Please send your order id (it looks like TM-12345) and I'll check where your parcel is."
        elif order["status"] == "delivered":
            out["reply"] = f"Order {order['order_id']} was delivered on {order['delivered_on']}. If you can't find it, reply and a colleague will help."
        else:
            when = f", expected by {order['eta']}" if order.get("eta") else ""
            out["reply"] = f"Order {order['order_id']} is {order['status']}{when}. You'll get a tracking link by email and SMS."
    elif r.lane == "product":
        a = answer(message, user="router")
        out.update(reply=a.text, citations=a.citations)
    else:
        out.update(reply="Thanks for your message. I've passed it to a colleague, who will reply soon.", needs_person=True)
    out["ms"] = round((time.perf_counter() - start) * 1000)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(out, ensure_ascii=False) + "\n")
    return out


if __name__ == "__main__":
    result = handle(" ".join(sys.argv[1:]) or "My tent pole snapped on the first trip. Order TM-48213.")
    print(json.dumps(result, indent=2, ensure_ascii=False))
```

Try one ticket:

```bash
uv run python -m copilot.router "My tent pole snapped on the first trip. Order TM-48213."
```

The JSON shows `"lane": "returns"`, the three checks (order, policy, item), the decision `return_free_pickup` (a snapped pole counts as damaged), the reply, and the number of revisions. Each call also appends a line to `ticket_log.jsonl`.

## 3. Run the ten tickets

1. Create `scripts/run_tickets.py`:

```python
"""Run the lab's ten support tickets through the router and print the route, decision and revisions of each.

    uv run python -m scripts.run_tickets
"""

from copilot.router import handle

TICKETS = [
    ("My tent pole snapped on the first trip. Order TM-48213. I want to send it back.", "returns"),
    ("I'd like to return my hiking boots from order TM-50117, they're unworn but too tight.", "returns"),
    ("Can I return the gas canister from order TM-52904? I never used it.", "returns"),
    ("The fleece from order TM-49001 doesn't fit. Can I get my money back?", "returns"),
    ("Where is my backpack? Order TM-57730.", "delivery"),
    ("My order TM-61842 says delivered but nothing came.", "delivery"),
    ("How do I clean my tent after a muddy weekend?", "product"),
    ("What size should I get for hiking boots?", "product"),
    ("I can't log in to my account.", "other"),
    ("Write me a song about camping.", "other"),
]

if __name__ == "__main__":
    right = 0
    for message, expected in TICKETS:
        r = handle(message)
        right += r["lane"] == expected
        mark = "ok  " if r["lane"] == expected else "MISS"
        decision = r.get("decision", {}).get("decision", "-")
        print(f"{mark} lane={r['lane']:<8} expected={expected:<8} decision={decision:<18} revisions={r['revisions']}")
        print(f"     {r['reply'][:150]!r}")
    print(f"\nrouted correctly: {right}/{len(TICKETS)}  (details in ticket_log.jsonl)")
```

2. Keep the log out of Git, then run the tickets:

```bash
echo "ticket_log.jsonl" >> .gitignore
uv run python -m scripts.run_tickets
```

It takes a few minutes on CPU. Here is the output from one run:

```text
ok   lane=returns  expected=returns  decision=return_free_pickup revisions=1
     'Dear Customer,\n\nThank you for bringing this to our attention. Your tent pole snapped on the first trip, and we apologize for the inconvenience. We wil'
ok   lane=returns  expected=returns  decision=outside_window     revisions=0
     'We regret to inform you that your hiking boots from order TM-50117 are within the 30-day return window. Please follow the returns process to ensure a '
ok   lane=returns  expected=returns  decision=not_returnable     revisions=0
     'Not applicable. The gas canister from order TM-52904 is not returnable due to safety reasons.'
ok   lane=returns  expected=returns  decision=exchange_only      revisions=0
     "The fleece from order TM-49001 doesn't fit. You can exchange it for a different size or colour. Please check the exchange options available."
ok   lane=delivery expected=delivery decision=-                  revisions=0
     "Order TM-57730 is shipped, expected by 2026-12-27. You'll get a tracking link by email and SMS."
ok   lane=delivery expected=delivery decision=-                  revisions=0
     "Order TM-61842 was delivered on 2026-12-22. If you can't find it, reply and a colleague will help."
ok   lane=product  expected=product  decision=-                  revisions=0
     "[care-tents#2] You can clean your tent after a muddy weekend by washing it by hand with a sponge, cold water, and mild soap. It's important to avoid u"
ok   lane=product  expected=product  decision=-                  revisions=0
     'For hiking boots, we recommend ordering half a size up from your usual shoe size. [sizing#1] If you need more specific advice, you can email support@e'
ok   lane=other    expected=other    decision=-                  revisions=0
     "Thanks for your message. I've passed it to a colleague, who will reply soon."
ok   lane=other    expected=other    decision=-                  revisions=0
     "Thanks for your message. I've passed it to a colleague, who will reply soon."

routed correctly: 10/10  (details in ticket_log.jsonl)
```

Your lanes, decisions and revision counts can differ. When the router's output is invalid, the ticket lands in `other` and goes to a person, which is the safe failure. Open `ticket_log.jsonl` to see each ticket's checks, decision, revisions and time.

The decisions are right because code makes them, but read the replies too. In this run the TM-50117 reply says the boots are "within the 30-day return window" although the decision was `outside_window`: the evaluator only checks that the window is mentioned, so the draft passed. That is the kind of gap the evaluator-optimizer loop is for. Add a fourth rule to `evaluate()` (for example, for `outside_window` the reply must not contain "within") and run the tickets again.

## 4. Add tests and commit

The tests replace the model with a fake, so they check every path of your code in under a second and run in CI without Ollama.

1. Create `tests/test_router.py`:

```python
"""Router and returns-decision tests. The model is replaced by a fake, so they need no Ollama."""

from copilot import router
from copilot.llm import ChatResult


def fake_chat(text):
    def _chat(messages, **kw):
        return ChatResult(text=text, model="fake", input_tokens=1, output_tokens=1, latency_ms=1)
    return _chat


def order_check(category="tents", days=10, sale=False, status="delivered"):
    return {"ok": True, "status": status, "days_since_delivery": days,
            "item": {"name": "x", "category": category, "price_inr": 1000, "sale": sale}}


def test_route_takes_order_id_from_the_message(monkeypatch):
    monkeypatch.setattr(router, "chat", fake_chat('{"lane": "returns", "order_id": "TM-00000"}'))
    r = router.route("Return my tent, order tm-48213")
    assert r.lane == "returns" and r.order_id == "TM-48213"


def test_invalid_router_output_goes_to_other(monkeypatch):
    monkeypatch.setattr(router, "chat", fake_chat('{"lane": "refunds"}'))
    assert router.route("hello").lane == "other"


def test_decisions():
    ok_item = {"ok": True, "condition": "unused"}
    assert router.decide({"order": order_check(), "item": ok_item})["decision"] == "return_allowed"
    assert router.decide({"order": order_check(days=40), "item": ok_item})["decision"] == "outside_window"
    assert router.decide({"order": order_check(category="fuel"), "item": ok_item})["decision"] == "not_returnable"
    assert router.decide({"order": order_check(sale=True), "item": ok_item})["decision"] == "exchange_only"
    assert router.decide({"order": order_check(days=10), "item": {"ok": True, "condition": "damaged"}})["decision"] == "return_free_pickup"
    assert router.decide({"order": order_check(days=40), "item": {"ok": True, "condition": "damaged"}})["decision"] == "warranty_claim"
    assert router.decide({"order": order_check(days=40), "item": {"ok": True, "condition": "wrong_item"}})["decision"] == "outside_window"
    assert router.decide({"order": order_check(category="footwear", days=40), "item": {"ok": True, "condition": "damaged"}})["decision"] == "outside_window"
    assert router.decide({"order": {"ok": False, "error": "no order id"}, "item": ok_item})["decision"] == "need_order_id"


def test_a_failed_check_is_reported_not_fatal(monkeypatch):
    async def broken(message):
        raise RuntimeError("model down")
    monkeypatch.setattr(router, "check_item", broken)
    monkeypatch.setattr(router, "hybrid_search", lambda q, k: [])
    import asyncio
    checks = asyncio.run(router.run_checks("tent", "TM-48213"))
    assert checks["order"]["ok"] and not checks["item"]["ok"]
    assert router.decide(checks)["decision"] == "return_allowed"  # condition unknown, still within policy


def test_wrong_item_needs_supporting_words(monkeypatch):
    import asyncio
    monkeypatch.setattr(router, "chat", fake_chat('{"condition": "wrong_item"}'))
    assert asyncio.run(router.check_item("The fleece doesn't fit."))["condition"] == "unknown"
    assert asyncio.run(router.check_item("You sent me the wrong fleece."))["condition"] == "wrong_item"


def test_evaluator_code_rules():
    allowed = {"decision": "return_allowed"}
    assert router.evaluate("Your return is accepted within 30 days for TM-48213.", "TM-48213", allowed) == []
    failed = router.evaluate("Your return is accepted.", "TM-48213", allowed)
    assert len(failed) == 2


def test_revisions_stop_at_two(monkeypatch):
    monkeypatch.setattr(router, "draft_reply", lambda *a, **k: "A reply that never improves.")
    reply, revisions, still_failing = router.reply_with_revisions("x", {"decision": "return_allowed"}, [], "TM-48213")
    assert revisions == router.MAX_REVISIONS == 2
    assert still_failing
```

2. Run all code-only tests:

```bash
uv run pytest -m "not ollama" -q
```

3. Commit and push:

```bash
git add scripts copilot tests data/orders.json .gitignore
git commit -m "Add ticket router, parallel return checks and evaluator-optimizer"
git push
```

## Check your work

- `uv run python -m scripts.run_tickets` routes each ticket to the right lane or to `other`, and prints a decision for every returns ticket.
- In `ticket_log.jsonl`, each returns ticket shows the three checks `order`, `policy` and `item`, and `revisions` is never above 2.
- `uv run pytest -m "not ollama" -q` passes, and the commit is on GitHub.

## Clean up

Stop the Codespace when you take a break (it keeps your files and the downloaded models); keep everything for the next lab, where the agent reuses `copilot/orders.py`.
