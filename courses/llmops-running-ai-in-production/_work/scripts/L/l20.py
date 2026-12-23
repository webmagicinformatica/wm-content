import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.20"
TITLE = "Online evaluation, user feedback and drift"
notes = r'''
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
'''
lines = [
 ("t1","title","Your evals passed and the release went out. Three weeks later, support tickets say the helpdesk got worse, and nothing in your code has changed."),
 ("t2","title","What changed is the world around it. Offline evals can't see that, but evaluation on live traffic can, if you sample it, score it and close the loop."),
 ("n1","online","An online eval scores real production responses after they are sent. It uses the same scorers as offline evals, code checks and LLM-as-judge, but on live traffic."),
 ("n2","online","You sample a share of responses, for example five percent, to control cost. Sample more for new features, risky topics or routes with little traffic."),
 ("n3","online","Scoring runs asynchronously, in a background task or a queue, so the user never waits for the judge."),
 ("n4","online","There are no reference answers in production, so the judge scores against the retrieved sources and a rubric: grounded, helpful and on topic."),
 ("n5","online","Calibrate that judge against human labels on a sample, just as you do offline. A judge nobody has checked is a number nobody should trust."),
 ("c1","code","Here's the shape of it in the helpdesk. After each answer, a cheap code check runs on every response, for example whether it cites a source."),
 ("c2","code","Then a random draw decides whether this response is in the sample. Most return straight away."),
 ("c3","code","For the sampled ones, a judge scores groundedness, and the score is stored with the trace id, so a low score leads straight to the full request."),
 ("c4","code","Cheap checks on everything and expensive checks on a sample keep the cost of online evaluation small and predictable."),
 ("f1","feedback","Users give you signals too. Explicit feedback, such as thumbs up or down, has a clear meaning, but few users click, and unhappy users click more."),
 ("f2","feedback","Implicit signals add volume: rephrasing the same question, copying the answer, or escalating to a human. Each one alone is ambiguous."),
 ("f3","feedback","So read both kinds as trends across many answers, never as a verdict on one."),
 ("d1","drift","Drift means the inputs or the behaviour move away from what you tested. It has three common causes. First, users change and start asking new things."),
 ("d2","drift","Second, data changes: help articles are edited or removed, so retrieval returns something different. Third, the provider updates the model behind an alias."),
 ("d3","drift","To notice it, watch scores per topic, not just the average. Watch the share of questions where retrieval finds no documents, and the refusal and escalation rates."),
 ("d4","drift","An overall average can stay flat while one topic collapses, which is exactly what happened when Nimbus Notes launched shared notebooks without a help article."),
 ("d5","drift","Two more signals help. New clusters of questions that your eval set doesn't cover, and the response model on your traces, which reveals a silent model change."),
 ("l1","loop","Online evaluation only helps if it changes something. Low-scoring and flagged traces go to a review queue, where a person labels what went wrong."),
 ("l2","loop","The labelled cases join the eval set. The team fixes the cause, perhaps a new article or a prompt change, re-runs the offline evals and releases."),
 ("l3","loop","Then the online score shows whether the fix worked. That is the loop that makes the system better over time."),
 ("l4","loop","One condition applies throughout. Sampling, judging and review all read user content, so they must follow your data policy and user consent. If the judge is a hosted model, its provider's data terms apply as well."),
 ("q1","quiz","Quick question. The overall judge score is steady, but tickets about sharing are rising. What should you check first?"),
 ("q2","quiz","Scores broken down by topic, and the share of sharing questions with no retrieved documents. A flat average can hide one topic that is collapsing."),
 ("r1","recap","So, score a sample of live responses asynchronously, with code checks and a judge against the sources."),
 ("r2","recap","Combine explicit feedback with implicit signals, and read them as trends."),
 ("r3","recap","Watch per-topic scores and empty retrieval for drift, and turn every reviewed failure into an eval case."),
 ("o1","outro","Next, we'll look at logging prompts and responses safely: privacy, retention and sampling."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Notice quality changes before users complain"]},
 {"id":"online","template":"bullets","title":"Online evals",
  "items":["Score **live** responses","**Sample**, for example 5%","**Asynchronous**: users don't wait","Judge against **sources** and a rubric"],
  "cues":[("n1","production"),("n2","sample"),("n3","asynchronously"),("n4","sources")]},
 {"id":"code","template":"code","title":"Sampled scoring after the answer","language":"python",
  "code":"async def after_answer(trace_id, question, answer, sources):\n    record_check(trace_id, \"cites_source\", \"[\" in answer)\n\n    if random.random() >= SAMPLE_RATE:  # 0.05\n        return\n\n    score = await judge(question, answer, sources)\n    record_score(trace_id, \"judge_grounded\", score)",
  "items":["Cheap checks on **every** answer","Judge on a **sample**, stored by **trace id**"],
  "cues":[("c1","check"),("c2","random"),("c3","judge")]},
 {"id":"feedback","template":"compare","title":"User feedback",
  "items":["Explicit | Implicit","Thumbs, ratings, comments | Rephrasing, copying, escalation","Clear meaning | Ambiguous one by one","Sparse, biased to complaints | High volume"],
  "cues":[("f1","explicit"),("f1","few"),("f2","volume")]},
 {"id":"drift","template":"bullets","title":"Drift",
  "items":["**Users** ask new things","**Data**: articles change","**Model** updated behind an alias","Watch **per-topic** scores, empty retrieval"],
  "cues":[("d1","users"),("d2","data"),("d2","provider"),("d3","topic")]},
 {"id":"loop","template":"diagram","title":"Closing the loop",
  "items":["Production traffic -> 5% sample -> Judge and feedback","Judge and feedback -> Review queue -> Eval set","Eval set -> Fix and release -> Production traffic"],
  "cues":[("l1","review"),("l2","eval"),("l3","online")]},
 {"id":"quiz","template":"quiz","title":"Overall judge score is steady, but sharing tickets rise. Check first?",
  "items":["The model's temperature setting","Per-topic scores and empty retrieval","The total number of thumbs-down","The judge model's version"],"answer":"B",
  "cues":[("q2","topic")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["**Sampled**, asynchronous online evals","**Explicit** plus **implicit** feedback","Watch **drift** per topic; close the loop"],
  "cues":[("r1","sample"),("r2","explicit"),("r3","drift")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: logging prompts and responses safely"]},
]
yt = {"summary":"Offline evals can't see what changes after release: new user questions, edited documents or a provider's model update. This lesson shows how to score a sample of live responses asynchronously, combine explicit and implicit feedback, spot drift with per-topic scores and empty retrieval, and turn reviewed failures into eval cases.",
      "hashtags":["LLMOps","LLMEvaluation"],
      "tags":["online evaluation","LLM drift","user feedback","LLM-as-judge in production","review queue","LLM monitoring","LLM quality","LLMOps"]}
build(KEY, notes, "Score live traffic and catch drift early", lines, scenes, yt, "llmops-online-evals")
