# How foundation models are trained: pre-training, fine-tuning, continued pre-training and distillation

Your company's chatbot writes fluent English. But it stumbles over your industry's terms, it ignores the answer format your app needs, and it costs too much when it handles a million calls a day. Each of these problems points to a different kind of training. This page explains the four main kinds, what data each one needs and roughly what each one costs.

## What it is and why it matters

A **foundation model** (FM) is a large model trained on broad data, which you can then adapt to many tasks. Training can happen at four levels:

- **Pre-training**: the model learns general knowledge and language from a huge amount of unlabeled data.
- **Continued pre-training** (also called continuous pre-training): an existing model reads more unlabeled text from one domain, so it learns that domain's language.
- **Fine-tuning**: the model learns a specific task, output format or style from labeled examples.
- **Distillation**: a large **teacher** model trains a smaller **student** model, so you get similar results for your task at lower cost.

Knowing which level fits a problem helps you avoid paying for training you don't need.

## How each kind works

### Pre-training

Pre-training is where a model starts. It reads huge amounts of general text, such as books, websites and code, with no labels, and produces a **base model**. It needs enormous data and computing power, so model providers do it. A business almost never pre-trains a model itself.

### Continued pre-training

Continued pre-training takes a model that already exists and feeds it your domain's own documents, still without labels. The result is a model that knows your domain's vocabulary and phrasing, for example legal, medical or insurance language. It is cheaper than pre-training, but it still needs a large amount of domain text and a training job.

### Fine-tuning

Fine-tuning uses **labeled** examples: pairs of a prompt and the ideal answer. These pairs show the model exactly what a good answer looks like for your task, in your format and your style. It usually needs a much smaller set of good examples than continued pre-training, so it typically costs less.

### Distillation

Distillation starts with a large teacher model. The teacher answers your prompts, and the student model learns from those answers. Distillation has a training cost too, but the student it produces is smaller, faster and cheaper to run on every call.

## Side by side

| Kind | Data it takes | What it teaches | Who usually does it | Relative cost |
|---|---|---|---|---|
| Pre-training | Huge general text, unlabeled | General knowledge and language | Model providers | Highest |
| Continued pre-training | Domain documents, unlabeled | A domain's vocabulary | You, on a base model | High |
| Fine-tuning | Labeled prompt and answer pairs | A task, format or style | You, on a base model | Moderate |
| Distillation | Prompts answered by a teacher | The teacher's behaviour for your task | You | Training cost, then cheaper to run |

All four cost more than prompt engineering or RAG (retrieval-augmented generation). Try the cheapest approach that meets the need first.

## Customising models on AWS

**Amazon Bedrock** lets you create a customisation job. Depending on the base model, you can choose fine-tuning, continued pre-training or distillation. Not every model supports every method, so check the current list in the Bedrock documentation.

- The job reads your training data from Amazon S3 and produces a **custom model** that is private to your account.
- The base model doesn't change, and your data isn't used to train it.
- You pay for training, for storing the custom model and for running it. Some models need Provisioned Throughput to run a custom model. Check the current pricing page and documentation.

**Amazon SageMaker AI** gives you full control. You can fine-tune open models from SageMaker JumpStart or run your own training jobs, with more work for your team.

## Worked example

Asha's insurance firm stores training data in JSON Lines (JSONL) files in Amazon S3, one example per line.

For fine-tuning, each line is a labeled pair: a prompt, and the completion the firm wants back, such as a claim category.

```json
{"prompt": "Classify this claim: water leak in the kitchen", "completion": "Property damage"}
{"prompt": "Classify this claim: phone stolen from car", "completion": "Theft"}
```

For continued pre-training, each line is just text, like the firm's policy wording. There is no answer to copy, only language to absorb.

```json
{"input": "A deductible is the amount the policyholder pays before the insurer pays a claim."}
{"input": "Cover for accidental damage applies only when it is listed in the schedule."}
```

This simple format is used by some models. Others, such as Amazon Nova, use a conversation format, so check the documentation for the model you choose.

## Try it

This is a look-around only. You won't start a training job, because training jobs cost money.

1. Sign in to the AWS console and set the Region to US East (N. Virginia) us-east-1.
2. Open Amazon Bedrock and find the area for custom models or model customisation in the menu. The exact name can change, so check the current documentation if you can't see it.
3. Start the create flow for a customisation job and look at which methods (fine-tuning, continued pre-training, distillation) and which base models are offered. Note where it asks for an S3 location for training data.
4. Cancel before you submit anything.
5. Open Amazon SageMaker AI, go to JumpStart and open one model's page. Look for a fine-tune or train option. Don't click Deploy or Train.
6. Clean up: nothing was created. If you submitted a job by mistake, stop it and delete any custom model it produced.

## Exam tips

- A pile of **unlabeled** domain documents points to continued pre-training. **Labeled** prompt and answer pairs point to fine-tuning.
- "A smaller, faster, cheaper model that behaves like a larger one for our task" points to distillation.
- Pre-training from scratch has the highest cost and is done by model providers; it is rarely the right answer for a single company.
- Customisation costs more than prompting or RAG. Try the cheapest approach that meets the need first.
- A custom model in Bedrock is private to your account, and your data does not train the base model.

## Key terms

- **Foundation model**: a large model trained on broad data and adapted to many tasks.
- **Base model**: the model that pre-training produces, before any customisation.
- **Pre-training**: learning general knowledge from huge unlabeled data.
- **Continued pre-training**: further training on unlabeled domain text.
- **Fine-tuning**: training on labeled examples to teach a task, format or style.
- **Distillation**: a teacher model's answers train a smaller student model.
- **Custom model**: the private model a customisation job produces in your account.
- **JSON Lines (JSONL)**: a file with one JSON object per line.
