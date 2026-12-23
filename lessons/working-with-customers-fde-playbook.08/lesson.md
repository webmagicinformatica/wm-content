# Choosing the first use case: value, feasibility and risk

Discovery at Saffron Freight produced a long wish list. The VP wants a chatbot for customers. A team lead wants tickets sorted automatically. The claims team wants help with damaged-goods claims. And your notes say agents spend 9 minutes finding shipment status. You can't do them all in a six-week pilot, and picking the wrong first one can end the relationship. Choosing is a skill, and it can be done in a way everyone can see and agree with.

## List, then score

First, list every use case discovery surfaced, even the ones you suspect are weak. Then score each on three things:

- **Value**: how much money, time or risk it would save, using the customer's numbers where you have them.
- **Feasibility**: can you get the data in week one? Are the systems reachable through supported interfaces? How much error can the process tolerate?
- **Risk**: is it customer-facing? Is it in a regulated area? Can the AI take actions that are hard to undo, like sending money or messages?

A simple 1-to-5 scale works. Score risk so that 5 means riskiest, then combine:

```text
Total = Value + Feasibility + (6 - Risk)
```

The formula is not science. Its job is to make the reasoning visible, so the customer can argue with a score rather than with you.

## What a good first pilot looks like

The best first pilot usually has four features:

1. **Real value**: it moves a number the economic buyer cares about.
2. **Data you can get in week one**: no waiting on a new integration or a long approval.
3. **A human in the loop**: a person checks the AI's work before it reaches a customer.
4. **A result you can measure in weeks**, not quarters.

## Start internal-facing

A tool that **drafts answers for an agent to approve** is far safer than one that **replies to customers directly**. If the draft is wrong, the agent fixes it, and you learn from the edit. If a customer-facing bot is wrong, a customer gets a wrong answer, and trust drops for everyone.

Internal-facing first does not mean customer-facing never. It means you earn the evidence first: accuracy on real cases, agents' acceptance rates, the failure patterns. That evidence is what makes a later customer-facing phase safe to approve.

## Worked example: four Saffron Freight use cases

Saffron Freight is a fictional Indian logistics company. Scores are illustrative, based on the discovery notes.

| Use case | Value | Feasibility | Risk (5 = riskiest) | Total |
|---|---|---|---|---|
| Customer-facing WISMO chatbot | 4 | 3 | 5 | 8 |
| **Agent-assist drafts for WISMO tickets** | **4** | **4** | **2** | **12** |
| Automatic ticket categorisation and routing | 3 | 3 | 2 | 10 |
| Claims triage for damaged goods | 3 | 2 | 4 | 7 |

Why the winner goes first:

- WISMO ("where is my shipment?") is about 45% of tickets, and handling time is measured today, so value is real and provable.
- The data comes from two systems, HelpDesk Cloud and TrackOne, both with documented APIs.
- An agent approves every draft, so a wrong status never reaches a customer unchecked.

Why the others wait:

- **The chatbot** has similar value but answers customers directly, and the customer's languages, edge cases and escalation rules are not yet understood. It becomes a strong **phase two**, once drafts prove accurate.
- **Categorisation and routing** is useful but saves less time per ticket, and needs agreed category labels first.
- **Claims triage** involves photos, money and a separate claims system with no API access yet.

Write these reasons down. Rejected use cases are not lost: they become the phase-two list, and the customer can see you took their ideas seriously.

## Try it

1. Take a team you know and list four things it could use AI for.
2. Score each on value, feasibility and risk from 1 to 5.
3. Compute the totals and write two lines on why the winner goes first.
4. Write one line on what would have to be true for the runner-up to go first instead.

## Common mistakes

- **Picking the most impressive use case**, which is often the riskiest.
- **Picking the one with no data access**: you'll spend the pilot waiting.
- **Picking what the loudest stakeholder wants** without scoring it.
- **Not writing down why the others lost**, so they come back as arguments later.

## Key terms

- **Use case**: one specific task the AI would help with, for specific users.
- **Feasibility**: how practical it is to build now, given data, systems and error tolerance.
- **Human in the loop**: a person reviews or approves the AI's output before it takes effect.
- **Agent assist**: an AI that helps a support agent, for example by drafting replies, rather than replacing them.
- **Phase two**: work deliberately kept for after the first pilot.
