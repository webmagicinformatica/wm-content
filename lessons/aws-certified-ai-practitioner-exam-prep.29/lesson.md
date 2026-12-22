# Evaluating foundation models: human review, benchmarks and Bedrock Model Evaluation

Your team has two foundation models (FMs) on a shortlist for a help-desk assistant. Both give good answers in a quick playground demo. Which one should go live? A demo of a few prompts is not evidence. You need a planned way to test each model on work that looks like yours, and to record the results.

## What evaluation is and why it matters

A **foundation model** is a large model pre-trained on broad data and adapted to many tasks. **Evaluation** means testing a model in a planned, repeatable way and recording how well it does.

Evaluation answers two questions:

- Is the output good enough for this use case?
- Is this model better for the use case than the alternatives?

It also supports responsible AI. Written scores for things such as toxicity and robustness make your model choice easier to explain, review and defend.

## Three approaches to evaluation

### Human review (human-in-the-loop)

People read the model's answers and rate them. Humans judge qualities that formulas measure poorly:

- **Tone**: is it polite, calm and clear?
- **Helpfulness**: does it actually solve the problem?
- **Brand fit**: does it sound like your company?

Human review is the most realistic approach, but it is slow and uses people's time. Teams usually run it on a smaller sample of prompts.

### Benchmark datasets

A **benchmark** is a standard, often public, set of questions with known answers. Every model is tested the same way, so results are easy to compare.

Benchmarks have limits:

- They may not look like your domain or your users' questions.
- They don't measure your brand voice or your business rules.
- A model may have seen benchmark questions during training, which can make its scores look better than its real skill.

Use benchmarks for a first comparison, not as the final decision.

### Your own representative prompts

Collect real questions from your users, with the answers you would expect. **Representative** means the set covers the kinds of requests the system will really get, in the right mix. This is the closest test of whether a model fits your use case.

## Amazon Bedrock Model Evaluation

Amazon Bedrock Model Evaluation is a feature of Amazon Bedrock that runs evaluations as jobs. The flow is:

1. Store a prompt dataset in an Amazon S3 bucket (or use a built-in dataset).
2. Create an evaluation job: pick the model to test and a task type, such as question and answer or text summarization.
3. The job sends each prompt to the model and scores each response.
4. You get a report card in the console, and detailed results are written to an output folder in S3.

Bedrock offers three kinds of evaluation job:

| Job type | Who scores | Good for |
|---|---|---|
| Automatic | Built-in metrics such as accuracy, robustness and toxicity | Fast, repeatable checks on a built-in dataset or your own prompts |
| LLM-as-a-judge | A second model, the evaluator, grades each answer on qualities such as correctness, completeness and helpfulness | Close to human-style judgement at a larger scale |
| Human | A work team of your own people, following instructions you write | Tone, brand fit and anything subjective |

Automatic and judge jobs are fast and repeatable. Human jobs are slower but catch what metrics miss. Many teams use both. The exact task types, metrics and evaluator models change over time, so check the current Amazon Bedrock documentation. You pay for the model inference the job uses, and human evaluation has its own charges: check the current Amazon Bedrock pricing page.

## Worked example: a help-desk prompt dataset

A custom prompt dataset is a **JSON Lines** file: one JSON object per line, one test case per object.

```json
{"prompt": "How do I reset my password?", "referenceResponse": "Open the self-service portal and choose Forgot password.", "category": "Access"}
{"prompt": "My VPN won't connect. What should I check?", "referenceResponse": "Check your internet connection, then restart the VPN client.", "category": "Network"}
{"prompt": "How do I request a new laptop?", "referenceResponse": "Submit a hardware request form in the IT portal.", "category": "Hardware"}
```

- `prompt`: the question sent to the model.
- `referenceResponse`: the answer you expect from a good response.
- `category`: optional; the report can group scores by it, for example Access or Network questions.

A set of real questions like these, drawn from your own tickets, is the closest test of fit for your use case.

## Does it meet the business objective?

A high score is not the end goal. Ask whether the model meets your business objectives:

- **Productivity**: does it save time? Do support agents close tickets faster with the assistant's draft replies?
- **User engagement**: do people keep using it, and do they rate the answers as helpful?
- **Task completion**: do users get the job done, such as resetting a password, without needing a person?

Measure these before and after launch so you can compare.

## Try it

This creates a small S3 bucket and runs one short job. You pay only for the tokens of a few prompts; check the current Amazon Bedrock pricing page first. Use US East (N. Virginia) us-east-1.

1. Save the three JSON lines above as `eval.jsonl` on your computer.
2. In the Amazon S3 console, create a bucket with a unique name (for example `my-eval-bucket-12345`) and upload `eval.jsonl`.
3. In the Amazon Bedrock console, open **Evaluations** and create an automatic model evaluation. Choose Amazon Nova Micro, the task type **Question and answer**, your dataset in S3 and an output folder in the same bucket. Let the console create the service role. If the console asks you to request model access, do that first.
4. Wait for the job to show **Completed**, then open the report. Read the metric scores and a few individual responses.
5. Clean up: delete the output folder, the `eval.jsonl` object and the bucket.

Console menu names change over time; if a step looks different, check the current Amazon Bedrock documentation.

## Exam tips

- Tone, brand voice or helpfulness in the scenario points to **human evaluation**.
- "Standard comparison across models" points to **benchmark datasets**; remember they don't prove fit for your own use case.
- "Evaluate a model on Bedrock with our own prompts in S3" points to **Amazon Bedrock Model Evaluation**.
- A model grading another model's answers at scale is **LLM-as-a-judge**.
- Evaluation results support responsible AI (Domain 4): documented scores for toxicity and robustness help make a model choice transparent.

## Key terms

- **Evaluation**: planned, repeatable testing of a model, with recorded results.
- **Human-in-the-loop evaluation**: people rate the model's outputs.
- **Benchmark dataset**: a standard set of questions with known answers for comparing models.
- **Representative prompts**: test prompts that match the real requests and their mix.
- **Amazon Bedrock Model Evaluation**: the Bedrock feature that runs automatic, LLM-as-a-judge and human evaluation jobs.
- **LLM-as-a-judge**: an evaluator model grades another model's answers against criteria.
- **JSON Lines**: a file format with one JSON object per line.
