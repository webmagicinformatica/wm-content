# Estimating, timeboxing and handling scope creep

"How long will it take?" is the question every customer asks, and the honest answer is rarely a single date. Then, two weeks into the pilot, come the small requests: "Could it also handle refund tickets?", "Can we add the Coimbatore team?", "It would be nice if it summarised the whole thread." Each one sounds like a day's work. Together, they eat the timeline. This topic covers how to estimate honestly, fix the time, and handle new requests without silent yeses.

## Estimate in ranges and milestones

A single date hides uncertainty. A range shows it.

- Weak: "The pilot will be live on 14 March."
- Better: "First drafts in agents' hands in two to three weeks, depending on when tracking-data access arrives."

Name the **biggest unknowns** next to every estimate. In customer work they are almost always the same:

- **Access**: accounts, API credentials, network rules.
- **Data quality**: missing fields, free-text statuses, duplicates.
- **Approvals**: security review, change boards, legal sign-off.

Estimate in **milestones**, each describing something that will be true, not an activity:

| Milestone | What is true at the end |
|---|---|
| Week 2 | Access granted; one real ticket flows from HelpDesk Cloud to a draft in a test view |
| Week 3 | Drafts for WISMO tickets reach the 40 pilot agents; kill-criterion check on the golden set |
| Week 6 | Metrics measured against baseline; readout with a go, extend or stop recommendation |

## Timebox: fix the time, flex the scope

A **timebox** is a fixed period of time. In a pilot, the end date and the team are fixed; what changes is how much gets done. If something takes longer than planned, you cut or defer scope, rather than moving the readout.

Why fix the time?

- The customer can plan around a known decision date.
- Stakeholders stay engaged; open-ended pilots lose their sponsors.
- It forces the question "what matters most?" early, while there is still time to act on the answer.

Keep a short, ordered list of what is in each milestone, so when you must cut, you cut from the bottom.

## A simple change process

New ideas during a pilot are a good sign: people are engaged. The danger is absorbing them silently. Use a light change process:

1. **Write the request down**: who asked, what, why.
2. **Say what it costs**: time, people, access or approvals it needs, and what it would push out.
3. **Let the customer choose**: add it and move something out, defer it to phase two, or drop it.
4. **Record the decision** in the scope's change log.

```text
CHANGE REQUEST CR-02                      Raised by: Kunal Shah, team lead
Request:   Also draft replies for refund-status tickets.
Why:       His team also answers refund-status questions every day.
Cost:      Needs read access to the payments system and a security review
           addition; about 1.5 to 2 weeks of work.
Impact:    Pushes golden-set expansion and agent training past week 6,
           so the readout would slip about two weeks.
Options:   A) Add it and move the readout to week 8.
           B) Keep for phase two (recommended).
           C) Swap it for the Hindi drafts (not recommended: many
              customers write in Hindi or mix Hindi and English).
Decision:  B, agreed by Meera Iyer in week 3, by email.
```

## When the estimate itself slips

Even good estimates slip. When one does, say so as soon as you know, not at the milestone:

- **What happened**: "TrackOne API credentials arrived on day 9, not day 5."
- **The impact**: "First drafts reach agents in week 4, not week 3."
- **Options**: cut Hinglish (mixed Hindi and English) drafts from the first release, or move the kill check by one week. (Hindi-first queues written in Devanagari are not in the pilot: they were not tested and would need their own golden-set check.)
- **Your recommendation**, and the decision you need, with a date.

Early bad news with options is a planning problem. Late bad news is a trust problem.

## Saying no well

Two phrases cover most situations:

- **"Yes, and here is what moves."** You accept the request and show the trade-off.
- **"Not in this pilot, and here is where it goes."** You decline for now and name the place it will live: phase two, the product roadmap, or another team.

Both keep the relationship warm and the timeline honest. Neither promises a date your product team has not agreed.

## Try it

1. Take a task you estimated recently as a single date.
2. Rewrite it as a range, with its two biggest unknowns.
3. Split it into three milestones that each describe something that will be true.
4. Write one change request for a "small" extra someone asked for, with cost and options.

## Common mistakes

- **Quoting the happy path**: an estimate that assumes access arrives on day one.
- **Absorbing requests to look helpful**: each one is small; together they sink the pilot.
- **Letting "small" changes skip the process**: if it changes scope, it gets written down.
- **Moving the end date instead of cutting scope**, until the pilot has no end.

## Key terms

- **Timebox**: a fixed period of time; scope adjusts to fit it.
- **Milestone**: a point in the plan defined by what will be true.
- **Scope creep**: the slow growth of a project through unplanned additions.
- **Change request**: a written request to change scope, with its cost and options.
