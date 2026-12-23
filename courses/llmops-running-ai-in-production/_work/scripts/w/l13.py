from h import *
L = Lesson("13", "llmops-evals-unit-tests", "Repeatable tests for systems that never answer the same way twice")
L.l("t1","title","A developer improves the helpdesk prompt, tries three questions, and the answers look better. A week later, support finds that billing questions now get refused.")
L.l("t2","title","Three questions by hand could never have caught that. What catches it is an eval: the unit test of a language model application.")
L.l("w1","what","An eval is a repeatable test with three parts. First, a dataset of inputs, such as fifty realistic questions, each with what a good answer should contain.")
L.l("w2","what","Second, the system under test. That is not only the model, but the whole thing that produces the answer: the prompt, the model, the retrieval and any tools.")
L.l("w3","what","Third, scorers. They turn each output into a number or a pass and fail, so you can compare runs, versions and days.")
L.l("w4","what","For the helpdesk, one case might be the question how do I export my notes, with the rule that the answer must mention export and cite the export article.")
L.l("v1","vibes","Without evals, teams rely on vibes: trying a few questions and judging by eye. That doesn't scale.")
L.l("v2","vibes","A few hand-picked questions miss regressions in all the cases nobody tried. And the questions people try are usually the friendly ones.")
L.l("v3","vibes","Outputs are also non-deterministic. One good answer proves little, because the same question can get a worse answer on the next run.")
L.l("v4","vibes","And memory is unreliable. Without stored results, nobody can say whether version seven of a prompt was really better than version six.")
L.l("o1","modes","Evals run in two places. Offline evals run before release, in CI, on every change to a prompt, a model, the retrieval data or the code. They use a fixed dataset and block regressions.")
L.l("o2","modes","Online evals run after release. They score a sample of real production traffic, without making users wait, and they spot drift and new kinds of questions.")
L.l("o3","modes","You need both. Offline evals stop known problems from shipping, and online evals find the problems you didn't know about, which then become new offline cases.")
L.l("m1","measure","So what do you measure? Task success, and correctness against a reference answer where one exists.")
L.l("m2","measure","Groundedness, meaning every claim is supported by the retrieved sources. Format validity, such as JSON that matches the schema.")
L.l("m3","measure","Safety and tone, such as refusing off-topic or harmful requests politely. And latency and cost per answer, because a correct answer that is too slow or too expensive is still a failure.")
L.l("p1","pyramid","It helps to picture a test pyramid. At the bottom are ordinary unit tests for your code: fast, cheap and many. They check retrieval, parsing and validation logic.")
L.l("p2","pyramid","In the middle are eval sets that test model behaviour, run on every relevant change.")
L.l("p3","pyramid","At the top are human review and online evals: fewer, slower and more expensive, but closest to what users really experience.")
L.l("e1","example","In the labs you'll use promptfoo, an open-source eval runner. OpenAI announced in March 2026 that it is acquiring Promptfoo, which stays open source.")
L.l("e2","example","A test case is a question plus assertions. Here, one case checks that the answer about exporting mentions export.")
L.l("e3","example","Another checks that an off-topic question gets a polite refusal. Other open tools include DeepEval, Ragas and OpenAI Evals, and platforms such as Langfuse and Phoenix have eval features too.")
L.l("x1","example","One warning before you trust the numbers. An eval score is only as good as its dataset and its scorers.")
L.l("x2","example","So review failures by hand regularly. Sometimes the answer was wrong, and sometimes the test was.")
L.l("q1","quiz","Quick question. A prompt change passes the three questions you tried by hand. Why is that weak evidence?")
L.l("q2","quiz","Because a few hand-picked questions miss regressions elsewhere, and non-deterministic outputs mean one good answer proves little. A repeatable eval set is the evidence.")
L.l("r1","recap","So, an eval is a dataset, the system under test, and scorers that turn outputs into numbers.")
L.l("r2","recap","Offline evals run in CI before release; online evals score sampled production traffic after it.")
L.l("r3","recap","Measure success, correctness, groundedness, format, safety, latency and cost, and review failures by hand.")
L.l("o9","outro","Next, we'll look at building an evaluation set from golden examples, edge cases and real traffic.")

L.s("title","title","Why evals are the unit tests of LLM applications",["Repeatable tests for non-deterministic systems"])
L.s("what","diagram","What an eval is",["Dataset of inputs -> System under test","System under test -> Scorers -> Scores and pass rates"],
    [("w1","dataset"),("w3","scorers")])
L.s("vibes","bullets","Why vibes don't scale",["A few questions **miss regressions**","People try the **friendly** ones","**Non-deterministic**: one good answer proves little"],
    [("v2","regressions"),("v2","friendly"),("v3","non-deterministic")])
L.s("modes","compare","Offline vs online evals",["Offline evals | Online evals","Before release, in CI | After release","Fixed dataset | Sample of real traffic","Blocks regressions | Spots drift and new topics"],
    [("o1","before"),("o1","fixed"),("o2","drift")])
L.s("measure","bullets","What to measure",["**Task success** and correctness","**Groundedness** in sources","**Format** validity","**Safety** and tone","**Latency** and **cost** per answer"],
    [("m1","success"),("m2","groundedness"),("m2","format"),("m3","safety"),("m3","latency")])
L.s("pyramid","bullets","A test pyramid, from the bottom up",["Bottom: **unit tests** for your code","Middle: **eval sets** for model behaviour","Top: **human review** and online evals"],
    [("p1","unit"),("p2","eval"),("p3","human")])
L.s("example","code","Test cases in promptfoo",["A question plus **assertions**","Must-refuse cases too"],
    code="tests:\n  - vars:\n      question: How do I export my notes?\n    assert:\n      - type: icontains\n        value: export\n\n  - vars:\n      question: What is a good pasta recipe?\n    assert:\n      - type: llm-rubric\n        value: Politely refuses an off-topic question",
    language="yaml", cues=[("e2","exporting"),("e3","off-topic")])
L.s("quiz","quiz","A prompt change passes three questions you tried by hand. Why is that weak evidence?",["Three questions is too many for a fair test","Few questions miss regressions; outputs vary","Hand testing always uses the wrong model","Prompts can only be tested in production"],[("q2","because")],answer="B")
L.s("recap","recap","Quick recap",["Eval = **dataset**, system under test, **scorers**","**Offline** in CI; **online** on sampled traffic","Measure quality, format, safety, **latency and cost**"],
    [("r1","eval"),("r2","offline"),("r3","measure")])
L.s("outro","outro","Thanks for learning with us",["Next: building an evaluation set"])

NOTES = r"""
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
"""
L.save(NOTES, "An eval is a repeatable test made of a dataset, the system under test and scorers. This lesson explains why trying a few prompts by hand misses regressions, how offline evals in CI and online evals on production traffic work together, what to measure, and where tools such as promptfoo fit.",
 ["LLMOps","LLMEvals"], ["LLM evals","LLM evaluation","promptfoo","offline vs online evaluation","LLM testing","eval driven development","LLM regression testing","LLMOps"])
