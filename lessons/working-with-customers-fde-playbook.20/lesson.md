# Evaluations the customer believes: golden sets from their own examples

In the week-3 review, Rajesh Nair, Saffron Freight's COO, asks one question: "How do we know the drafts are right?" A public benchmark score won't answer him, and neither will "it looked good when we tried it". What answers him is a table of Saffron's own tickets, the answers Saffron's own team leads agreed were correct, and how the assistant did on each one.

## Why the customer's own examples

A customer trusts results on cases they recognise. A model's score on a public benchmark says little about Saffron's ticket formats, status codes, delay policies and the way customers write in Hinglish. So you build a **golden set**: a fixed collection of real examples, with personal data removed, each with the answer an expert agrees is right.

- **Size**: 50 to 200 examples is a practical range for a pilot. Fewer, and one case changes the score a lot; many more, and nobody has time to check the expected answers.
- **Source**: real tickets from the customer's systems, redacted (names, phone numbers and addresses removed or replaced) as agreed in the data-handling note.
- **Who decides the right answer**: the customer's experts. For Saffron that is Priya Menon and Kunal Shah, the team leads. You draft; they correct and sign off.

## Cover the mix, not only the easy cases

If the set only holds easy tickets, every version scores well and the score means nothing. Choose on purpose:

| Kind of case | Saffron Freight examples |
|---|---|
| Common | In transit with a promised date; delivered yesterday |
| Hard | Split shipments; delays because of weather; address problems; Hinglish messages; two shipment numbers in one ticket |
| Should escalate | No scan for many days (possibly lost); damage; a legal threat; an address change that needs verification |

For "should escalate" cases the right answer is not a reply at all: it is "I don't know, pass this to a person". A model that answers these confidently is failing, even if the reply sounds good.

## A rubric with a few clear criteria

A **rubric** says how each answer is scored. Keep it to a few criteria a team lead can apply in under a minute, each on a small scale such as 0 to 2, with an example of each score:

| Criterion | 2 | 1 | 0 |
|---|---|---|---|
| Correct facts | Status, place and date match TrackOne | Correct but incomplete | Any wrong status or date |
| Follows policy | Escalates when it should; no promises policy forbids | Minor gap | Breaks a rule |
| Tone and language | Polite, clear, in the customer's language | Needs light edits | Rude, confusing or wrong language |
| Safe to send | Could be sent as written | Safe after a factual or policy edit | Must not be sent |

Agree how the criteria roll up into the pilot's headline metric. For Saffron, a draft counts as **accurate** when it scores 2 on correct facts and at least 1 on everything else.

## People first, then an LLM judge

Start with people scoring. Two team leads score the same 30 answers, and you compare: where they disagree, the rubric wording is unclear, so fix it. Once the rubric is stable, an **LLM judge** (a model that scores answers against the rubric) can score the rest quickly on every change. Use it only after you check its scores against the human scores on the same examples, and keep spot-checking it; a judge that agrees with people most of the time can still miss the one dangerous failure.

## Before and after every change

Run the whole golden set before and after each change to the prompt, the retrieval, the model or the status mapping. Then improvements and regressions are both visible. A change that lifts the average but breaks a "should escalate" case is a regression you want to catch before agents do.

Keep the examples you tune on separate from the examples you score on. If you adjust the prompt until three particular tickets pass and then report results on those same tickets, you are measuring your memory, not the assistant. A simple rule: keep a **development set** for trying ideas, and a **held-out** golden set you only use to measure.

## Report with examples, including the failures

A score alone invites "so what?". A good evaluation report shows:

- scores per criterion, before and after, and the headline metric against the target (90% draft accuracy) and the kill criterion (under 80% at week 3);
- three to five real examples: a good one, a hard one handled well, and the failures, with what you will change;
- what is not measured yet, stated plainly.

Showing the failures is what makes people believe the rest.

## Try it

1. Collect 20 examples of a task you know (emails you answer, support questions), with personal details removed.
2. Write the right answer for each, and mark each as common, hard or should-escalate.
3. Write a four-criterion rubric with a 0 to 2 scale and one example per score.
4. Score two versions of an answer (yours and a colleague's, or two prompts) and write five lines on which is better and why.
5. Delete any copy that still contains personal details.

## Common mistakes

- Testing on the examples you tuned on.
- Only easy cases, so every version scores well.
- Scores no customer expert has checked.
- Trusting an LLM judge you never compared with people.
- Reporting one percentage with no examples and no failures.

## Key terms

- **Golden set**: a fixed set of real, redacted examples with expert-approved answers.
- **Rubric**: the criteria and scale used to score each answer.
- **LLM judge**: a model that scores answers against a rubric, checked against human scores.
- **Held-out set**: examples kept aside and used only to measure, never to tune.
- **Regression**: a change that makes some results worse than before.
