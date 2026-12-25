# LLM as judge: grading AI answers with a model, and when not to trust it

Your golden set has 80 cases. Code can check that an answer mentions "30 days" and cites the returns policy. But is the answer polite? Does it answer the whole question? Is every claim supported by the passages? Reading 80 answers after every change takes an afternoon. An **LLM judge** (a language model asked to grade another model's output) can do it in minutes, if you set it up carefully and check it against people.

## What a judge is for

Some qualities can't be checked with code:

- **Faithfulness**: every claim is supported by the source text.
- **Helpfulness** and **completeness**: the answer covers what the user asked.
- **Tone**: polite, calm, no blame on the customer.

A judge reads the question, the answer and the reference material, and returns a verdict. It runs at the scale of your golden set, on every change.

## A good judge prompt

A judge is only as good as its instructions.

1. **One criterion at a time.** A prompt that asks for "faithfulness, tone and completeness, scored 1 to 10" gets a vague average. Use a separate judge call, or at least a separate verdict, for each criterion.
2. **A rubric with examples.** Say exactly what PASS and FAIL mean, and show a short example of each.
3. **The evidence.** Give the judge the retrieved passages or a reference answer. A judge without the source can only guess whether a claim is true.
4. **A reason before the score.** Ask for one or two sentences of reasoning first, then the verdict. The reason makes the verdict more consistent, and it tells you why a case failed.

```text
You are checking whether an answer is supported by the source text.
PASS: every factual claim in the answer appears in the source.
FAIL: any claim is missing from the source or contradicts it.
Example FAIL: source says "30 days"; answer says "60 days".

Source: {passages}
Question: {question}
Answer: {answer}

Write one sentence of reasoning, then a last line: PASS or FAIL.
```

## Pass/fail beats 1 to 10

Prefer **pass/fail** or a small scale (for example 1 to 3) over 1 to 10. Models, like people, are inconsistent about the difference between a 6 and a 7, and the extra precision is mostly noise.

**Pairwise comparison** is often more reliable than absolute scores: show the judge two answers to the same question, from the old and the new version, and ask which is better against one criterion. It is a good fit when you compare two prompts or two models.

## Known biases

Judges have predictable biases:

- **Position bias**: in pairwise comparisons, a preference for the first (or second) answer. Run each pair twice with the order swapped and count only consistent wins.
- **Length bias**: a preference for longer answers, even when the extra text adds nothing.
- **Self-preference**: a preference for answers in the style of its own model family.
- **Leniency**: a tendency to pass answers a careful person would fail.

A clear rubric, examples of FAIL and a different model family as the judge all reduce these. None removes them, which is why you calibrate.

## Calibrate against people

Before you trust a judge:

1. Label 30 to 50 cases yourself, PASS or FAIL, without looking at the judge's verdict.
2. Run the judge on the same cases.
3. Count agreement and look at the disagreements. A small table (a confusion matrix) shows where they differ: does the judge pass answers you failed, or the opposite?
4. Improve the rubric where it disagrees, and run again.

Raw agreement can flatter a judge. If you passed 7 of 10 answers, a judge that passes everything agrees with you 70% of the time without reading a word. So also count how many of the answers you failed the judge caught, or use **Cohen's kappa**, which takes away the agreement you would expect by chance (1 is perfect, 0 is no better than guessing).

Trust the judge only for criteria where agreement is high, and re-check whenever you change the judge model or prompt. The agreement level you need depends on the decision. For a nightly trend, a judge that agrees with you on most cases is useful. To block a release, you want high agreement and a person to look at the failures.

## Code first, judge second

Judges are slower, cost model calls and can be wrong. Use code checks for everything code can check: the format, required facts, the cited source, the tool that was called. Use the judge only for what's left. A good evaluation run looks like this: code checks first, then the judge on the cases where faithfulness or tone matters.

## Try it

1. Pick ten answers from your assistant, with their retrieved passages.
2. Label each one yourself: is it faithful to the passages, PASS or FAIL?
3. Write a judge prompt with the rubric above and run it on the same ten answers.
4. Count how often you and the judge agree, and read every disagreement.
5. Change one thing in the rubric and run it again.

## Common mistakes

- Asking for several criteria in one score from 1 to 10.
- Giving the judge the answer without the source text.
- Using the judge for checks that plain code could do exactly.
- Trusting the judge without ever comparing it with human labels.
- Changing the judge model and keeping the old trust level.

## Key terms

- **LLM judge**: a model prompted to grade outputs against a rubric.
- **Rubric**: the written definition of each score, with examples.
- **Pairwise comparison**: asking which of two outputs is better on one criterion.
- **Calibration**: measuring how often the judge agrees with human labels.
- **Cohen's kappa**: agreement corrected for chance; 0 means no better than guessing.
