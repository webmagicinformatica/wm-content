# Lab: Write the executive readout and business case

**Goal:** turn the Saffron Freight pilot results into a one-page business case with a conservative and an expected value, then write an eight-slide executive readout that ends with a clear recommendation: go, extend or stop.

**Where and cost:** your private `fde-playbook` folder of Markdown documents on your computer (or a private GitHub repository). About 35 minutes. Nothing to install and nothing to pay.

**Before you start:** continue in your `fde-playbook` folder from the earlier labs, and keep your scope document (`03-pilot-scope.md`) open for its success metrics and kill criteria. Saffron Freight, Aster AI and every person here are fictional, and all figures are made up for the exercise. Use a calculator or a spreadsheet for the sums, and check each one twice.

## The case material

**The pilot.** An assistant drafts replies to "where is my shipment?" (WISMO) tickets in HelpDesk Cloud, using shipment status from TrackOne. Agents approve or edit every draft; nothing is sent automatically. 40 agents in Pune, 6 weeks.

**Saffron's volumes and costs (from Saffron).**

| Figure | Value | Source |
|---|---|---|
| Support tickets per month | about 60,000 | Saffron's HelpDesk Cloud data |
| Share that are WISMO | about 45% | Saffron's data, confirmed in your profiling lab |
| Loaded cost of an agent hour | ₹450 | Saffron's finance team |
| Support agents | about 300, in Pune and Coimbatore | Meera Iyer |
| Share of tickets handled in Pune | about 60% (about 180 agents) | Meera Iyer |

**Agreed success metrics, guardrails and kill criterion (from the scope document).**

- Median WISMO handling time from 9 minutes to 6 minutes by week 6.
- Draft accuracy at least 90% on the golden set.
- At least 60% of drafts accepted with no or light edits.
- Guardrails: CSAT not below 78%; no reply with a wrong shipment status sent to a customer.
- Kill criterion: draft accuracy under 80% on the golden set at the end of week 3 means stop or change approach.

**Measured results.**

| Measure | Baseline | Week 3 | Week 4 | Week 6 |
|---|---|---|---|---|
| Median WISMO handling time | 9 minutes | 7.4 minutes | 7.1 minutes | 6.5 minutes |
| Draft accuracy (golden set of 150 redacted tickets) | not applicable | 86% | 88% | 92% |
| Drafts accepted with no or light edits | not applicable | 52% | 58% | 68% |
| CSAT | 78% | 78% | 78% | 79% |
| Wrong status sent to a customer | not applicable | none | none | none (two caught by agents before sending) |

The handling times are measured from HelpDesk Cloud timestamps, ticket opened to reply sent, so they include the agent's time to read and edit the draft.

**Costs for the full rollout, Pune and Coimbatore, at full WISMO volume (illustrative, from Vikram Rao, Aster AI's account executive, and Anil Desai, Saffron IT).**

| Cost | Per month | One-time |
|---|---|---|
| Aster AI platform usage for about 27,000 drafts | ₹1,20,000 | |
| Integration upkeep by Saffron IT (40 hours at ₹900) | ₹36,000 | |
| Quality spot checks and monthly golden-set re-run by team leads (30 hours at ₹600) | ₹18,000 | |
| Aster AI support plan | ₹25,000 | |
| Integration hardening and rollout (Aster AI services) | | ₹2,00,000 |
| Training 300 agents for one hour at ₹450 | | ₹1,35,000 |

**Field notes from the pilot.**

- Week 5, Monday: change CHG-4471 (a TrackOne upgrade, approved by Saffron's Thursday change board) changed the format of multi-word status codes (`IN_TRANSIT` became `in-transit`). From 07:58 to 11:40, 112 of 214 drafts (52%) said "status unknown". It was handled as a SEV2 incident; the fix normalises status codes (case and separators) before mapping them. No wrong status was sent.
- Agents say drafts save them two or three system look-ups per ticket. Sneha, who answers about a third of her tickets in Hindi, edits Hindi drafts more heavily.
- Kunal Shah, a sceptical team lead, now supports the pilot but wants refund-status tickets next. That was deferred to phase two.
- Pune agents' Hinglish and mixed Hindi-English tickets were in the pilot. Coimbatore and Hindi-first queues (replies in Devanagari script) were out of scope and have not been tested.

## Step 1: Do the sums

1. Create `09-business-case.md` in your `fde-playbook` folder with the heading `# Saffron Freight: WISMO drafting business case`.
2. Add `## Inputs` and copy the inputs into a table with a **Source** column. Mark each figure as **Saffron's**, **measured in the pilot** or **Aster AI's**.
3. Work out the WISMO tickets per month, the minutes saved per ticket (baseline minus week 6), and the hours saved per month.
4. Work out the expected monthly value at ₹450 an hour.

## Step 2: Build the two columns

1. Add `## Monthly value` with a table: rows for tickets counted, minutes saved, hours saved, value, monthly costs and net value; columns **Conservative** and **Expected**.
2. For the conservative column, count savings only on drafts that agents accepted (68% of WISMO tickets). Keep costs the same in both columns, because every WISMO ticket gets a draft. Label the table as the full rollout, which goes ahead only if Coimbatore passes its own check.
3. Add `## Phase one (Pune only)`: repeat the sums for Pune's share of the tickets. Scale the platform usage with volume and keep the other monthly costs the same; train only the Pune agents.
4. Add `## One-time costs and payback`: total the one-time costs and divide by the net monthly value for each column to get the payback period in months.
5. Add `## Assumptions` as a numbered list. Include at least: whose numbers are used; why the conservative column is lower; that you use the median saving as a cautious per-ticket estimate, while monthly totals strictly depend on the average saving (say whether you checked it); that Coimbatore and Hindi-first queues are untested; that saved time is capacity, not cash, until Saffron changes hiring, overtime or workload.
6. Add `## Value that isn't money` with two or three plain sentences backed by the field notes. Do not put a rupee value on them.

## Step 3: Write the readout outline

1. Create `09-exec-readout.md` with the heading `# Saffron Freight pilot: executive readout`.
2. Add eight `##` headings, one per slide: `1. Problem and goal`, `2. What we built`, `3. Results against success metrics`, `4. Guardrails and kill criterion`, `5. What we learned`, `6. Business case`, `7. Recommendation`, `8. Plan and asks`.
3. Under each heading write three to six bullets, the words that would go on the slide.
4. On slide 3, use a table with **Metric**, **Target**, **Week 6** and **Status**. Write the status in plain words (met, narrowly missed, held).
5. On slide 7, write the recommendation in one line (go, extend or stop), then the reasons and the conditions.
6. On slide 8, list the phases, the owner of each action at Saffron and Aster AI, the dates or weeks, and the decisions you need in the meeting.
7. At the end, add `## Pre-wiring` with the people you will brief before the meeting and what each needs to hear first.

## Step 4: Check the recommendation

1. Re-read the kill criterion in your scope document. Was it triggered at week 3? Write one sentence on slide 4 that says so.
2. Make sure the missed handling-time target appears on slide 3 in plain words, not rounded and not buried.
3. Check that the recommendation follows from the evidence: if you say "go", the conditions must cover the missed target and the week-5 incident; if you say "extend", say what the extension must prove and by when.
4. Go through the checklist below and fix any gap.

## Check your work

- [ ] The business case shows a conservative and an expected value with full costs subtracted.
- [ ] Every input is labelled with its source, and Saffron's own numbers are marked as theirs.
- [ ] Review time is handled: you explain that the measured handling time already includes it, and team leads' quality reviews appear as a cost.
- [ ] Assumptions are numbered and include capacity versus cash and the untested Coimbatore and Hindi-first queues.
- [ ] The full-rollout case is labelled as conditional on Coimbatore, and there is a phase-one (Pune) line.
- [ ] The readout has eight slides, and the results slide shows the 6.5-minute result against the 6-minute target honestly.
- [ ] The recommendation is go, extend or stop, with reasons and conditions, and it is consistent with the kill criterion.
- [ ] The plan names owners and dates, and the pre-wiring list names Meera Iyer first.

## Clean up

Nothing to clean up. Keep `09-business-case.md` and `09-exec-readout.md`: the handover lab and the capstone build on them.

## Model answer (key parts)

**The sums (full rollout, Pune and Coimbatore, conditional on Coimbatore passing its own check).**

| | Conservative | Expected |
|---|---|---|
| WISMO tickets counted per month | 18,360 (68% of 27,000) | 27,000 (45% of 60,000) |
| Minutes saved per ticket | 2.5 | 2.5 |
| Hours saved per month | 765 | 1,125 |
| Value at ₹450 an hour | ₹3,44,250 | ₹5,06,250 |
| Monthly running costs | ₹1,99,000 | ₹1,99,000 |
| **Net value per month** | **₹1,45,250** | **₹3,07,250** |
| One-time costs | ₹3,35,000 | ₹3,35,000 |
| Payback | about 2.3 months | about 1.1 months |

Checks: 27,000 x 2.5 = 67,500 minutes = 1,125 hours; 1,125 x 450 = 5,06,250. Monthly costs: 1,20,000 + 36,000 + 18,000 + 25,000 = 1,99,000. One-time: 2,00,000 + 1,35,000 = 3,35,000. Over a year, net value is about ₹17.4 lakh (conservative) to ₹36.9 lakh (expected) before the one-time costs.

**Phase one (Pune only), which is what the recommendation asks for.**

| | Conservative | Expected |
|---|---|---|
| WISMO tickets counted per month | 11,016 (68% of 16,200) | 16,200 (60% of 27,000) |
| Hours saved per month | 459 | 675 |
| Value at ₹450 an hour | ₹2,06,550 | ₹3,03,750 |
| Monthly running costs | ₹1,51,000 | ₹1,51,000 |
| **Net value per month** | **₹55,550** | **₹1,52,750** |
| One-time costs | ₹2,81,000 | ₹2,81,000 |
| Payback | about 5.1 months | about 1.8 months |

Checks: usage 60% of ₹1,20,000 = ₹72,000; monthly costs 72,000 + 36,000 + 18,000 + 25,000 = 1,51,000; one-time 2,00,000 + 180 agents x ₹450 = 2,81,000. Phase one is positive even in the conservative column, which is the case Rajesh is actually approving.

**Key assumption to state plainly.** 1,125 hours a month is capacity. It becomes cash only if Saffron hires fewer agents for the next festive peak, cuts overtime, or moves agents to work it currently cannot do.

**Slide 3, results.**

| Metric | Target | Week 6 | Status |
|---|---|---|---|
| Median WISMO handling time | 6 minutes (from 9) | 6.5 minutes | Narrowly missed (2.5 minutes saved) |
| Draft accuracy | at least 90% | 92% | Met |
| Accepted with no or light edits | at least 60% | 68% | Met |
| CSAT | not below 78% | 79% | Held |
| Wrong status sent | none | none; two caught by agents | Held |

**Slide 4.** Kill criterion (accuracy under 80% at week 3) not triggered: accuracy was 86% at week 3, then 88% at week 4.

**Slide 7, recommendation.** Go, in phases, with conditions.

- Reasons: accuracy and adoption targets met, both guardrails held, handling time improved by 2.5 minutes and fell steadily from 7.4 minutes at week 3 to 7.1 at week 4 and 6.5 at week 6, and the business case is positive even in the conservative column, both for phase one and for the full rollout.
- Condition 1: phase one covers all WISMO agents in Pune, with agent approval of every draft kept.
- Condition 2: re-measure median handling time four weeks into phase one; the target stays 6 minutes. If it does not improve, review the drafts that agents edit most heavily.
- Condition 3: alerts on unknown TrackOne status values and a runbook entry, from the week-5 incident (CHG-4471); the status-code normalisation stays in place.
- Condition 4: Coimbatore and Hindi-first (Devanagari) queues only after their own golden-set check; Hinglish and mixed replies in Pune were already in the pilot.

An "extend" recommendation is also acceptable if it says what the extension must prove (for example, a stable median at or below 6 minutes over four more weeks with the same 40 agents) and by when.

**Slide 8, asks.** Rajesh Nair: approve phase one and the budget. Anil Desai: production access and the monitoring alert. Vikram Rao: the production contract. Meera Iyer: rollout schedule and training dates for the Pune team leads.

**Pre-wiring.** Meera Iyer first (the recommendation and the missed target), then Anil Desai (the IT plan and upkeep hours), then Fatima Sheikh (production security conditions), then Kunal Shah (refund-status tickets in phase two).
