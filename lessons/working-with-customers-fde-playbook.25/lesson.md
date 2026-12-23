# Writing for executives: the one-page update

Rajesh Nair, Saffron Freight's COO, reads your pilot update on his phone between two meetings. He will give it about two minutes. If the first lines say "This week we configured the webhook retry policy and refactored the status mapper", he stops reading and still doesn't know whether the pilot is on track or what you need from him. An executive update is written for that reader: the answer first, the numbers, the risks, the decision.

## Bottom line up front

**Bottom line up front** (often shortened to BLUF) means the first two or three lines carry the whole message: the status, what it means, and what you need. Everything below is support for someone who wants detail.

> **Status: Amber.** Passed the week-3 kill check (86% against the 80% line), but draft accuracy and acceptance are below the path to the week-6 targets, and database access slipped a week. **Decision needed from Meera by Tuesday (week 4):** approve one hour a week of each team lead's time to sample drafts by hand until access arrives.

If Rajesh reads only that, he knows where things stand and what is being asked.

## Numbers against baseline and target, not activity

Executives care about outcomes. Show the agreed metrics with the baseline and the target, so each number has meaning:

| Metric | Baseline | Week 3 | Target (week 6) |
|---|---|---|---|
| Median WISMO handling time (pilot agents) | 9.0 min | 7.4 min | 6 min |
| Draft accuracy, golden set | n/a | 86% | 90% (kill: under 80% at week 3) |
| Drafts accepted with no or light edits | n/a | 52% | 60% |
| CSAT (guardrail) | 78% | 78% | not below 78% |
| Wrong status sent to a customer (guardrail) | n/a | 0 (1 caught by an agent) | 0 |

"We processed 3,000 drafts" is activity. "Handling time fell from 9.0 to 7.4 minutes against a target of 6" is an outcome.

## Risks with owners, and decisions with dates

List only the risks that could change the result, each with an owner and what is being done. Then the decisions you need, each with who decides and by when:

- **Risk**: read-replica access is a week late (owner Anil Desai; masked view being built with Fatima Sheikh's team).
- **Decision**: team-lead time for manual sampling, Meera Iyer, by Friday.

A decision without a date tends not to be made.

## Plain words, details in an appendix

- No jargon: "the database copy we use for measurement", not "the PostgreSQL read replica with a masked view".
- No architecture unless asked.
- Short sentences and bullets; one page.
- Put the details (tables, logs, method) in an appendix or a link for those who want them.

## An honest status colour

Use **green** (on track for the agreed targets), **amber** (at risk; a plan exists and may need help) or **red** (off track; a decision or change is needed). Define them once and use them the same way every week.

The common failure is "green until it's red": reporting green week after week to look good, then jumping to red just before the deadline. That destroys trust, because the reader learns your green means nothing. Amber is not a failure; it is an early warning that gives the executive time to help. At week 3, Saffron is amber, even though the kill criterion was passed, because two metrics are below the path to their targets and a dependency slipped.

## The four blocks

A one-page update has four blocks:

1. **Headline**: status colour, one sentence on what it means, the ask.
2. **Metrics**: against baseline and target.
3. **Risks and decisions**: owners and dates.
4. **Next steps**: the two or three things that happen before the next update.

## Try it

1. Take a project you are working on now.
2. Write a three-line headline with a status colour and one ask with a date.
3. Add a metric table with baseline, current and target.
4. Read it in two minutes on your phone. If the ask isn't clear, rewrite the headline.

## Common mistakes

- Burying the ask at the bottom, or leaving it out.
- Long paragraphs of activity instead of outcomes.
- Metrics with no baseline or target.
- A status colour chosen to please, not to inform.
- Technical terms the reader has to look up.

## Key terms

- **Bottom line up front (BLUF)**: putting the conclusion and the ask in the first lines.
- **Status colour**: green, amber or red, defined once and used honestly.
- **Baseline**: the value of a metric measured before the pilot.
- **Appendix**: supporting detail placed after the main message.
