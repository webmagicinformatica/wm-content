# Running the weekly cadence: status updates, RAID logs and decision records

In week 5 of the Saffron Freight pilot, Kunal Shah asks: "Who agreed that refund-status tickets were left out? My agents keep asking for them." If the answer is "I think Meera said so on a call", you are about to have a long argument. If the answer is "Decision record 3, week 3: Meera Iyer decided to defer refund-status tickets to phase two, because they need a new system connection; here it is", the conversation takes one minute. A steady weekly rhythm of meetings, written updates, a RAID log and decision records is what makes that possible.

## The weekly meeting

Hold one meeting a week, at the same time, with the same agenda:

1. Progress against milestones (week 3: drafts live for 40 agents; week 6: readout).
2. Metrics against baseline and target.
3. Risks and issues from the RAID log: new, changed, closed.
4. Decisions needed, and who makes them.
5. Next steps with owners.

For Saffron: Meera Iyer (chair), Priya Menon and Kunal Shah, Anil Desai when access or systems are on the agenda, and you. Thirty minutes is usually enough when the agenda is fixed and the RAID log is updated before the meeting, not during it.

## The written update, the same day

Send the one-page update the same day: headline and status colour, metrics, risks and decisions, next steps. Send it to the people who were in the meeting and to those who weren't but need to know (Rajesh Nair, Fatima Sheikh when security items are open). The written update is the record; the meeting is where things are discussed.

## The RAID log

A **RAID log** is one table that holds four kinds of item. Each has an owner and a date, and the whole log is reviewed every week.

| Type | Meaning | Saffron example | Owner | Date |
|---|---|---|---|---|
| Risk | Something that might happen and would hurt | Acceptance rate stays under 60% because agents distrust drafts for delayed shipments | You (FDE) | Review week 4 |
| Assumption | Something you believe but haven't confirmed | Team leads can each give 2 hours a week | Meera Iyer | Confirm week 3 |
| Issue | A problem happening now | Read-replica access slipped one week | Anil Desai | New date end of week 4 |
| Dependency | Something you need from someone else | Masked database view from Fatima Sheikh's team | Fatima Sheikh | End of week 4 |

Write each item so someone else can act on it: what, the impact if it goes wrong, the owner, the next action and the date. When a risk happens, it becomes an issue; when an assumption turns out false, it usually becomes a risk or an issue. Close items explicitly, with the date and how they closed, instead of deleting them.

A RAID log nobody reads is a waste. Keep it short, put the changes since last week at the top of the meeting, and link it from every weekly update.

## Decision records

A **decision record** is a short note written when a decision is made. It answers the questions people will ask later:

```text
Decision 3: Refund-status tickets deferred to phase two
Date: decided Tuesday, week 3, by email;
  recorded at the Friday weekly meeting
Decided by: Meera Iyer (VP Customer Support)
Context: Kunal Shah asked for refund-status tickets. They need a
  connection to the payments system, which is not in the pilot scope.
Decision: Not in this pilot. Listed as a phase-two option for the
  week-6 readout.
Options rejected: add now (needs a new integration and security
  review; would delay the readout by about two weeks).
Consequences: agents handle refund-status tickets as today.
```

Number the records, keep them in one place next to the scope document, and link them from the update of the week they were made. Decisions made in a chat thread get lost; copy them into a record the same day.

## Keep your own team informed

The cadence is not only for the customer. Your own company needs to know too:

- **Account** (Vikram Rao): anything that touches the contract, the price or a renewal.
- **Product** (Lena Fischer): requests and gaps that may matter to other customers, such as WhatsApp or a configurable status mapping.
- **Support**: open incidents and who is on call.

A short internal note each week, or the customer update forwarded with two lines of context, is usually enough.

## Try it

1. Start a RAID log for something you are working on, with at least one item of each type, an owner and a date.
2. Write one decision record for a recent decision, including the options that were rejected.
3. Write the agenda for a 30-minute weekly meeting using the five points above.

## Common mistakes

- Meetings with no notes, so nothing is recorded.
- A RAID log that is updated once and never read again.
- Items with no owner or date.
- Decisions made in chat or on calls and never written down.
- Forgetting to tell your own account and product teams.

## Key terms

- **Cadence**: a fixed rhythm of meetings and updates.
- **RAID log**: a list of risks, assumptions, issues and dependencies, each with an owner and a date.
- **Decision record**: a short note of what was decided, by whom, why, and what was rejected.
- **Issue**: a problem happening now, as opposed to a risk, which might happen.
