# The Gen AI evaluation service and custom autoraters

Your agent answers hundreds of questions a day. You change its prompt, or move it to a newer model, and now you need to know whether the answers got better or worse. You cannot read every answer by hand. The Gen AI evaluation service in Agent Platform (formerly Vertex AI) scores responses automatically. A custom autorater lets you score them against your own definition of a good answer.

## What it is and why it matters

The Gen AI evaluation service runs a set of metrics over a dataset of prompts and responses. It returns a score for each example, plus summary results for the whole run. You can use Google's predefined metrics or define your own.

It complements the evalsets you write with the Agent Development Kit (ADK). Evalsets check tool trajectories and responses while you develop. The evaluation service scores larger datasets with richer, model-based metrics.

Automatic scoring matters because agents change often. Prompts, tools, retrieval data and model versions all move, and each change can quietly break answers that used to be right.

## Computation-based vs model-based metrics

| | Computation-based | Model-based |
|---|---|---|
| How it scores | A fixed formula against a reference answer, for example exact match or text overlap such as ROUGE | A judge model scores against written criteria |
| Strengths | Cheap, fast, the same result every time | Handles open-ended answers with many correct wordings |
| Weaknesses | Misses meaning: a correct answer in other words can score low | Costs model calls; the judge can be wrong, so you must check it |
| Needs | A reference answer | Criteria, and often a reference or context |

A judge model that scores responses is called an **autorater**. People also call this "LLM as a judge". The service includes predefined model-based metrics, for example for groundedness, fluency and safety. Check the current documentation for the full list and the exact metric names.

## Pointwise and pairwise evaluation

Model-based metrics work in two modes:

- **Pointwise**: the judge scores one response on its own, on a scale such as 1 to 5. Use it to track quality over time and to set pass thresholds.
- **Pairwise**: the judge sees two responses to the same prompt, usually a candidate and a baseline, and picks the better one. Across a dataset this gives a win rate. Use it to choose between two prompts, two models or two agent versions.

## Custom autoraters: a judging prompt with a rubric

Sometimes the predefined metrics don't capture what "good" means for your agent. Then you write a custom metric. In practice it is a judging prompt with a **rubric**: the criteria, what each score level means, and the output you want. For each example, the service fills in the prompt, the response and any context or reference, sends it to the judge model, and collects the score and the explanation.

```text
You are grading a help-desk agent's reply.
Criteria:
- Polite: calm and respectful tone
- Policy: follows the refund policy in the context

Score from 1 to 5:
5 = polite and fully follows the policy
3 = small problems with tone or policy
1 = rude, or breaks the policy

Return the score and a one-sentence explanation.
```

Tips for a good rubric:

- Name each criterion and say what it means in one line.
- Define every score level you use, not only the top and the bottom. Clear, specific levels make the judge more consistent.
- Ask for an explanation. When a score is low, the explanation tells you what to fix.

## Check the judge before you trust it

A judge is a model, so it can be wrong. Before you rely on an autorater:

1. Have people score a sample of responses by hand, with the same rubric.
2. Run the judge on that sample and compare its scores with the human labels.
3. Read the cases where they disagree. Usually the rubric is vague. Tighten the wording and check again.
4. Watch for known judge habits, such as preferring the first answer in a pairwise test, or preferring longer answers. Running pairwise tests in both orders helps expose the first.

Repeat the check whenever you change the rubric or the judge model.

## Evaluating against a golden dataset

A **golden dataset** holds prompts with the expected outcome. For an agent that retrieves documents, each row can hold the prompt, a reference answer and the passages that contain the answer. The exact column names each metric expects are in the current documentation. An illustrative row:

```json
{"prompt": "Can I get a refund after 40 days?",
 "reference": "No. Refunds are available within 30 days of purchase.",
 "context": "Refund policy: refunds are available within 30 days of purchase."}
```

Score two things:

- **Response quality**: is the answer correct against the reference, and is it **grounded**, meaning every claim is supported by the retrieved context?
- **Retrieval quality**: did the agent fetch the passages that hold the answer? A wrong answer built on the wrong passage is a retrieval problem, not a model problem.

Run the same dataset on every agent version, so the scores are comparable.

## Worked example

A help-desk agent gets a new system instruction. You run the old and new versions over the same golden dataset. A pointwise groundedness metric and the custom policy rubric score each answer from 1 to 5, and a pairwise metric compares the new version with the old one. The results table shows one row per example, with a score and an explanation. Most rows improve, but two refund answers drop to 1. The explanation says the agent promised a refund outside the policy. You check the retrieved context for those rows, see that the policy passage was never fetched, and fix retrieval rather than the prompt.

## Try it

You will play the evaluation service for one example: send a rubric and a reply to a Gemini model and read its judgement. This makes a few small model calls, which can cost money; check the current pricing page.

1. Open Cloud Shell in a project with billing and the Vertex AI API (`aiplatform.googleapis.com`) enabled.
2. Create the request file:

```bash
cat > judge.json <<'EOF'
{"contents": [{"role": "user", "parts": [{"text": "You are grading a help-desk agent's reply. Criteria: Polite (calm and respectful tone) and Policy (follows the refund policy in the context). Score from 1 to 5: 5 = polite and fully follows the policy, 3 = small problems with tone or policy, 1 = rude, or breaks the policy. Return the score and a one-sentence explanation. Context: Refunds are available within 30 days of purchase. Question: Can I get a refund after 40 days? Reply: Sure, I have refunded you in full."}]}],
 "generationConfig": {"temperature": 0}}
EOF
```

3. Send it. Replace the model value with a current Gemini model from Model Garden, for example `gemini-3.8-flash`. The request uses the `global` location, where current Gemini Flash models are offered:

```bash
PROJECT_ID=$(gcloud config get-value project)
MODEL_ID=replace-with-a-current-gemini-model
curl -s -X POST \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  "https://aiplatform.googleapis.com/v1/projects/${PROJECT_ID}/locations/global/publishers/google/models/${MODEL_ID}:generateContent" \
  -d @judge.json
```

If you see `NOT_FOUND`, check the model ID and that the model is offered at the `global` location.

4. Read the `text` field in the JSON output. Expect a low score, with an explanation that the reply breaks the 30-day policy.
5. Score the reply yourself with the same rubric and compare. Then edit the reply in `judge.json` to a polite refusal, run the command again, and expect a high score.
6. Clean up: run `rm judge.json`. Nothing else was created.

## Exam tips

- Choose computation-based metrics when there is one right answer and a reference; choose model-based metrics for open-ended answers.
- Pairwise answers "which version is better"; pointwise answers "how good is this one" on a scale.
- A custom autorater is a judging prompt with a rubric. Validate it against human labels before its scores drive decisions.
- When an answer is wrong, check retrieval quality before blaming the model.
- ADK evalsets suit development checks of trajectories; the Gen AI evaluation service suits scoring datasets with model-based and custom metrics.

## Key terms

- **Autorater**: a judge model that scores responses against criteria.
- **Rubric**: the criteria and score levels in a judging prompt.
- **Pointwise evaluation**: scoring one response on a scale.
- **Pairwise evaluation**: choosing the better of two responses.
- **Golden dataset**: prompts with expected answers and, for retrieval, the expected passages.
- **Groundedness**: how well an answer's claims are supported by the provided context.
