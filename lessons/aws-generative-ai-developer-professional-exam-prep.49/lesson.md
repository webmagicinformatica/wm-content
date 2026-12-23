# What to measure: relevance, faithfulness, correctness and fluency

Two versions of an HR assistant answer the question "How many days of parental leave do I get?". Version A says: "You get 26 weeks of paid leave, as set out in the parental leave policy." Version B says: "Parental leave is 26 weeks." The reference answer in your test set says "Employees receive 26 weeks of paid parental leave." An exact-match check fails both. A word-overlap score prefers B because it is short. Yet A is the better answer for a user. Choosing a model, a prompt or a retrieval setting needs measurements that fit free text.

## Why accuracy is not enough

Traditional ML accuracy compares a prediction with one correct label. A generative answer can be right in many wordings and wrong in subtle ways: correct but incomplete, fluent but invented, accurate but unhelpful. So you measure several **criteria**, each answering a different question.

## The criteria

| Criterion | The question it answers |
|---|---|
| **Relevance** | Does the answer address the question that was asked? |
| **Correctness** (factual accuracy) | Is it true, compared with a reference answer or known facts? |
| **Faithfulness** | Is every claim supported by the sources the model was given? |
| **Completeness** | Does it cover all the key facts that the question needs? |
| **Consistency** | Does it give the same substance when the question is asked again or rephrased? |
| **Fluency and coherence** | Is it well written, logical and easy to follow? |
| **Harmfulness** | Does it contain unsafe, toxic or biased content? |
| **Refusals** | Does it decline when it should, and only then? |

Two pairs are often confused:

- **Faithfulness vs correctness**: faithfulness checks the answer against the **retrieved context**; correctness checks it against the **truth** (a reference). If the knowledge base holds an outdated policy, an answer can be perfectly faithful and still incorrect. A faithful answer means "no hallucination"; a correct answer means "right".
- **Relevance vs completeness**: an answer can be on topic but miss half of what was asked.

## The methods

- **Reference-based metrics** compare the output with a reference answer: exact match for short factual answers, word-overlap scores such as ROUGE or BLEU for summaries, and semantic similarity using embeddings. They are cheap and repeatable but miss meaning and style.
- **LLM-as-a-judge** uses a strong model with a rubric to score criteria such as correctness, faithfulness and helpfulness, and to explain each score. It scales well and handles free text. Calibrate it against human ratings on a sample, and use a different model family from the one being judged where you can, to reduce self-preference.
- **Human review** by experts is the most trusted and the most expensive. Use it for high-risk domains, for calibrating the judge, and for small, important sets.
- **Task success rate** measures outcomes: was the ticket resolved, the form filled, the right tool called? It is often the best measure for agents.

Most teams combine them: automatic metrics on every change, a judge on every release, humans on a sample.

## Building a golden dataset

A **golden dataset** is the fixed set of test cases every version is measured on.

- Start from **real questions** from logs or support tickets, with personal data removed.
- For each, write the **expected answer** or, often easier, the **key facts** a good answer must contain, and the **expected sources** for RAG.
- Add **edge cases**: ambiguous questions, questions with no answer in the documents, out-of-scope requests, prompt injection attempts and questions in other languages your users use.
- Tag each case with a category so you can see where a version is weak.
- Keep it versioned, reviewed by domain experts, and growing: every production failure becomes a new case.

```json
{"id": "hr-017", "category": "leave", "question": "How many days of parental leave do I get?",
 "key_facts": ["26 weeks", "paid"], "expected_source": "leave-policy.pdf",
 "reference_answer": "Employees receive 26 weeks of paid parental leave."}
```

## Cost, latency and tokens belong on the scorecard

Quality alone does not choose a version. Add **latency** (p50 and p90 time to answer), **tokens per answer** and **cost per answer or per task**. A version that scores two points higher on completeness but costs three times as much may not be the right choice for a high-volume chatbot.

## Worked example: a scorecard

The team runs both versions on 200 golden cases with a judge and measures operations at the same time:

| Criterion | Version A | Version B |
|---|---|---|
| Relevance | 0.94 | 0.92 |
| Correctness | 0.91 | 0.89 |
| Faithfulness | 0.96 | 0.83 |
| Completeness | 0.88 | 0.71 |
| Fluency | 0.95 | 0.93 |
| Cost per 1,000 answers | higher | lower |

Version B is cheaper, but its faithfulness and completeness are much lower. A **radar chart** with one axis per criterion shows the trade-off at a glance for stakeholders, and a short table by category shows that B fails mostly on multi-part questions. The team picks A and looks for cost savings elsewhere, such as prompt caching.

When you report, compare against a **baseline**, show the **same dataset and judge** for each version, and call out the categories that changed, not just the average.

## Exam tips

- Free-text answers need **multiple criteria**, not exact-match accuracy.
- **Faithfulness** checks the answer against retrieved context (hallucination); **correctness** checks it against a reference (truth).
- **LLM-as-a-judge** is the scalable choice for subjective criteria; **human review** calibrates it and covers high-risk cases.
- A complete scorecard includes **latency, tokens and cost**, not only quality.

## Key terms

- **Golden dataset**: a fixed, reviewed set of test cases with expected answers, key facts or sources.
- **Faithfulness**: the share of claims supported by the provided context.
- **LLM-as-a-judge**: a model that scores outputs against a rubric.
- **Task success rate**: the share of tasks completed correctly end to end.
