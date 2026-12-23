# Lab: Write the weekly status update and RAID log

**Goal:** turn a week of messy notes into a one-page weekly update with an honest status colour, a RAID log with owners and dates, and a decision record for the COO's new request.

**Where and cost:** your private `fde-playbook` folder of Markdown documents (or a private GitHub repository). About 25 minutes. Nothing to install and nothing to pay.

**Before you start:** continue in your `fde-playbook` folder from the demo lab; keep your pilot scope document open. Saffron Freight, Aster AI, HelpDesk Cloud, TrackOne and every person here are fictional, and all numbers are synthetic.

## Your notes from week 3

It is Friday of pilot week 3. The weekly meeting with Meera Iyer, Priya Menon, Kunal Shah and Anil Desai has just ended. Rajesh Nair, the COO, joined for the last ten minutes. These are your raw notes.

**Progress**

- Milestone met: drafts went live for all 40 pilot agents in Pune on Monday. Slice 2 (every WISMO status, delay notices and policy snippets) is in production.
- Kill-criterion check done on Wednesday: draft accuracy on the 150-ticket golden set is 86%. Above the 80% kill line, below the 90% week-6 target.
- Weak spots from the golden set: delay wording (agents edit it most) and split shipments.
- One draft for a split shipment gave only the first box's status. An agent caught it; it was not sent. Fix planned for week 4, with three new golden-set cases.

**Metrics (pilot agents, week 3)**

- Median WISMO handling time: 7.4 minutes (baseline 9.0, from HelpDesk Cloud timestamps; target 6 by week 6).
- Drafts accepted with no or light edits: 52% (target 60%).
- CSAT: 78% (guardrail: not below 78%; baseline 78%).
- Wrong status sent to a customer: 0.

**Access**

- In week 1 you asked Anil for read-only access to the TrackOne read replica, to measure live draft accuracy automatically (compare each draft's status with TrackOne's status history at the time of the ticket). Anil had said end of week 3.
- Today Anil said it will be end of week 4: Fatima Sheikh's team wants a masked view that hides customer names and phone numbers first. Fatima agrees the view is the right control.
- Without it, live accuracy is checked by hand. Priya and Kunal could each sample 25 drafts a week (about an hour each), but that is on top of the 2 hours a week each already gives the pilot. Meera has not agreed yet.
- The week-6 readout needs at least two weeks of live accuracy data.

**Requests and decisions**

- Kunal asked again for refund-status tickets. Meera Iyer already decided this by email on Tuesday of week 3: deferred to phase two (needs a payments-system connection). Not written down yet.
- Rajesh, at the end of the meeting: "Can it also reply on WhatsApp? Half our sellers' customers write to us there." WhatsApp is out of scope in the signed pilot scope. Saffron has no WhatsApp channel connected to HelpDesk Cloud. Meera raised the same idea in week 2 and it was logged as a change request. Adding it now would need a new channel connection, a security review with Fatima's team and, at your estimate, about three extra weeks. Whether Aster AI's product supports WhatsApp as a channel is a question for Lena Fischer (product manager); don't promise anything. Rajesh agreed with Meera at the meeting: not in this pilot; bring the options to the week-6 readout.

**Other**

- Assumption from the scope: each team lead gives 2 hours a week. So far true, but Priya says festive-season volumes start after the pilot and her time will be tighter.
- Saffron's change board meets on Thursdays; the split-shipment fix only touches Aster AI's code and does not need it.
- Next week: split-shipment fix, delay wording, Thursday pilot review demo for Rajesh.

## Step 1: Write the one-page update

1. Create `08-weekly-update.md` with the heading `# Saffron Freight pilot: weekly update, week 3`.
2. **Headline** (three lines at most): status colour, what it means, and the decision you need with who and by when.
3. **Metrics**: a table with Metric, Baseline, Week 3, Target. Include the two guardrails.
4. **Risks and issues**: the two or three that could change the result, each with an owner.
5. **Decisions needed**: who decides and by when. **Decisions made**: one line each, linking to decision records.
6. **Next steps**: the three things that happen before next Friday, with owners.
7. Keep it to one page, in plain words. Put any detail in a line at the end: "Full RAID log: `08-raid-log.md`".

## Step 2: Write the RAID log

1. Create `08-raid-log.md` with a table: **ID**, **Type**, **Description**, **Impact**, **Owner**, **Next action**, **Date**, **Status**.
2. Add at least two risks, two assumptions, one issue and two dependencies from the notes.
3. Give each item an owner from the notes (a named person, not "Saffron" or "IT") and a date.

## Step 3: Write the decision records

1. Create `08-decisions.md`.
2. Write a decision record for Rajesh's WhatsApp request: number, title, date, decided by, context, decision, options rejected, consequences, follow-up with owner and date.
3. Write the refund-status decision as a record too; Meera agreed it by email on Tuesday but it was never written up.

## Check your work

- [ ] The update's first lines give the status colour, what it means and the ask, with who decides and by when.
- [ ] Metrics are shown against baseline and target, including both guardrails.
- [ ] The status colour is honest for the facts in the notes, and the update explains why.
- [ ] The RAID log has at least two risks, two assumptions, one issue and two dependencies, each with an owner and a date.
- [ ] The decision record for WhatsApp says what, who, why, what was rejected and the follow-up, and promises no product dates.

## Clean up

Nothing to clean up. Keep all three documents: the executive readout lab builds on the RAID log and the decision records.

## Model answer

### Weekly update (model)

> **Status: Amber.** Drafts are live for all 40 agents and the week-3 kill check passed (86% against the 80% line), but accuracy and acceptance are below the path to the week-6 targets, and access to the database copy we need for measurement has slipped a week.
> **Decision needed from Meera Iyer by Tuesday (week 4):** approve one extra hour a week for Priya and Kunal to check 25 live drafts each until that access arrives, so the week-6 readout has two weeks of live accuracy data.

| Metric | Baseline | Week 3 | Target (week 6) |
|---|---|---|---|
| Median WISMO handling time | 9.0 min | 7.4 min | 6 min |
| Draft accuracy, golden set | n/a | 86% | 90% (kill: under 80%, passed) |
| Drafts accepted, no or light edits | n/a | 52% | 60% |
| CSAT (guardrail) | 78% | 78% | not below 78% |
| Wrong status sent (guardrail) | n/a | 0 (1 caught by an agent) | 0 |

**Why amber:** CSAT is exactly at its guardrail, accuracy needs 4 more points and acceptance 8 more in three weeks, and the measurement access is late. There is a plan for each.

**Risks and issues**

- Access to the masked database copy is now end of week 4 (owner Anil Desai, with Fatima Sheikh's team).
- Accuracy may not reach 90%: fixes for split shipments and delay wording in week 4 (owner: Aster FDE).

**Decisions made this week:** D-03 refund-status tickets deferred to phase two (Meera Iyer); D-04 WhatsApp not in this pilot, options at the week-6 readout (Rajesh Nair with Meera Iyer).

**Next steps:** split-shipment fix and three new golden-set cases (Aster FDE, Wednesday); delay-wording update tested on the golden set (Aster FDE, Wednesday); pilot review demo for Rajesh (Meera Iyer and Aster FDE, Thursday).

Full RAID log: `08-raid-log.md`. Decisions: `08-decisions.md`.

### RAID log (model)

| ID | Type | Description | Impact | Owner | Next action | Date | Status |
|---|---|---|---|---|---|---|---|
| R1 | Risk | Draft accuracy stays under 90% by week 6 | Quality target missed at readout | Aster FDE | Fix split shipments and delay wording; re-run golden set | Wed, week 4 | Open |
| R2 | Risk | CSAT drops below the 78% guardrail | Guardrail breached; possible stop | Meera Iyer | Team leads review CSAT comments on pilot tickets weekly | Fri, week 4 | Open |
| R3 | Risk | Team leads' time gets tighter as volumes rise | Fewer golden-set reviews and manual checks | Meera Iyer | Confirm time for weeks 4-6 | Tue, week 4 | Open |
| A1 | Assumption | Each team lead gives 2 hours a week | Golden-set reviews and draft checks | Meera Iyer | Reconfirm for weeks 4-6 | Tue, week 4 | Holding so far |
| A2 | Assumption | Two weeks of live accuracy data is enough for the readout | Readout evidence | Aster FDE | Agree with Meera at the week-4 meeting | Fri, week 4 | Open |
| I1 | Issue | Read-replica access slipped from end of week 3 to end of week 4 | Live accuracy not measured automatically | Anil Desai | Masked view built and access granted | Fri, week 4 | Open |
| D1 | Dependency | Masked view of the TrackOne read replica | Needed before access in I1 | Fatima Sheikh | Approve the view design | Wed, week 4 | Open |
| D2 | Dependency | Product answer on WhatsApp as a channel | Options for the readout | Lena Fischer (via Aster FDE) | Written answer on what the product supports | Fri, week 5 | Open |

### Decision record (model)

```text
D-04: WhatsApp replies are not part of the six-week pilot
Date: Friday, week 3 weekly meeting
Decided by: Rajesh Nair (COO), with Meera Iyer (VP Customer Support)
Context: Rajesh asked whether the assistant can also reply on WhatsApp.
  WhatsApp is out of scope in the signed pilot scope, and Saffron has no
  WhatsApp channel connected to HelpDesk Cloud. Meera raised the same idea
  in week 2 (logged as a change request).
Decision: Not in this pilot. The options, effort and risks will be presented
  at the week-6 readout as a phase-two candidate.
Options rejected: add it now (new channel connection, security review with
  Fatima Sheikh's team, about three extra weeks; would delay the readout and
  mix two channels in one measurement).
Consequences: the pilot stays on email and web chat; WhatsApp messages are
  handled as today.
Follow-up: Aster FDE asks Lena Fischer what Aster AI's product supports, by
  Friday of week 5. No product dates promised to Saffron.
```

```text
D-03: Refund-status tickets deferred to phase two
Date: Tuesday, week 3 (Meera Iyer, by email); recorded Friday, week 3
Decided by: Meera Iyer
Context: Kunal Shah asked for refund-status tickets; they need a connection
  to the payments system, which is not in the pilot scope.
Decision: Not in this pilot; listed as a phase-two option for the readout.
Options rejected: add now (new integration and security review).
Consequences: agents handle refund-status tickets as today.
```
