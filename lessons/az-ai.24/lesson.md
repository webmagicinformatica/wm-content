# Evaluating models and apps in Foundry: quality, groundedness, relevance and fabrications

A company's HR assistant answers questions about leave and expenses. A tester asks how many days of parental leave staff get, and the assistant replies confidently with a number that appears in no policy document. Nobody noticed in the demo, because the answer sounded right. **Evaluation** is how you catch this before users do: you run a fixed set of questions through the app, score the answers with evaluators, and compare the scores every time you change the prompt, the model or the retrieval.

## The evaluation dataset

An evaluation dataset is usually a **JSONL** file: one JSON object per line, one test case per object. Typical fields:

- **query**: the user's question;
- **response**: what your app answered;
- **context**: the sources your app retrieved and gave the model;
- **ground_truth**: the correct answer, when you have one.

```json
{"query": "How many days of parental leave do staff get?", "context": "[Leave policy] Staff receive 16 weeks of paid parental leave.", "response": "Staff get 20 weeks of paid parental leave."}
```

Start with 20 to 50 realistic questions, including questions your sources can't answer. Add a case every time a user finds a new failure.

## Built-in evaluators

| Group | Evaluators | What they answer |
|---|---|---|
| RAG | **Groundedness**, retrieval, response completeness | Is the answer supported by the context? Did retrieval find the right sources? Is anything missing? |
| Quality | **Relevance**, coherence, fluency | Does it address the question? Does it read well? |
| Compared with ground truth | Similarity, F1 score and other text-overlap scores | How close is it to the known right answer? |
| Risk and safety | Hate and unfairness, sexual, violence, self-harm, protected material, indirect attack and more | Is the output harmful, or was the app manipulated? |

**Groundedness is the main fabrication check.** An answer can be highly relevant, on topic and fluent, and still be invented. In the example above, relevance is high but groundedness is low, because 20 weeks is not in the context.

## How the evaluators score

- **AI-assisted evaluators** use a **judge model**: a model deployment you choose reads the query, context and response and returns a score with a written **reason**. Quality evaluators such as groundedness and relevance typically score on a 1 to 5 scale and report pass or fail against a threshold.
- **Code-based evaluators**, such as F1, are deterministic: the same input always gives the same score, and they need no judge model.

The judge model costs tokens like any other call, so evaluation runs have a small cost.

## Running an evaluation

- **In the Foundry portal**: open **Evaluations** in your project and create an evaluation. The wizard asks what to evaluate (a dataset, a model or an agent), lets you upload the JSONL file, choose evaluators, pick the judge model and map dataset fields such as `query`, `context` and `response`. Results show averages and a row-by-row table with each score and reason.
- **With the Foundry SDK**: create a **cloud evaluation** from code, pointing at a dataset and a list of evaluators. This is the route for CI/CD pipelines, where an evaluation runs on every change and blocks a release when scores drop. Check the current documentation for the exact SDK calls.

Then **compare runs** side by side. A typical table looks like this:

| Run | Groundedness | Relevance |
|---|---|---|
| Prompt v1 | 3.6 | 4.4 |
| Prompt v2 ("cite a source for every sentence") | **4.5** | 4.3 |

The scores here are illustrative. The pattern is common: a stricter grounding prompt raises groundedness with little change in relevance.

## Custom evaluators

Built-in evaluators don't know your rules. A **custom evaluator** checks something specific to your domain: a code-based one might check that every answer contains a citation in square brackets; a prompt-based one might ask a judge model whether the reply follows your company's tone guide. Custom evaluators run alongside built-in ones in the same evaluation.

## Choosing a model

Evaluation also helps you pick a model:

1. Start with **benchmarks** and the **model leaderboard** in the Foundry catalog to shortlist two or three models for quality, cost and speed.
2. Then run **your own evaluation set** against each shortlisted deployment. Public benchmarks don't know your documents or your users; your dataset does.

## Try it

1. Write a JSONL file with five rows: four real answers from an app of yours, plus one answer you deliberately make up.
2. In the Foundry portal, open **Evaluations** and create an evaluation on the dataset.
3. Choose **Groundedness** and **Relevance**, pick a chat deployment as the judge, and map the fields.
4. Find the invented row: it should have the lowest groundedness score, and its reason should say the response isn't supported by the context.
5. Clean up: delete the evaluation run and the uploaded dataset if you don't need them.

## Exam tips

- "Detect fabricated or hallucinated answers" points to the **groundedness** evaluator.
- "Is the answer on topic?" is **relevance**; a relevant answer can still be ungrounded.
- AI-assisted evaluators need a **judge model** deployment and return a **reason**.
- "Run evaluations automatically on every change" points to **cloud evaluations with the Foundry SDK** in a pipeline.
- "Domain rule no built-in evaluator covers" points to a **custom evaluator**.

## Key terms

- **Evaluator**: a check that scores one aspect of a response.
- **Groundedness**: how well the response is supported by the supplied context.
- **Judge model**: the model deployment an AI-assisted evaluator uses to score.
- **Ground truth**: the known correct answer for a test case.
- **Cloud evaluation**: an evaluation run by the Foundry service, started from the SDK or the portal.
