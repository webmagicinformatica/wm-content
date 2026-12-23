# Success metrics, baselines and kill criteria

At the end of a pilot, the COO asks one question: "Did it work?" If your answer is "agents generated 30,000 drafts and everyone liked it", you have a problem. That describes activity, not results. If your answer is "median handling time for status tickets fell from 9 to 6.5 minutes, accuracy stayed above 90%, and satisfaction held", you have a decision. The difference is decided before you write any code, when you agree the metrics.

## Three kinds of metric

A pilot needs at least one metric of each kind:

| Kind | What it tells you | Examples for a support pilot |
|---|---|---|
| **Business outcome** | Did the business result change? | Median handling time, cost per ticket |
| **Quality** | Is the AI's work good enough? | Accuracy on an evaluation set, agent edit rate |
| **Adoption** | Are people actually using it? | Share of agents using it, share of drafts accepted |

Each one alone can mislead. High accuracy with no adoption means nobody trusts it. High adoption with poor accuracy means errors are spreading. A better outcome with neither may be luck or seasonality.

## Measure the baseline first

A **baseline** is the value of a metric before the pilot starts, measured from the customer's own data. Without it, you cannot prove an improvement, however good the pilot feels.

- Measure it during discovery or scoping, not at the end.
- Use the customer's systems (ticket timestamps, CSAT surveys), so the number is theirs, not yours.
- Write down exactly how it was measured: date range, filters, median or average.
- For handling times, prefer the **median**. A few tickets that sat open for hours can pull the average far away from a typical ticket.

## Targets: specific and dated

A target says what number you will reach, and by when.

- Weak: "Make agents faster."
- Strong: "Median handling time for WISMO tickets from 9 to 6 minutes by week 6."

A good target is ambitious enough to matter and realistic enough to be reached in the pilot. If you don't know what is realistic, say so and agree to review the target after the first two weeks, in writing.

## Guardrail metrics

A **guardrail** is a metric that must not get worse while you improve the main one. It protects against "faster but worse".

- Customer satisfaction (CSAT) must not fall below the baseline.
- Escalations or complaints must not rise.
- No wrong information sent to customers, for example no wrong shipment status.

If a guardrail is breached, you stop and look, even if the main metric is improving.

## Kill criteria, agreed up front

A **kill criterion** is a condition, agreed before the build, under which you stop or change approach. For example:

> If draft accuracy on the golden set is under 80% at the end of week 3, we stop or change approach.

Kill criteria protect both sides. The customer does not spend six weeks on something that isn't working. Your company does not keep investing in a lost cause. And they make "no" an acceptable outcome: stopping on an agreed criterion is a professional result, not a failure.

## Worked example: the Saffron Freight metric card

Saffron Freight is a fictional Indian logistics company. The pilot: an assistant drafts replies to "where is my shipment?" (WISMO) tickets for 40 agents in Pune to approve and edit, for six weeks.

```text
SAFFRON FREIGHT PILOT: METRIC CARD

Outcome   Median WISMO handling time    baseline 9 min   target 6 min by week 6
Quality   Draft accuracy, golden set    baseline n/a     target >= 90%
Adoption  Drafts accepted, no/light edits  baseline n/a  target >= 60%

Guardrails  CSAT not below 78% (baseline 78%)
            No reply with a wrong shipment status sent to a customer

Kill        Draft accuracy < 80% on the golden set at end of week 3
            -> stop or change approach
```

The baseline of 9 minutes came from Saffron's own ticket data during discovery. The golden set is a set of real, redacted tickets with agreed correct answers, built with Saffron's team leads.

## Try it

1. Pick an improvement you or your team made recently.
2. Write one outcome, one quality and one adoption metric for it.
3. Find or estimate the baseline for each, and note where it would come from.
4. Write one guardrail and one kill criterion.

## Common mistakes

- **Vanity metrics**: "messages generated" or "drafts created" measure activity, not value.
- **No baseline**: the improvement cannot be proven.
- **Moving the target after the fact**: if a target changes, it changes in writing, with a reason, before the result is known.
- **Only one kind of metric**: outcome without quality or adoption hides problems.

## Key terms

- **Baseline**: the measured value of a metric before the pilot.
- **Target**: the value you aim to reach, with a date.
- **Guardrail metric**: a metric that must not get worse.
- **Kill criterion**: an agreed condition under which you stop or change approach.
- **Golden set**: a fixed set of real examples with agreed correct answers, used to measure quality.
