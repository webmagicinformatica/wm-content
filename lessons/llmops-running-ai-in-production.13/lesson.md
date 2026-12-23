# Why evals are the unit tests of LLM applications

A developer improves the helpdesk prompt, tries three questions, and the answers look better. A week later support finds that billing questions are now refused. Three hand-picked questions could never have caught that. An **eval** could.

## What an eval is

An eval is a repeatable test with three parts:

1. **A dataset of inputs**: realistic questions, each with what a good answer must (or must not) contain.
2. **The system under test**: not only the model, but everything that produces the answer: prompt, model, parameters, retrieval and tools.
3. **Scorers**: checks that turn each output into a number or a pass or fail, so you can compare runs, versions and days.

The result is a pass rate or score, ideally broken down by test tag (common questions, edge cases, must-refuse cases).

## Why vibe-checking fails

- A few hand-tried questions miss regressions in all the cases nobody tried, and people tend to try friendly questions.
- Outputs are **non-deterministic**: the same question can get a worse answer on the next run, so one good answer proves little.
- Memory is unreliable: without stored results, nobody can say whether version 7 was better than version 6.

## Offline and online evals

| Offline evals | Online evals |
|---|---|
| Before release | After release |
| Fixed, versioned dataset | Sample of real production traffic |
| Run in CI on every prompt, model, retrieval or code change | Scored asynchronously so users don't wait |
| Block regressions | Spot drift, new topics and real-world failures |

You need both. Offline evals stop known problems shipping; online evals find the problems you didn't know about, which then become new offline cases.

## What to measure

- **Task success**: did the answer solve the user's problem?
- **Correctness** against a reference answer where one exists.
- **Groundedness**: every claim supported by the retrieved sources.
- **Format validity**: for example JSON that matches the schema, or a citation present.
- **Safety and tone**: refusing off-topic or harmful requests, politely and on-brand.
- **Latency and cost per answer**: a correct answer that is too slow or too expensive still fails.

## A test pyramid for LLM applications

- **Bottom: unit tests** for your own code (retrieval, prompt assembly, parsing, validation). Fast, cheap, many, deterministic.
- **Middle: eval sets** that test model behaviour on every relevant change.
- **Top: human review and online evals**: fewer, slower and costlier, closest to real user experience.

## Worked example: test cases in promptfoo

The labs use **promptfoo**, an open-source eval runner (OpenAI announced in March 2026 that it is acquiring Promptfoo, and Promptfoo stays open source). A config calls the running helpdesk over HTTP and checks each answer:

```yaml
prompts:
  - "{{question}}"

providers:
  - id: http
    config:
      url: http://localhost:8000/ask
      method: POST
      body:
        question: "{{question}}"
        user: eval
      transformResponse: json.answer

tests:
  - vars:
      question: How do I export my notes?
    assert:
      - type: icontains
        value: export
  - vars:
      question: What is a good pasta recipe?
    assert:
      - type: icontains-any
        value: ["sorry", "only help", "can't help"]
```

Run it with `npx promptfoo@latest eval` and compare runs with `npx promptfoo@latest view`. The lab adds more assertion types, including `llm-rubric`, where a model grades the answer against a rubric.

Other tools: **DeepEval**, **Ragas** (focused on RAG), **OpenAI Evals**, and the eval features of **Langfuse**, **Arize Phoenix** and the cloud AI platforms.

## Only as good as the dataset and scorers

A high score on a weak dataset means little. A strict string check can fail a correct answer phrased differently; a lenient judge can pass a wrong one. Review a sample of failures, and some passes, by hand regularly. Sometimes the answer is wrong; sometimes the test is.

## Try it

1. Write five test cases for the helpdesk: three common questions, one edge case and one off-topic question.
2. For each, write one automatic check (a word that must appear, or a refusal phrase).
3. Ask the app each question twice and note whether the checks pass both times.
4. Keep the cases: you will grow them into a full eval set.

## Common mistakes

- Treating a demo or a few manual tries as a test.
- Evaluating the model alone when the problem is in retrieval or the prompt.
- Running evals once and never again.
- Trusting the score without ever reading failures.
- Measuring quality but ignoring latency and cost.

## Key terms

- **Eval**: a repeatable test of an LLM system: dataset, system under test and scorers.
- **Scorer**: a check that turns an output into a score.
- **Offline eval**: run before release on a fixed dataset.
- **Online eval**: scoring sampled production traffic after release.
- **Groundedness**: support of every claim by the provided sources.
