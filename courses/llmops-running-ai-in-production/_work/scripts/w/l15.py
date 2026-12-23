from h import *
L = Lesson("15", "llmops-scoring-evals", "Pick the cheapest scorer that can judge each criterion")
L.l("t1","title","You have fifty eval cases. Now, who decides whether each answer passes? A string match is fast but brittle. A model acting as a judge is flexible, but it can be wrong in ways you don't expect.")
L.l("t2","title","Here is how to choose the right scorer for each criterion, and how to use an LLM as a judge without trusting it blindly.")
L.l("a1","ladder","Think of scorers as a ladder. Start at the bottom with the cheapest checks, and climb only when a criterion needs it.")
L.l("a2","ladder","The bottom rung is deterministic code checks. They are fast, free and give the same result every time.")
L.l("a3","ladder","The middle rung is reference-based scoring. For short answers, exact match against a reference works. For longer answers, you measure similarity to a reference answer, for example with embeddings.")
L.l("a4","ladder","Similarity is useful, but rough. A correct answer phrased differently can score low, and a wrong answer with similar words can score high.")
L.l("a5","ladder","The top rung is an LLM as a judge, a model that grades the answer against a rubric. It is the most flexible, and the most expensive and least predictable.")
L.l("c1","checks","Code checks cover more than you might think. Does the answer contain the key fact, or avoid a fact it must not say?")
L.l("c2","checks","Does it match a regular expression, such as a citation in square brackets? Is it valid JSON that matches the schema?")
L.l("c3","checks","Is it within a length limit? Did it stay under the latency and cost thresholds? Run all of these first, on every case.")
L.l("j1","judge","For criteria code can't check, such as whether an answer is correct, grounded, helpful and safe, use an LLM as judge.")
L.l("j2","judge","Use a strong judge model, and a clear rubric with examples of passing and failing answers.")
L.l("j3","judge","Set a pass threshold, and ask the judge for a short reason. The reason makes failures quick to review, and shows when the judge misread the rubric.")
L.l("k1","code","In promptfoo, both kinds sit side by side. A JavaScript assertion checks that the answer contains a citation in square brackets.")
L.l("k2","code","An LLM rubric assertion asks a judge model whether the answer uses only the help articles, gives correct steps, and stays polite.")
L.l("k3","code","In the lab, the judge is the small local model. It costs nothing, but its mistakes are easy to spot, which is a useful lesson in itself. In production, you would use a stronger judge.")
L.l("p1","pitfalls","Judges have known biases. Position bias: when comparing two answers, they often prefer the one shown first, or second.")
L.l("p2","pitfalls","Length bias: they tend to prefer longer answers. Self-preference: they can favour answers written in their own style, or by their own model family.")
L.l("p3","pitfalls","They are also inconsistent between runs, and every judgement costs tokens.")
L.l("p4","pitfalls","So calibrate. Have people label a sample of answers, run the judge on the same sample, and measure how often they agree. Fix the rubric until agreement is good, and check again whenever you change the judge.")
L.l("w1","pairwise","When you choose between two prompts or two models, pairwise comparison often works better. The judge sees answer A and answer B and picks the better one.")
L.l("w2","pairwise","Relative choices are usually more reliable than absolute scores on a scale. Swap the order and judge again, to cancel out position bias.")
L.l("w3","pairwise","And whatever you score, track it over time per test tag, not just as one average, so a drop in one area is visible.")
L.l("q1","quiz","Quick question. You need to check that every answer cites a source in square brackets. Which scorer should you use?")
L.l("q2","quiz","A code check, such as a regular expression. It is fast, free and deterministic. Save the judge for criteria code can't check.")
L.l("r1","recap","So, climb the ladder: code checks first, then reference answers, then an LLM as judge.")
L.l("r2","recap","Give a judge a strong model, a clear rubric with examples, a threshold and a reason.")
L.l("r3","recap","Know its biases, calibrate against human labels, prefer pairwise for choices, and track scores per tag.")
L.l("o9","outro","Next, we'll look at RAG: answering from your own documents.")

L.s("title","title","Scoring: code checks, reference answers and LLM-as-judge",["The cheapest scorer that can do the job"])
L.s("ladder","diagram","The scoring ladder",["Code checks -> Reference answers: rules not enough","Reference answers -> LLM-as-judge: meaning matters"],
    [("a2","bottom"),("a5","top")])
L.s("checks","bullets","Deterministic checks first",["**Contains** or doesn't contain","**Regex**, valid **JSON**, schema match","**Length**, latency and cost limits"],
    [("c1","contain"),("c2","regular"),("c3","length")])
L.s("judge","bullets","LLM-as-judge done well",["A **strong judge** model","A **rubric** with examples","A **threshold** and a short **reason**"],
    [("j2","strong"),("j2","rubric"),("j3","threshold")])
L.s("code","code","Two scorers in promptfoo",["Code check: **citation** present","Judge: **rubric** in plain words"],
    code="assert:\n  - type: javascript\n    value: /\\[[a-z]+\\]/.test(output)\n\n  - type: llm-rubric\n    value: >-\n      Uses only the help articles, gives correct\n      steps and is polite. Fail if it invents features.",
    language="yaml", cues=[("k1","JavaScript"),("k2","rubric")])
L.s("pitfalls","bullets","Judge pitfalls",["**Position** and **length** bias","**Self-preference** for its own style","**Inconsistent** runs and **cost**","**Calibrate** against human labels"],
    [("p1","position"),("p2","self-preference"),("p3","inconsistent"),("p4","calibrate")])
L.s("pairwise","compare","Absolute score vs pairwise",["Absolute score | Pairwise A vs B","Grade one answer on a scale | Pick the better of two","Scales drift between runs | Relative choice is steadier","Good for tracking | Good for choosing prompts"],
    [("w1","pairwise"),("w2","relative"),("w3","track")])
L.s("quiz","quiz","Every answer must cite a source in square brackets. Which scorer fits?",["An LLM-as-judge with a rubric","A code check such as a regex","Similarity to a reference answer","Human review of every answer"],[("q2","code")],answer="B")
L.s("recap","recap","Quick recap",["Climb the ladder: **code**, reference, **judge**","Judge: strong model, **rubric**, threshold, reason","**Calibrate**, use pairwise, track per **tag**"],
    [("r1","ladder"),("r2","judge"),("r3","calibrate")])
L.s("outro","outro","Thanks for learning with us",["Next: RAG, answering from your own documents"])

NOTES = r"""
# Scoring: code checks, reference answers and LLM-as-judge

You have fifty eval cases. Who decides whether each answer passes? A string match is fast but brittle; a model acting as a judge is flexible but can be wrong in surprising ways. Choose the cheapest scorer that can reliably judge each criterion.

## The scoring ladder

| Rung | Examples | Strengths | Weaknesses |
|---|---|---|---|
| Code checks | contains, regex, valid JSON, schema, length, latency, cost | Fast, free, deterministic | Only check what can be written as a rule |
| Reference answers | exact match, similarity to a reference | Cheap, objective for short answers | Similarity is rough for long answers |
| LLM-as-judge | rubric grading, pairwise comparison | Flexible, handles meaning | Costly, biased, inconsistent |

Start at the bottom and climb only when a criterion needs it.

## Deterministic checks first

- **Contains / doesn't contain**: a key fact must appear; an invented feature must not.
- **Regex**: a citation such as `[export]`, a ticket id format.
- **Valid JSON and schema match** for structured output.
- **Length** limits, and **latency and cost thresholds** per answer.

These run on every case, every time, at no cost. Many important criteria (citations, refusals with a known phrase, format) fit here.

## Reference-based scores

- **Exact match** for short answers: a setting name, yes or no, a category.
- **Similarity to a reference** for longer answers, for example cosine similarity of embeddings or word-overlap metrics. Useful as a rough signal, but a correct answer phrased differently can score low, and a wrong one with similar wording can score high.

## LLM-as-judge

A model grades an answer against a rubric: correct, grounded, helpful, safe. To make it useful:

- use a **strong judge** model, usually stronger than the model being judged;
- write a **clear rubric** with examples of passing and failing answers;
- set a **pass threshold**;
- ask for a **short reason**, which makes failures fast to review.

## Worked example in promptfoo

```yaml
assert:
  - type: javascript
    value: /\[[a-z]+\]/.test(output)

  - type: llm-rubric
    value: >-
      Uses only the help articles, gives correct
      steps and is polite. Fail if it invents features.
```

The first assertion is a code check for a citation in square brackets. The second asks a judge model to apply the rubric. In the lab, the judge is the local 1.5B model, which keeps everything free but makes the judge's mistakes easy to spot; in production you would use a stronger judge.

## Judge pitfalls

- **Position bias**: when comparing two answers, a preference for the first (or second) shown.
- **Length bias**: a preference for longer answers.
- **Self-preference**: favouring answers in its own style or from its own model family.
- **Inconsistency**: different verdicts on the same input across runs.
- **Cost**: every judgement is another model call.

**Calibrate** the judge: have people label a sample of answers, run the judge on the same sample, and measure agreement. Improve the rubric until agreement is acceptable, and recalibrate when you change the judge model or rubric.

## Pairwise comparison

When choosing between two prompts or models, show the judge answer A and answer B and ask which is better. Relative choices are usually more reliable than absolute scores on a scale. Run each pair twice with the order swapped to cancel position bias.

## Track scores per tag over time

Store results per test tag (common, edge, refuse, attack) and per run. One average can rise while must-refuse cases quietly fall.

## Try it

1. Take five helpdesk eval cases. For each criterion, decide which rung it needs.
2. Write the code checks first (contains, regex for a citation).
3. Write one rubric for "correct and polite" with one passing and one failing example.
4. Label ten answers yourself, then compare your labels with the judge's verdicts in the lab.

## Common mistakes

- Using a judge for things a regex can check.
- A vague rubric ("is the answer good?").
- Never checking the judge against human labels.
- Comparing answers without swapping their order.
- Reporting one average instead of per-tag results.

## Key terms

- **Deterministic check**: a code rule that always gives the same result.
- **Reference answer**: a trusted answer to compare against.
- **LLM-as-judge**: using a model to grade outputs against a rubric.
- **Calibration**: measuring and improving agreement between the judge and human labels.
- **Pairwise comparison**: choosing the better of two answers.
"""
L.save(NOTES, "Each eval criterion needs the right scorer. This lesson climbs the scoring ladder from deterministic code checks to reference answers and LLM-as-judge, shows how to write a rubric with a threshold and reasons, explains judge biases and how to calibrate against human labels, and why pairwise comparison helps when choosing between prompts.",
 ["LLMOps","LLMEvals"], ["LLM as a judge","LLM-as-judge bias","eval scoring","promptfoo llm-rubric","pairwise comparison","judge calibration","deterministic checks","LLM evaluation","LLMOps"])
