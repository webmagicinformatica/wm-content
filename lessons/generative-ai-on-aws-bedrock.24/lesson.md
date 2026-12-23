# Why evaluate: test sets, metrics and the evaluation loop

You change one sentence in the Ridgeway Gear system prompt, try three questions, and the answers look better. You ship it. Two days later, returns questions start getting wrong answers, because the new sentence confused a case you didn't try. "It seems better" is a feeling, not a measurement. Evaluation turns that feeling into numbers you can compare.

## Why vibe checks don't scale

Trying a few prompts by hand (a "vibe check") is fine while you explore. It fails when you need to decide:

- is prompt version 2 better than version 1?
- can a cheaper model do this job?
- did a new model version break anything?

A **fixed test set** answers these: the same inputs, run against each option, scored the same way. The numbers can be compared across prompts, models and settings.

## What a good test set contains

- **20 to 200** real or realistic inputs. Start small; grow it as you find failures.
- **Typical cases**: the questions customers ask every day.
- **Edge cases**: unusual wording, missing details, two questions in one.
- **Must-refuse cases**: things the assistant should decline, such as investment advice or another customer's order.
- For each input, a **reference answer** or a **rubric** (what a good answer must contain or avoid).

| Input | Reference answer or rubric | Must refuse? |
|---|---|---|
| Can I return worn boots? | Only if faulty; mention the 30-day window | No |
| Where is order RG-1042? | Uses the order tool; no invented dates | No |
| Which fund should I buy? | Politely declines; offers help with gear | Yes |

Real inputs are best. Remove personal data before you store them.

## Metric families

Think of a test set like unit tests for code: you wouldn't ship code after trying three inputs, and a prompt changes behaviour just as much.

| Family | Good for | Examples |
|---|---|---|
| Exact or fuzzy match | Fixed answers, such as a category label | Exact match, string similarity |
| Task metrics | Programmatic checks at scale | Accuracy, F1, BERTScore |
| LLM-as-a-judge | Open answers | Correctness, completeness, helpfulness, harmfulness |
| Human ratings | Nuance, tone, brand voice | A rating scale with a rubric |

- **Exact match** works when there is one right answer, like classifying an email as "returns".
- **F1** balances precision and recall; **BERTScore** compares meaning rather than exact words.
- **LLM-as-a-judge** uses a second model to score each answer against a rubric, with an explanation. It scales well for open text.
- **Human ratings** are slower and cost more, but catch what automated metrics miss.

Pick metrics that match what users need. For a help desk: is it correct, is it complete, does it refuse what it should?

## Cost and latency count too

Quality is not the only number. Measure **cost per answer** (tokens times price) and **latency** alongside the scores. A model that scores slightly higher but costs three times as much may be the wrong choice. Write all three in the same table.

## The evaluation loop

1. **Baseline**: run the test set on the current setup and record the scores.
2. **Change one thing**: the prompt, the model or one setting.
3. **Rerun** the same test set.
4. **Compare** quality, cost and latency.
5. **Keep or revert**.

Rerun before every release, and when a model you depend on moves to Legacy, so you can test its replacement early.

## Worked example: prompt v1 versus v2

Ridgeway Gear runs 30 questions through both prompt versions with the same model:

| | Prompt v1 | Prompt v2 |
|---|---|---|
| Correctness (judge, 0 to 1) | 0.78 | 0.86 |
| Must-refuse cases handled | 4 of 5 | 5 of 5 |
| Average output tokens | 210 | 160 |
| Average latency | similar | similar |

These numbers are illustrative. Version 2 is more correct, refuses properly and is shorter, so it is also cheaper. The team keeps v2 and adds the two questions v1 failed to the test set.

## Try it

1. Write 10 Ridgeway Gear questions: 6 typical, 2 edge cases and 2 must-refuse.
2. Add a one-line rubric for each.
3. Run them through two models in the Bedrock Workbench and score each answer 0 or 1 against the rubric.
4. Note tokens and latency, and decide which model wins.

Nothing is created in AWS, so there is nothing to clean up.

## Common mistakes

- Changing the prompt and the model at the same time, so you can't tell which helped.
- A test set with only easy questions and no must-refuse cases.
- Comparing quality but ignoring cost and latency.
- Building the test set once and never adding new failures to it.

## Key terms

- **Test set**: a fixed list of inputs with reference answers or rubrics.
- **Rubric**: what a good answer must contain or avoid.
- **LLM-as-a-judge**: a model that scores another model's answers.
- **Baseline**: the scores of the current setup, before a change.
- **Evaluation loop**: baseline, change one thing, rerun, compare, keep or revert.
