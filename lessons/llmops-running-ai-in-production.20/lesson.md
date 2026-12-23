# Online evaluation, user feedback and drift

Your eval suite passed, the release went out, and latency is fine. Three weeks later, support tickets say the helpdesk "got worse". Nothing in your code changed. What changed is the world around it: users started asking about a new feature, a help article was rewritten, or the provider updated the model behind an alias. Offline evals can't see this. Online evaluation can.

## Online evals: scoring live traffic

An **online eval** scores real production responses after they are sent. It uses the same kinds of scorers as offline evals, code checks and LLM-as-judge, but on live traffic:

- **Sample** a share of responses (for example 5%) rather than all of them, to control cost. Sample more for new features, risky topics or low-traffic routes.
- **Run asynchronously.** The user gets the answer immediately; scoring happens afterwards, in a background task or a queue.
- **Cheap checks on everything, expensive checks on a sample.** A code check that the answer cites a source costs nothing; a judge call costs tokens.
- **Store the scores with the trace id**, so any low score leads straight to the full request.

```python
import random

SAMPLE_RATE = 0.05

async def after_answer(trace_id, question, answer, sources):
    record_check(trace_id, "cites_source", "[" in answer)
    if random.random() >= SAMPLE_RATE:
        return
    score = await judge(question, answer, sources)  # rubric: grounded, helpful, on topic
    record_score(trace_id, "judge_grounded", score)
```

There are no reference answers in production, so judges score against the retrieved context and a rubric: is the answer grounded in the sources, does it address the question, does it stay on topic? Calibrate the judge against human labels, just as you do offline.

## User feedback

| Explicit feedback | Implicit signals |
|---|---|
| Thumbs up or down, ratings, comments | Rephrasing the same question |
| Clear meaning | Copying the answer (often a good sign) |
| Sparse: few users click | Escalating to a human or opening a ticket |
| Biased toward complaints | Abandoning the conversation |

Explicit feedback is valuable but rare and skewed: unhappy users click more. Implicit signals add volume, but each one is ambiguous: a user who leaves may have got the answer or given up. Use them together, and as trends rather than verdicts on single answers.

## Drift

**Drift** means the inputs or the behaviour of the system move away from what you tested. In LLM applications it has three common causes:

- **Users change**: new questions appear, for example about a feature launched last week that has no help article yet.
- **Data changes**: source documents are edited, moved or removed, so retrieval returns something different.
- **The model changes**: the provider updates a model behind an alias, or a self-hosted model is upgraded.

Signals to watch:

- online eval scores **per topic**, not only the overall average;
- the share of questions where retrieval returns **no documents** or only low-scoring ones;
- refusal rate and escalation rate;
- new clusters of questions (topic tags or embedding clusters) that your eval set doesn't cover;
- the response model attribute on traces, which shows a silent model change.

An overall average can stay flat while one topic collapses, so always break scores down.

## Closing the loop

Online evaluation is only useful if it changes something:

1. Route low-scoring and flagged traces to a **review queue**.
2. A person **labels** each one: what went wrong and what a good answer would be.
3. Add the labelled cases to the **eval set**, with the right tag.
4. **Fix** the cause: a prompt change, a new help article, a retrieval fix.
5. **Re-run** the offline evals and release; watch the online score recover.

## Privacy

Sampling, judging and human review all mean someone or something reads user content. Do it only as your data policy and user consent allow: remove personal data before review where you can, limit who can see the queue, and keep retention short. If the judge is a hosted model, its provider's data terms apply too.

## Worked example

Nimbus Notes launches shared notebooks. The helpdesk has no article about them. Over a week, the online judge score for the "sharing" topic drops from about nine in ten to below seven in ten, while the overall score barely moves. The share of questions with no retrieved documents doubles. The review queue fills with questions like "how do I invite someone to a shared notebook?". The team writes a help article, adds ten of those questions to the eval set, and the sharing score recovers after the next release.

## Try it

1. Pick five recent questions for a feature you know and decide which topic tag each belongs to.
2. Write a two-line rubric a judge could use without a reference answer.
3. Decide your sample rate and what would raise it.
4. List the drift signals you could chart today with the metrics and traces you already have.

## Common mistakes

- Judging inline, so users wait for the judge.
- Watching only the overall average.
- Treating thumbs-down counts as a quality measure on their own.
- Reviewing failures but never adding them to the eval set.
- Sending user content to a judge or reviewers without checking the data policy.

## Key terms

- **Online eval**: scoring production responses after they are served.
- **Sampling**: scoring only a share of traffic.
- **Implicit feedback**: behaviour that hints at quality, such as rephrasing.
- **Drift**: inputs, data or model behaviour moving away from what you tested.
- **Review queue**: flagged traces waiting for a person to label them.
