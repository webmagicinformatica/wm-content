# Amazon Bedrock evaluations: model evaluation, RAG evaluation and LLM-as-a-judge

A team must choose between two models for a customer-support assistant, and between two chunking settings for its knowledge base. Trying a few questions by hand in the playground gives an impression, not evidence. **Amazon Bedrock evaluations** run the same dataset through each candidate, score every answer with consistent metrics, and give you a report you can compare and share.

## Three kinds of model evaluation job

| Job type | How answers are scored | Good for |
|---|---|---|
| **Automatic (programmatic)** | built-in algorithms: **accuracy**, **robustness** and **toxicity** | quick, cheap checks on built-in or your own datasets |
| **Human** | your own work team rates answers in a review interface | subjective quality, high-risk domains, calibrating a judge |
| **LLM-as-a-judge** | a judge model scores each answer and explains the score | free-text quality at scale |

Automatic jobs use task types such as question answering, summarisation, text classification and general text generation. **Robustness** checks how much the output changes when the prompt is slightly perturbed, for example with typos. Human jobs let you define your own metrics and rating methods, such as thumbs up or down, a Likert scale or a comparison of two answers.

## LLM-as-a-judge

You choose a **generator** (the model or inference profile being tested) and a **judge** model from those the feature supports. Built-in judge metrics cover quality and responsible AI, including:

- **Correctness**, **completeness**, **faithfulness**, **helpfulness**, **coherence**, **relevance** and instruction following;
- **Harmfulness**, **refusal** and stereotyping.

Each score comes with the judge's **explanation**, so you can see why an answer lost points. When a built-in metric does not fit, add a **custom metric**: you write the judge prompt (the rubric) and the rating scale, for example "Does the answer follow our brand tone? 1 to 5".

You can also **bring your own responses**: instead of letting Bedrock call the generator, you include answers that your application already produced, from any model or system, and Bedrock judges them.

## RAG evaluation

For retrieval-augmented generation, a **knowledge base evaluation** job scores an Amazon Bedrock knowledge base, or your own RAG system's outputs:

- **Retrieve only**: judges the retrieved chunks with **context relevance** (are the chunks about the question?) and **context coverage** (do they contain everything the reference answer needs?).
- **Retrieve and generate**: judges the final answer with metrics such as **correctness**, **completeness**, **faithfulness** to the retrieved context, and **citation precision** and **citation coverage**.

Run retrieve-only jobs when you change chunking, embeddings or search settings; run retrieve-and-generate jobs when you change the prompt or the generator.

## Datasets and results

Datasets are **JSONL** files in **Amazon S3**: one JSON object per line with a prompt and, for metrics that need it, a **reference answer**. A model evaluation record looks like this:

```json
{"prompt": "Which AWS service stores objects in buckets?", "referenceResponse": "Amazon S3 stores objects in buckets.", "category": "storage"}
```

RAG evaluation records use a conversation format with the prompt and reference responses. Check the current Amazon Bedrock documentation for the exact fields, limits on the number of prompts, and the models each job type supports. The job needs a **service role** that can read the dataset, write results and call the models; the console can create one. Results land in an **S3 output location** you choose and appear as a **report** in the console, with average scores per metric, score distributions and per-prompt details.

## Worked example: two models, one decision

1. Upload 150 support questions with reference answers to S3 as JSONL.
2. Create two LLM-as-a-judge jobs on the same dataset with the same judge: one with a larger model, one with a smaller, cheaper model. Metrics: correctness, completeness, faithfulness and helpfulness.
3. Open both reports and **compare** them side by side in the console. The larger model leads by a small margin on completeness; the scores on correctness are close.
4. Add what the report does not show: **latency** and **cost** per answer from your own test runs or CloudWatch metrics.
5. Decision: the smaller model wins on cost and latency with near-equal quality. Keep the dataset; it becomes the regression test for every future change.

## Evaluating agents

Agents need more than answer quality: did the agent finish the task, pick the right tools and use sensible steps? For agents running on **Amazon Bedrock AgentCore**, **AgentCore Evaluations** scores agent behaviour, including **online evaluation** of live traces with built-in and custom evaluators, so quality is checked continuously in production.

## Try it

1. Create an S3 bucket, add the CORS rule that the Amazon Bedrock documentation requires for evaluation jobs created in the console, and upload a JSONL file with five prompts and reference answers.
2. In **Amazon Bedrock > Evaluations**, create an LLM-as-a-judge job with a low-cost supported generator, a supported judge, and the correctness and completeness metrics.
3. When it completes, open the report and read one explanation.
4. Clean up: empty and delete the bucket and delete the service role the console created.

## Exam tips

- "Score free-text answers at scale with explanations": **LLM-as-a-judge**. "Subject-matter experts must rate answers": **human evaluation job**.
- Toxicity, accuracy and robustness with built-in algorithms: **automatic (programmatic) evaluation**.
- Retrieval quality after a chunking change: **RAG evaluation, retrieve only**, with context relevance and coverage.
- A criterion no built-in metric covers: a **custom metric** with your own judge prompt.
- Answers from a system outside Bedrock: **bring your own responses**.

## Key terms

- **Generator and judge**: the model being tested, and the model that scores its answers.
- **Reference response**: the expected answer stored with each prompt in the dataset.
- **Context relevance and coverage**: retrieve-only metrics for the retrieved chunks.
- **Citation precision and coverage**: whether citations point to supporting sources, and whether claims are cited.
