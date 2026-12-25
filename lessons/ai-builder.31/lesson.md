# Human-in-the-loop for AI agents: approvals, stopping conditions and spending limits

An agent that can only read is a search box with manners. The value comes when it can act: refund an order, email a customer, cancel a shipment. That is also when mistakes start to cost money and trust. Human-in-the-loop design lets an agent act on real systems while a person stays in control of the actions that matter.

## Classify actions by risk

Not every action needs a person. Sort the agent's tools into three groups:

| Risk | Examples | Control |
|---|---|---|
| **Read-only** | Look up an order, search help pages | No approval |
| **Reversible writes** | Add a note to a ticket, set a reminder | Log and notify |
| **Irreversible or costly** | Refunds, emails to customers, deletes, cancellations | Approval before acting |

The test is simple: if the action went wrong, could you undo it quietly? If not, a person approves it first.

## The approval flow

1. The agent **proposes** an action with its **reasons** and the **exact arguments**: "Refund ₹4,500 to order TM-48213 because the tent arrived damaged (photo attached)."
2. Your code **stores** the proposal as a pending action and shows it to a person as a card with **Approve**, **Edit** and **Reject**.
3. The person decides. Editing lets them change the amount or wording before approving.
4. Your code **runs** the approved action (not the model), with the approved arguments, and tells the agent the outcome so it can continue: confirm to the customer, or explain the rejection.

The model never calls the refund system directly. Its tool is `propose_refund`, which only creates a pending record.

## Limits in code, not in the prompt

"Never refund more than ₹10,000" in the prompt is a suggestion. A determined or confused input can talk the model past it. Put limits in **code**, where the proposal is checked before it reaches a person:

- a **maximum amount** per refund (above it: blocked, or a senior approver);
- a **daily action count** per agent and per customer;
- **allowed recipients** for emails (only the customer on the ticket, never an arbitrary address);
- allowed **values**: refund reasons from a fixed list.

A proposal that breaks a limit is **blocked before it reaches a person**, with a clear reason returned to the agent. That protects reviewers from approving by habit.

(The amounts here are TrailMart's fictional examples. Your limits come from your own policy.)

## Pause and resume

Approvals can take hours. The agent can't sit in a loop waiting. Store the **pending action** and the **agent's state** (the conversation summary, the case id, what has been done) in your database. When the decision arrives, load the state and continue from where it stopped. This is the task state idea applied to approvals.

## Escalation

Some cases should go to a person entirely:

- the agent is **unsure** (low confidence, conflicting information);
- the user **asks for a person**;
- a **limit** is hit: steps, budget or action count;
- the topic is **sensitive**: legal threats, safety issues, distress.

Escalation should hand over a **summary**: who the customer is, what they asked, what the agent checked and what it proposes. A person should never have to start from zero.

## Audit

Log **who approved what and when**: the proposal, the arguments, the reviewer, the decision, any edit, and the time. Audit logs answer "why did we refund this?" months later, and they show whether reviewers are approving everything without reading (a sign the limits or the proposals need work).

## A worked example

The agent proposes "Refund ₹4,500 to TM-48213, reason: damaged". The amount is under the ₹10,000 limit and the reason is allowed, so a card appears for the support lead. They approve. Your code issues the refund, logs the approval, and the agent tells the customer. A second proposal, "Refund ₹25,000", is above the limit: code blocks it before any card is shown, and the agent tells the customer that a senior colleague will review the case.

## Try it

1. List your agent's tools and mark each as read-only, reversible or irreversible.
2. Change one irreversible tool so it only creates a pending action.
3. Add a limit in code and a test that a proposal above it is blocked.
4. Approve and reject a pending action by hand, and check that both are logged with a time and a name.

## Common mistakes

- Limits written only in the prompt.
- Write tools that act immediately.
- Approval cards without reasons or exact arguments, so reviewers approve blindly.
- Agents that wait in memory for a decision and lose it on restart.
- No audit trail.

## Key terms

- **Human-in-the-loop**: a design where a person approves or decides on some agent actions.
- **Pending action**: a stored proposal waiting for a decision.
- **Escalation**: handing a case to a person with a summary.
- **Audit log**: a record of who approved what and when.
