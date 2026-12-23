# Lab: Write the Saffron Freight pilot scope document

**Goal.** Choose the first use case by scoring four candidates, write the one-to-two-page pilot scope document that Saffron Freight will sign, handle a change request properly, and review the document against a checklist.

**Where and cost.** Your private `fde-playbook` folder. About 35 minutes. Free.

**Before you start.** Continue in the `fde-playbook` folder; keep `02-problem-statement.md` and `02-discovery-notes.md` open. Saffron Freight, Aster AI and everyone named here are **fictional**, and all figures are invented for practice.

## Case material

**Agreed problem statement (Meera Iyer replied "Yes, that's right").** About 300 agents answer "where is my shipment?" (WISMO) tickets by email and web chat in English and Hindi. About 45% of roughly 60,000 tickets a month are WISMO. Agents search two or three systems; median handling time is 9 minutes; CSAT is 78%. Volume rises sharply in the festive peak.

**Systems.** HelpDesk Cloud (ticket system; REST API and webhooks). TrackOne (internal tracking system; REST API with OAuth 2.0 client credentials, and a PostgreSQL read replica). About 400 policy and FAQ documents in a shared drive. A separate claims system for damaged goods, with no API access agreed.

**Since the call.** Anil Desai can grant read-only access to HelpDesk Cloud and the TrackOne API within a week of approval. Fatima Sheikh has agreed to start the security review once she has a data-flow diagram. Priya Menon and Kunal Shah can each give two hours a week to review drafts. 40 agents in Pune are available for a pilot. Rajesh Nair wants a decision before the next festive peak.

**The four candidate use cases**

| # | Use case | Notes from discovery |
|---|---|---|
| A | **Customer-facing WISMO chatbot** on the website and in chat | Meera's original request. Answers customers directly, in English and Hindi. Needs status data and escalation rules. Priya fears wrong statuses reaching customers. |
| B | **Agent-assist drafts for WISMO tickets** | The assistant reads the ticket, looks up TrackOne, and drafts a reply in the customer's language; the agent approves or edits before sending. |
| C | **Automatic ticket categorisation and routing** | Tags each incoming ticket by type and sends it to the right queue. Category labels today are inconsistent; agents re-tag often. Saves a little time on every ticket. |
| D | **Claims triage for damaged goods** | Reads claim forms and photos, suggests approve, reject or investigate. Involves money paid to customers. Claims system has no API access yet. |

**Assistant approaches (for the scope's "approach" line).** Status changes by the minute and comes from TrackOne through a tool call. Policies change monthly and agents must cite them, which suits retrieval (RAG) over the documents. Fine-tuning is not needed to start; prompting with examples handles tone and format.

## 1. Score the use cases

1. Create `03-use-cases.md`.
2. Score each use case from 1 to 5 on **value**, **feasibility** and **risk** (5 = riskiest), and compute `Total = Value + Feasibility + (6 - Risk)`.
3. Add one line of reasoning per score, using facts from the case material.
4. Under the table, write two lines on why the winner goes first, and one line each on why the others wait.

```markdown
| Use case | Value | Feasibility | Risk | Total | Reasoning |
|---|---|---|---|---|---|
| A. WISMO chatbot | | | | | |
| B. Agent-assist WISMO drafts | | | | | |
| C. Categorisation and routing | | | | | |
| D. Damaged-goods claims triage | | | | | |
```

## 2. Write the pilot scope

Create `03-pilot-scope.md` with every section below. Keep each section short; the whole document should fit on one or two pages.

```markdown
# Pilot scope: <name>                         Version 0.1, draft

## Problem
## Goal
## Approach (one paragraph)
## In scope
## Out of scope
## Success metrics
| Metric | Kind | Baseline | Target and date | Source |
## Guardrails
## Kill criteria
## Milestones
| Week | What is true at the end |
## Responsibilities
| Who | Organisation | Responsible for |
## Assumptions (each with an owner and a date)
## Risks and dependencies
| Item | Type | Owner | Mitigation or due date |
## How decisions and changes are made
## Sign-off
| Name | Role | Date approved in writing |
```

Use the case numbers for baselines. Every target needs a date. Every assumption needs an owner and a date.

## 3. Write a change request

**Scenario.** In week 2, Meera writes: "Our sellers love WhatsApp. Can the assistant also answer WhatsApp messages?" Today Saffron has no WhatsApp channel connected to HelpDesk Cloud. Connecting one would need a business messaging provider, Fatima's review of a new data flow, and Anil's change board. You estimate about two to three weeks of extra work across both teams.

Add a **Change requests** section at the end of `03-pilot-scope.md`:

```markdown
### CR-01
Raised by / date:
Request:
Why it matters to them:
Cost (time, people, access, approvals):
Impact on the plan:
Options (at least three, with your recommendation):
Decision / by whom / date:   (leave "pending" until decided)
```

## 4. Review against the checklist

Answer each question with yes or no at the end of `03-pilot-scope.md`. Fix every "no", then change the answer.

1. Does the problem section contain at least two numbers and no solution?
2. Is there exactly one goal, stated as an outcome?
3. Does the out-of-scope list have at least four plain lines?
4. Does every metric have a baseline (or "measured in week 1"), a target and a date?
5. Is there at least one outcome, one quality and one adoption metric?
6. Are there guardrails, including one about wrong information reaching customers?
7. Is there a kill criterion with a number and a date?
8. Does every milestone describe something that will be true, not an activity?
9. Does every assumption have an owner and a date?
10. Are data and access owners named on the customer side?
11. Is pricing left out and pointed to the account team?
12. Are the champion and the economic buyer listed for written sign-off?

## Check your work

- [ ] `03-use-cases.md` scores all four use cases with reasoning, names the winner and says why the others wait.
- [ ] `03-pilot-scope.md` has every section, a baseline, a dated target, a kill criterion and an out-of-scope list.
- [ ] CR-01 states cost, impact and at least three options with a recommendation.
- [ ] The review checklist has no open "no".

## Clean up

None. Keep both documents: the access and security lab uses the scope's assumptions and responsibilities.

## Model answer (key parts)

**Scores**

| Use case | Value | Feasibility | Risk | Total |
|---|---|---|---|---|
| A. WISMO chatbot | 4 | 3 | 5 | 8 |
| B. Agent-assist WISMO drafts | 4 | 4 | 2 | **12** |
| C. Categorisation and routing | 3 | 3 | 2 | 10 |
| D. Damaged-goods claims triage | 3 | 2 | 4 | 7 |

Why B goes first: it targets 45% of tickets with a measured 9-minute baseline, its data comes from two systems with documented APIs, and an agent approves every draft, so a wrong status never reaches a customer unchecked. A waits for phase two, once drafts prove accurate; C needs agreed category labels first; D involves money and a system with no API access.

**Scope (summary)**

- **Goal:** agents answer WISMO tickets faster, with the correct status every time.
- **Approach:** the assistant reads the ticket, calls TrackOne through a read-only tool, retrieves relevant policy text, and drafts a reply in the customer's language for the agent to approve.
- **In scope:** 40 agents in Pune; WISMO tickets by email and web chat; English and Hindi; drafts for agent approval; 6 weeks.
- **Out of scope:** sending replies without agent approval; other ticket types; WhatsApp and phone; Coimbatore agents; claims; changes to TrackOne.
- **Metrics:** median WISMO handling time 9 to 6 minutes by week 6 (HelpDesk Cloud timestamps); draft accuracy at least 90% on the golden set by week 6; at least 60% of drafts accepted with no or light edits by week 6.
- **Guardrails:** CSAT not below 78%; no reply with a wrong shipment status sent to a customer.
- **Kill criterion:** draft accuracy under 80% on the golden set at the end of week 3 means stop or change approach.
- **Milestones:** week 1, access granted and security review under way; week 2, one real ticket flows end to end to a draft in a test view, and Priya and Kunal review drafts in a test queue; week 3, drafts live for 40 agents and kill check; week 6, metrics against baseline and readout.
- **Responsibilities:** Meera Iyer (champion, decisions); Anil Desai (access); Fatima Sheikh (security review); Priya Menon and Kunal Shah (golden set and draft review); Aster FDE (build, evaluation, weekly update); Vikram Rao (commercial terms).
- **Assumptions:** read-only HelpDesk Cloud and TrackOne API access by day 5 (Anil Desai); security review started by day 3 with the data-flow diagram (Fatima Sheikh); two hours a week from each team lead (Meera Iyer).
- **Risks and dependencies:** security review takes longer than two weeks (risk; mitigation: diagram on day 2, weekly check-in); messy status values in TrackOne (risk; mitigation: map statuses in week 1); pilot must finish before the festive change freeze (dependency; owner Anil Desai).
- **Sign-off:** Meera Iyer (VP Customer Support) and Rajesh Nair (COO), in writing.

**CR-01 (summary)**

> Raised by Meera Iyer, week 2. Request: answer WhatsApp messages. Cost: a messaging provider, a new data flow for Fatima to review, a change-board slot; about two to three weeks. Impact: the week-6 readout would move to about week 8 or 9, close to the festive freeze. Options: (1) add it and move the readout; (2) keep it for phase two, after the readout (recommended); (3) swap it in for Hindi drafts (not recommended: many customers write in Hindi or mix Hindi and English). Decision: pending, for Monday's check-in with Meera.
