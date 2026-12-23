# The executive readout: go, extend or stop

Six weeks ago, Saffron Freight's COO agreed to a pilot. Now he has thirty minutes in his calendar called "Pilot readout". He does not want a tour of features. He wants to leave the room knowing what to do next, who does it and by when.

## The one question

An executive readout answers one question: **do we go to production, extend the pilot, or stop?**

| Outcome | When it fits | What you ask for |
|---|---|---|
| **Go** | Success metrics met or nearly met, guardrails held, a business case that stands | Budget, owners and a rollout plan |
| **Extend** | Promising but not proven: a metric is close, a key risk is untested, or the data is too thin | A short, specific extension with its own exit test |
| **Stop** | Kill criteria triggered, or the value is too small for the cost | Agreement to stop, and what you learned |

Everything in the readout exists to support that decision. If a slide does not help the decision, cut it or move it to an appendix.

## An eight-slide structure

1. **The problem and the goal.** In the customer's words, with the baseline. "WISMO tickets took a median of 9 minutes; the goal was 6."
2. **What we built.** One slide, one picture: the assistant reads the ticket, checks TrackOne, drafts a reply, and the agent approves.
3. **Results against the success metrics.** A table of target versus actual, with a plain met or not met for each.
4. **Guardrails and kill criteria.** What had to stay safe, and whether it did.
5. **What we learned.** Surprises, the incident and how it was handled, what users said.
6. **The business case.** Conservative and expected value, costs and assumptions.
7. **The recommendation.** Go, extend or stop, with the reasons and conditions.
8. **The plan and the asks.** Phases, owners, dates and the decisions you need today.

## A worked example: Saffron Freight

The results slide compares each number with what was agreed in the scope document:

| Metric | Target | Week 6 | Status |
|---|---|---|---|
| Median WISMO handling time | 6 minutes (from 9) | 6.5 minutes | Narrowly missed |
| Draft accuracy on the golden set | at least 90% | 92% | Met |
| Drafts accepted with no or light edits | at least 60% | 68% | Met |
| CSAT (guardrail) | not below 78% | 79% | Held |
| Wrong status sent to a customer (guardrail) | none | none; two caught by agents | Held |
| Kill criterion: accuracy under 80% at week 3 | not triggered | not triggered | Clear |

Notice the first row. The handling time improved by 2.5 minutes but missed the target by half a minute. Say so on the slide, in those words. Do not round 6.5 down, and do not bury it at the bottom.

A reasonable recommendation is **go, in phases, with conditions**:

- **Phase one**: all WISMO agents in Pune, with agent approval of every draft kept in place.
- **Condition**: re-measure the median handling time after four more weeks; the target stays 6 minutes.
- **Condition**: alerts on unknown TrackOne status values, after the week-five incident (change CHG-4471) that changed the status format; the status-code normalisation added then stays in place.
- **Later**: Coimbatore and Hindi-first queues (replies in Devanagari script) only after their own golden-set check. Hinglish and mixed replies were already part of the Pune pilot.

"Extend" would also be defensible if the team believed the time saving was not yet stable. What matters is that the reasons are written down and match the evidence.

## Use the kill criteria honestly

The kill criteria were agreed before the pilot started, precisely so nobody could argue about them afterwards. Use them the same way when the news is bad. If accuracy had been under 80% at week 3, the honest recommendation would have been to stop or change the approach, and the readout would say so.

Recommending "stop" when the criteria were not met protects your credibility. The next time you say "go", people believe you.

## Pre-wire the readout

**Pre-wiring** means walking key people through the readout before the meeting, one at a time. For Saffron, that is Meera Iyer (the champion), Anil Desai for the IT plan and Fatima Sheikh for the security conditions.

- Nobody hears a surprise in front of their boss.
- You learn objections early and can answer them on the slide.
- The champion can say "I've seen this, and I support it" in the meeting.

## End with a written decision

Close the meeting by stating the decision, the owners and the dates aloud, then send them in writing the same day:

> Decision (Saffron Freight pilot readout): go, phase one, Pune WISMO agents. Owners: Meera Iyer (rollout), Anil Desai (production access), Vikram Rao (contract). Next check: median handling time after four weeks.

Add it to the decision record you have kept since the start.

## Try it

1. Take any project result you know, at work or in your studies.
2. Write the eight slide titles and one line under each.
3. Make the results slide a table with target, actual and status, and mark any target you missed.
4. Write a recommendation with two conditions, and a one-paragraph decision email.
5. Nothing was created outside your notes, so there is nothing to clean up.

## Common mistakes

- **A feature tour instead of a decision.** The executive leaves without knowing what you want.
- **Hiding a missed target.** It will be found, and then every other number is doubted.
- **No pre-wiring.** The champion hears bad news for the first time in front of the COO.
- **No written decision.** A week later, three people remember three different outcomes.

## Key terms

- **Executive readout**: the meeting at the end of a pilot where leaders decide what happens next.
- **Go, extend, stop**: the three outcomes of a readout.
- **Kill criteria**: conditions agreed in advance that mean the pilot should stop or change approach.
- **Pre-wiring**: briefing key people one by one before a decision meeting.
- **Decision record**: a short written note of a decision, its owner, date and reasons.
