# Writing the pilot scope document

In week four, the COO says: "I assumed the pilot would also cover the Coimbatore team." The VP says: "I thought it would send replies automatically by now." Neither is unreasonable. Neither was ever written down. A one-page pilot scope document, signed before the build, turns those moments from arguments into a quick look at a page.

## What the scope document is, and isn't

The scope document is the **technical and outcome agreement** for the pilot: what will be built, for whom, how success is judged and who does what. It is not the contract. Price, payment and legal terms stay with your account team and the customer's procurement and legal teams. Keep the two separate, so a scope change doesn't reopen the contract and a price question doesn't stall the build.

## The sections

Aim for one or two pages. Every section is short.

| Section | What it says |
|---|---|
| **Problem statement** | The agreed problem, with numbers, from discovery |
| **Goal** | The one result the pilot must show |
| **In scope** | Users, ticket types, channels, systems, languages |
| **Out of scope** | What the pilot will not do, stated plainly |
| **Success metrics and kill criteria** | Baselines, dated targets, guardrails, stop conditions |
| **Timeline and milestones** | What is true at the end of each phase |
| **Responsibilities** | Who does what on each side, including data and access owners |
| **Assumptions** | What you rely on, written so it can be checked |
| **Risks and dependencies** | What could go wrong and what you wait on |
| **How decisions are made** | Who decides, how changes are requested |

## Out of scope is the most useful line

Most later arguments are about something one side assumed was included. An explicit **out of scope** list stops them before they start. Write it in plain words:

- No replies sent to customers without an agent's approval.
- No ticket types other than "where is my shipment?".
- No WhatsApp or phone channel.
- No agents outside the Pune pilot group.

Out of scope does not mean never. It means not in this pilot. Many items move to a phase-two list.

## Assumptions you can check

Vague assumptions are useless: "Saffron will provide data." Checkable assumptions have an owner and a date:

- "Saffron provides read-only API access to HelpDesk Cloud by day 5 (owner: Anil Desai)."
- "Two team leads give 2 hours a week to review drafts (owner: Meera Iyer)."

When an assumption fails, you know at once, and you know whom to talk to.

## RAID starts here

**RAID** stands for risks, assumptions, issues and dependencies. The scope document holds the first version. From then on, keep a RAID log and update it every week: a risk becomes an issue when it happens; a dependency closes when it is delivered.

## Get written sign-off

Agreement in a meeting is not sign-off. Send the document and ask for written approval from:

- the **champion**, who will drive the work, and
- the **economic buyer**, who owns the budget and the final decision.

An email reply saying "Approved" is enough in many companies; some use a signature or a ticket. Ask what their process is.

## Worked example: Saffron Freight scope (summary)

Saffron Freight is a fictional Indian logistics company; you are an FDE at Aster AI, a fictional AI platform vendor.

```text
PILOT SCOPE: WISMO drafting assistant            v1.0, signed off

Problem   ~45% of ~60,000 tickets/month are WISMO; median 9 min;
          agents search 2-3 systems.
Goal      Agents answer WISMO tickets faster with correct status.
In scope  40 agents in Pune; WISMO tickets by email and web chat;
          English and Hindi; drafts for agent approval.
Out       Auto-send; other ticket types; WhatsApp; Coimbatore.
Metrics   Median 9 -> 6 min by week 6; accuracy >= 90%; >= 60% drafts
          accepted. Guardrails: CSAT >= 78%; no wrong status sent.
Kill      Accuracy < 80% on the golden set at end of week 3.
Milestones Wk 1 access; wk 2 first draft end to end; wk 3 kill check;
          wk 6 readout.
Owners    Saffron: Meera (champion), Anil (access), Fatima (security).
          Aster: FDE (build), Vikram (commercial).
Assumes   HelpDesk Cloud and TrackOne read access by day 5.
Sign-off  Meera Iyer (VP Support), Rajesh Nair (COO), in writing.
```

## Try it

1. Take a project you know and write its one-page scope with the sections above.
2. Write at least four out-of-scope lines.
3. Rewrite every assumption so it has an owner and a date.
4. Ask a colleague to find one thing that is ambiguous, and fix it.

## Common mistakes

- **No out-of-scope list**, so every new idea seems included.
- **Assumptions with no owner or date**, so nobody notices when they fail.
- **Verbal sign-off**: "we agreed in the meeting" is not a record.
- **Mixing price into the scope**, which drags the build into commercial talks.

## Key terms

- **Pilot scope document**: the agreed technical and outcome plan for a pilot.
- **Out of scope**: what the pilot explicitly will not do.
- **RAID**: risks, assumptions, issues and dependencies.
- **Sign-off**: written approval of the document by the champion and the economic buyer.
