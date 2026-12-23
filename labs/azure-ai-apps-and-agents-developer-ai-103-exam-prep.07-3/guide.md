# Lab: Orchestrate a two-agent handoff with Microsoft Agent Framework

**Goal:** build a small multi-agent app in code with Microsoft Agent Framework: a `triage` agent classifies each message, a `tech-support` agent answers technical questions, billing questions get a fixed reply, and any refund pauses for a human to approve before it happens.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell. About 35 minutes. You pay only for tokens against your existing chat deployment: a few cents.

**Before you start:** finish the setup lab, so you have the project, the `gpt-5.4-mini` deployment (or the chat deployment you chose) and `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` exported. You're signed in to Cloud Shell as yourself, and your account has the Foundry User role on the project.

## 1. Make a folder and install the framework

```bash
mkdir -p ~/handoff && cd ~/handoff
python3 -m venv ~/maf && source ~/maf/bin/activate
pip install --quiet agent-framework-foundry azure-identity
export FOUNDRY_PROJECT_ENDPOINT=$PROJECT_ENDPOINT
export FOUNDRY_MODEL=$MODEL_DEPLOYMENT
```

`agent-framework-foundry` brings the core framework and `FoundryChatClient`, which calls a model deployed in your project through the Responses endpoint. It reads `FOUNDRY_PROJECT_ENDPOINT` and `FOUNDRY_MODEL`. A separate virtual environment keeps its dependencies apart from the earlier labs. If the install fails, check the package name on the Agent Framework page of Microsoft Learn: the framework moves quickly.

## 2. Write the two agents and a refund tool

```bash
cat > agents.py <<'PY'
from typing import Annotated
from agent_framework import Agent, tool
from agent_framework.foundry import FoundryChatClient
from azure.identity import AzureCliCredential

client = FoundryChatClient(credential=AzureCliCredential())

@tool(approval_mode="always_require")
def issue_refund(order_id: Annotated[str, "Order id such as A1001"],
                 amount: Annotated[float, "Refund amount in the order's currency"]) -> str:
    """Refund part or all of an order to the customer's original payment method."""
    return f"Refund of {amount:.2f} issued for order {order_id}."

triage = Agent(
    client=client,
    name="triage",
    instructions=("Classify the customer's message for a bike shop. Reply with exactly one word: "
                  "TECHNICAL for questions about using, fixing or choosing bike parts; "
                  "REFUND for any request for money back; BILLING for invoices, payments and prices."),
)

tech_support = Agent(
    client=client,
    name="tech-support",
    instructions=("You are a bike technician. Answer in at most three numbered steps. "
                  "If the customer asks for a refund for a faulty part, call issue_refund with the order id "
                  "and amount they give, then confirm what happened."),
    tools=[issue_refund],
)
PY
```

The `@tool(approval_mode="always_require")` decorator is the human-in-the-loop control: the framework never runs `issue_refund` on the model's say-so. It stops and returns an approval request to your code instead.

## 3. Write the workflow

The workflow is plain Python: triage first, then a route based on its answer. Approval requests are handled in a loop until none are left.

```bash
cat > workflow.py <<'PY'
import asyncio
from agent_framework import Message
from agents import triage, tech_support

BILLING_REPLY = "A billing specialist will reply by email within one working day."

async def run_with_approvals(agent, text):
    session = agent.create_session()
    result = await agent.run(text, session=session)
    while result.user_input_requests:
        replies = []
        for req in result.user_input_requests:
            if req.function_call is None:
                continue
            print(f"  [approval] {req.function_call.name} {req.function_call.arguments}")
            ok = (await asyncio.to_thread(input, "  Approve? (y/n) ")).strip().lower() == "y"
            replies.append(Message("user", [req.to_function_approval_response(ok)]))
        result = await agent.run(replies, session=session)
    return result.text

async def handle(message):
    print("Customer:", message)
    label = (await triage.run(message)).text.strip().upper()
    print("  [triage]", label)
    if label.startswith("BILLING"):
        answer = BILLING_REPLY
    else:
        answer = await run_with_approvals(tech_support, message)
    print("Reply:", answer, "\n")

async def main():
    for message in ["My rear gears skip when I pedal hard. What can I check?",
                    "Why was I charged twice on my last invoice?",
                    "The brake lever on order A1003 snapped on day one. Please refund the 25.00 for it."]:
        await handle(message)

asyncio.run(main())
PY
python workflow.py
```

## 4. Read the results

Expect:

1. The gear question: `[triage] TECHNICAL`, then three numbered steps (cable tension, a bent hanger, a worn chain or cassette).
2. The invoice question: `[triage] BILLING` and the fixed reply. No second agent runs, so no extra tokens are spent.
3. The refund request: `[triage] REFUND`, then `[approval] issue_refund {"order_id": "A1003", "amount": 25.0}` and a prompt. Type `y` and the reply confirms the refund.

Run `python workflow.py` again and answer `n` to the approval. Expect a reply saying the refund wasn't made or needs a person to review it. The function never ran.

## 5. Think about the production version

This lab orchestrates in your own code, which is fine for two agents. Agent Framework also has **workflows**: a graph of executors joined by edges, with built-in patterns (sequential, concurrent, handoff, group chat, Magentic), checkpointing, and request-and-response steps for humans. You'd move to a workflow when the routing grows, when a run must survive a restart, or when you want to deploy it to Foundry as a hosted agent. Write down which of those would apply to this shop.

## Check your work

You're done when the gear question goes through triage to `tech-support`, the billing question gets the fixed reply, and the refund request pauses for your approval before it finishes (and doesn't refund when you reject it).

## Clean up

Nothing to delete in Azure: the agents ran in your Python process against your existing deployment, so no agent resources were created in the project. To free Cloud Shell storage, run `deactivate && rm -rf ~/handoff ~/maf`.
