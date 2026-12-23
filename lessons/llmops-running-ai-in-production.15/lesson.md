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
