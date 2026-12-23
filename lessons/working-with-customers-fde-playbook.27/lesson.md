# Measuring value: from pilot metrics to a business case

The Saffron Freight pilot is over. Rajesh Nair, the COO, has one question before he signs a production contract: "What is this worth to us per month, and what will it cost?" A slide that says "agents love it" will not answer him. A one-page business case that his finance team can check line by line will.

## Start from what you measured

A business case for a pilot starts from **measured results against the baseline**, not from projections or a vendor brochure. You agreed the metrics and the baseline before you built anything, so now you can compare like with like.

For Saffron Freight, the numbers are:

| Measure | Baseline | Week 6 of the pilot | Where it came from |
|---|---|---|---|
| Median WISMO handling time | 9 minutes | 6.5 minutes | HelpDesk Cloud timestamps |
| Draft accuracy on the golden set | not applicable | 92% | Your evaluation run |
| Drafts accepted with no or light edits | not applicable | 68% | HelpDesk Cloud draft events |
| CSAT | 78% | 79% | Saffron's survey |

The saving per ticket is 9 minus 6.5, which is 2.5 minutes. That is the measured end-to-end handling time, so the agent's time to read and fix a draft is already inside it.

## Convert time into money with the customer's numbers

The usual formula is:

> minutes saved per ticket x tickets per month / 60 x loaded cost per hour

Use the customer's own figures wherever you can, and say which ones are theirs. A finance team trusts its own numbers more than yours.

- **Tickets per month**: about 60,000, of which about 45% are WISMO, so 27,000 WISMO tickets a month (Saffron's ticket data).
- **Loaded cost of an agent hour**: ₹450 (Saffron's finance figure; "loaded" means salary plus benefits, space and equipment).
- **Minutes saved**: 2.5 (measured in the pilot).

Expected value: 27,000 x 2.5 = 67,500 minutes = 1,125 hours. At ₹450 an hour, that is ₹5,06,250 a month (about 5.1 lakh rupees).

## Count the full cost

Value without cost is only half a business case. List every cost, including the ones that are not on an invoice:

- **Licences or usage**: the platform's charges for drafting about 27,000 replies a month.
- **Integration upkeep**: the customer's IT team keeping the HelpDesk Cloud and TrackOne connections running.
- **People's time to review quality**: team leads spot-checking drafts and re-running the golden set each month.
- **Running and support**: monitoring, incidents and the vendor's support plan.
- **One-time costs**: hardening the integration, rollout and training.

For Saffron, the illustrative monthly running costs are ₹1,20,000 for usage, ₹36,000 for integration upkeep, ₹18,000 for quality reviews and ₹25,000 for support: ₹1,99,000 a month.

## Show a range, not one number

One number invites one argument. A range with the assumptions written next to it invites a discussion. Show at least two columns, and say which rollout they describe. This table is Saffron's **full rollout**, Pune and Coimbatore, which goes ahead only if Coimbatore passes its own check:

| | Conservative | Expected |
|---|---|---|
| WISMO tickets counted per month | 18,360 (only the 68% of drafts accepted) | 27,000 (all WISMO tickets) |
| Minutes saved per ticket | 2.5 | 2.5 |
| Hours saved per month | 765 | 1,125 |
| Value at ₹450 an hour | ₹3,44,250 | ₹5,06,250 |
| Monthly running costs | ₹1,99,000 | ₹1,99,000 |
| **Net value per month** | **₹1,45,250** | **₹3,07,250** |

Write the assumptions under the table:

1. Volumes and the hourly cost are Saffron's; the 2.5-minute saving is from 40 agents in Pune over six weeks.
2. The conservative column counts savings only on accepted drafts, because the saving on heavily edited drafts is less certain.
3. We use the median saving as a cautious per-ticket estimate. Strictly, monthly totals depend on the average saving, which we also checked; a few very long tickets pull the average up, so it is the less cautious figure.
4. Costs are the same in both columns because every WISMO ticket gets a draft, accepted or not.

The recommendation, though, is phase one in Pune only, so give that line too. If Pune handles about 60% of the tickets (a figure to confirm with Meera Iyer), phase one covers 16,200 WISMO tickets a month: 675 hours, or ₹3,03,750 expected and ₹2,06,550 conservative. Usage charges fall to about ₹72,000 while the other costs stay the same, so costs are ₹1,51,000 and the net value is ₹1,52,750 expected and ₹55,550 conservative. Smaller, but still positive in both columns.

## Value that isn't money

Some benefits are real but hard to price: customers get answers sooner, agents spend less time switching between systems, and new agents get a worked example for every reply. Describe them in plain words and back them with what you saw ("agents said the drafts remove two or three system look-ups per ticket"). Do not turn them into rupees with invented multipliers.

## Saved time is not always cash

1,125 hours a month is capacity, not money in the bank. Saffron only saves cash if it hires fewer people for the next peak, cuts overtime or moves agents to other work. Say this plainly. A finance team will think it anyway, and it is better that they hear it from you.

## Try it

1. Take a process you know, such as answering a common email at work.
2. Write the baseline time per item and a realistic time with help.
3. Find the volume per month and a loaded hourly cost (use a clearly labelled assumption if you have none).
4. Build a conservative and an expected column, list the costs, and write three assumptions under the table.
5. This is a paper exercise, so there is nothing to clean up.

## Common mistakes

- **Counting every saved minute as cash.** Saved time is capacity until the customer changes hiring, overtime or workload.
- **Ignoring review time.** If you measured only the drafting step, add the time people spend checking drafts. Measuring end-to-end handling time avoids the problem.
- **Projecting from the best week.** Use the result at the end of the pilot, not the week everything went well.
- **Hiding the costs** or leaving out the customer's own people's time.

## Key terms

- **Baseline**: the measured value of a metric before the change.
- **Loaded cost**: the full cost of an hour of someone's time, including benefits and overheads.
- **Business case**: a short document that sets value against cost, with the assumptions behind both.
- **Conservative and expected cases**: a cautious estimate and a likely estimate, shown side by side.
- **Net value**: value minus cost for the same period.
