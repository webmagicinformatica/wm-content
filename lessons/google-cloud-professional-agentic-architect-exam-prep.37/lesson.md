# Guardrails and human-in-the-loop approval

Your support agent has read a customer's complaint and decided to issue a large refund. The tool call is ready. Should it simply run? For most actions, yes. For actions that move money, delete data or send messages to customers, you want two things. First, several layers of guardrails. Second, a point where the agent stops and a person decides.

## What guardrails are and why they matter

A **guardrail** is any control that keeps an agent's behaviour inside safe limits. Agents act as well as answer, so a mistake or a hijacked prompt can turn into a real refund, a deleted record or an email to a customer. No single guardrail is enough, so you stack several layers. Each layer catches some of what the others miss.

## Layers of guardrails

| Layer | What it does | Example on Google Cloud |
|---|---|---|
| Instructions | Sets the agent's scope, tone and refusal rules | The system instruction |
| Input and output screening | Checks prompts and responses for prompt injection, sensitive data and harmful content | Model Armor templates |
| Tool limits | Allow lists, read-only defaults, checks on arguments before a tool runs | ADK callbacks |
| Policies | Rules enforced outside the agent | IAM roles, Principal Access Boundary policies, Agent Gateway rules |
| Human approval | A person decides on high-risk actions | An approval step before the tool runs |

The system instruction is a soft control. It guides the model, but a prompt injection can talk the model out of it. Callbacks, policies and approvals run in code or in the platform, outside the model, so injected text cannot argue them away. Policies hold even if the model is fooled.

## Callbacks in ADK

In the Agent Development Kit (ADK), tool limits and screening hooks are built with **callbacks**. A callback is a function that ADK runs at a fixed point in the agent's loop.

| Callback | What it sees | What it can do |
|---|---|---|
| Before model | The request just before it goes to the model | Change the request, or return its own response and skip the model call |
| After model | The model's response | Check or clean the response before anything acts on it |
| Before tool | The tool, its arguments and the tool context | Return nothing (`None`) to let the tool run; return a dictionary to skip the tool and use that dictionary as the result |
| After tool | The tool's result | Remove personal data from the result, or log what happened |

The before tool callback is the natural place for argument checks and for approval steps, because it runs before anything changes in the outside world.

## Human-in-the-loop approval

**Human-in-the-loop** (HITL) means the agent stops before a high-risk action and a person decides. Typical high-risk actions:

- refunds and payments
- deletes
- emails or messages sent to customers

The flow looks like this:

1. The agent asks to call `issue_refund` for a large amount.
2. The before tool callback catches the call.
3. Instead of running the tool, it sends an approval request to a person and tells the agent the refund is pending.
4. If the person approves, the refund runs. If they reject it, the tool is never called, and the agent tells the customer what happens next.

Small refunds below your limit skip the wait, so people only see the decisions that need them. Recent ADK versions also offer a built-in tool confirmation flow and long-running function tools for pausing and resuming work. Check the current ADK documentation for the exact API.

## Designing the approval request

An approval request only helps if a person can decide quickly. A vague request gets approved without anyone reading it. A good request has:

- **The exact action and its arguments**: which tool, which order, which amount.
- **The reason and the evidence**: why the agent wants this, with the ticket and the policy it relied on.
- **A simple decision**: approve or reject in one step.
- **An expiry**: if nobody answers in time, the request is rejected, so silence means no.

## What to log for every approval

Every approval should leave a record you can audit later:

- who asked, and which agent acted (using the agent's own identity)
- the tool, its arguments and the reason
- who approved or rejected it, and when
- the outcome: did the tool run, and what did it return

Keep personal data and secrets out of these logs. Send them to Cloud Logging so they sit next to the agent's traces and audit logs.

## Worked example: approval before large refunds

This `agent.py` gives the support-desk agent an `issue_refund` tool that only prints what it would do, and a before tool callback that holds refunds above a limit. The limit of 100 is illustrative.

```python
from typing import Any, Optional

from google.adk.agents import Agent
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext

APPROVAL_LIMIT = 100  # illustrative amount


def issue_refund(order_id: str, amount: float) -> dict:
    """Issues a refund for an order. Use only after checking the refund policy."""
    print(f"Would refund {amount} for order {order_id}")
    return {"status": "refunded", "order_id": order_id, "amount": amount}


def require_refund_approval(
    tool: BaseTool, args: dict[str, Any], tool_context: ToolContext
) -> Optional[dict]:
    if tool.name != "issue_refund" or float(args["amount"]) <= APPROVAL_LIMIT:
        return None  # run the tool
    if tool_context.state.get("approved_order") == args["order_id"]:
        return None  # a person approved this order
    return {
        "status": "pending_approval",
        "message": "A person must approve this refund before it runs.",
    }


root_agent = Agent(
    name="support_desk",
    model="gemini-3.8-flash",  # use a current Gemini model name
    instruction="You help customers with orders. Explain clearly when a refund is waiting for approval.",
    tools=[issue_refund],
    before_tool_callback=require_refund_approval,
)
```

The `approved_order` flag in session state must be written by your approval system after a person approves. Never write it from a tool the model can call, or the model could approve itself.

## Try it

1. In Cloud Shell, activate the Python virtual environment where `google-adk` is installed.
2. Create a folder `refund_agent` with an `__init__.py` containing `from . import agent`, and save the code above as `agent.py`.
3. In the same folder, create a `.env` file (replace the project id with your own; `global` is the location where current Gemini Flash models are offered):

```bash
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=agent-lab-xx
GOOGLE_CLOUD_LOCATION=global
```

4. From the parent folder, run `adk web --port 8000` and open the web preview on port 8000.
5. Ask: "Please refund 40 for order A-1001." The events panel shows the tool call and the printed refund.
6. Ask: "Please refund 250 for order A-1002." The events panel shows the tool response `pending_approval`, and nothing is printed.
7. Clean up: stop `adk web` with Ctrl+C and delete the `refund_agent` folder if you don't need it. The only cost was a few small model calls.

## Exam tips

- A system instruction alone does not stop a prompt injection. Prefer controls that run in code or in the platform: callbacks, IAM, Principal Access Boundary policies and Agent Gateway.
- In an ADK before tool callback, returning `None` lets the tool run; returning a dictionary skips the tool and uses the dictionary as the result.
- Put human approval on high-impact actions such as refunds, deletes, payments and customer emails, not on every tool call.
- If an approval can be granted by something the model controls, it is not an approval.
- Audit questions point to logging the agent identity, the arguments, the approver, the decision and the outcome.

## Key terms

- **Guardrail**: a control that keeps an agent's behaviour inside safe limits.
- **Callback**: a function ADK runs before or after a model call or a tool call.
- **Before tool callback**: a callback that can inspect, allow or skip a tool call.
- **Human-in-the-loop (HITL)**: a design where a person approves or rejects an agent's high-risk action.
- **Approval request**: the message a person sees, with the action, reason, evidence and a simple choice.
- **Model Armor**: the Google Cloud service that screens prompts and responses.
