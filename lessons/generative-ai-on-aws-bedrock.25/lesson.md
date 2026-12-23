# Amazon Bedrock evaluations: automatic, LLM-as-a-judge and human model evaluation

Ridgeway Gear has a test set of help-desk questions and two candidate models, Nova Micro and Nova Lite. Scoring hundreds of answers by hand would take days. Amazon Bedrock evaluations run the test set through a model, score every answer and give you a report. This page covers the three kinds of model evaluation job and how to read the results.

## Three kinds of evaluation job

| Job type | Who scores | Best for |
|---|---|---|
| Programmatic (automatic) | Built-in algorithms | Fixed tasks with clear metrics |
| LLM-as-a-judge | A second model, the judge | Open answers at scale |
| Human | Your own team, in a work portal | Subjective quality, tone, brand voice |

### Programmatic jobs

You choose a **task type**: general text generation, summarisation, question and answer, or classification. Then you choose **metrics** such as **accuracy**, **robustness** (does the answer stay stable when the input changes slightly) and **toxicity**. You can use a built-in prompt dataset or your own.

Programmatic jobs are cheap and repeatable. Accuracy suits a classification task, like sorting emails into returns or shipping, but these metrics are coarse for open-ended help-desk answers.

### LLM-as-a-judge jobs

A **generator** model answers each prompt; a **judge** model scores each answer. Built-in metrics include **correctness**, **completeness**, **faithfulness**, **helpfulness**, **coherence** and **harmfulness**. Each score comes with an **explanation**, so you can see why an answer lost points.

You can also define **custom metrics**: write the rubric and the rating scale yourself, for example "follows the Ridgeway Gear returns policy and offers a next step".

### Human evaluation

Your own team rates responses through a **work portal**. You define the rating method and instructions. Use it when quality is subjective, or to check that the judge model agrees with people on a sample.

## Inputs and outputs

- A **prompt dataset** in JSONL in an S3 bucket: one JSON object per line.
- A **results folder** in S3, where the job writes its output and report data.
- A **service role** that can read the dataset, write the results and call the models. The console can create it for you.

A dataset line for an LLM-as-a-judge job looks like this:

```json
{"prompt": "Can I return boots I've worn?", "referenceResponse": "Only if they are faulty.", "category": "returns"}
```

`referenceResponse` gives the judge something to compare against, and `category` lets the report break scores down by group.

**Bring your own inference responses**: if your application uses a model outside Bedrock, or a pipeline you can't call from the job, you can put the responses in the dataset and evaluate them without Bedrock generating anything.

## Reading the report

1. **Averages per metric**: the headline comparison between models or prompts.
2. **The distribution**: an average of 0.8 can hide a cluster of very bad answers.
3. **Individual low-scoring examples**: open them, read the judge's explanation and learn what to fix.

The low-scoring examples are often the most useful part. They show patterns, such as "always forgets the 30-day limit", that you can fix in the prompt or the documents.

## Cost

You pay for the model inference the job uses: the generator's tokens and the judge's tokens. There is no separate fee to describe here; check the pricing page. Algorithms are nearly free to run, a judge costs model tokens, and people cost time. Keep datasets small while you iterate (10 to 30 prompts), then run the full set before a decision.

## Worked example: Nova Micro versus Nova Lite

1. Upload `ridgeway-eval.jsonl` with 10 prompts and reference answers to S3.
2. In Amazon Bedrock > Evaluations, create an LLM-as-a-judge job: generator Nova Micro, a judge model from the list, metrics correctness, completeness and helpfulness, the dataset path and a results path.
3. Create a second job with Nova Lite as the generator.
4. When both finish, compare the averages, open the lowest-scoring answer in each, and weigh the scores against each model's price on the pricing page. If Nova Micro scores nearly as well, its lower price may win; if it misses must-refuse cases, the scores show that before customers do.

## Try it

1. Create a small JSONL file with five prompts and reference answers and upload it to an S3 bucket in us-east-1.
2. Start an LLM-as-a-judge job with Nova Micro as the generator.
3. When it finishes, read the report and one explanation.
4. Clean up: delete the results prefix and the dataset, or keep them for the evaluation lab.

## Common mistakes

- Using a programmatic job for open answers where accuracy says little.
- Reading only the averages and never opening the low-scoring examples.
- Forgetting that the service role needs access to both S3 paths.
- Running a large dataset on every small change and paying for it each time.

## Key terms

- **Generator**: the model being evaluated.
- **Judge**: the model that scores the generator's answers.
- **Custom metric**: a rubric and scale you define for the judge.
- **Prompt dataset**: the JSONL file of prompts and reference answers in S3.
- **Bring your own responses**: evaluating answers produced outside the job.
