# Customizing models on Amazon Bedrock: fine-tuning, distillation and Custom Model Import

An insurance company wants claim summaries in one strict house style, with its own vocabulary, thousands of times a day. Long prompts full of examples get close, but they are slow and expensive, and the style still drifts. Another team has already trained an open-weight model elsewhere and wants to run it without managing servers. Both are customization questions, and Amazon Bedrock offers several answers. The first step is knowing when you need any of them.

## Try prompting and RAG first

Customization costs time, money and training data, and every customized model has to be maintained. Climb the ladder one step at a time:

1. **Prompt engineering**: clear instructions, examples and output formats. Cheap and instant to change.
2. **Retrieval Augmented Generation (RAG)**: give the model your current documents at request time. This is the right answer when the model lacks **facts**, especially facts that change.
3. **Customization**: change the model's weights. Choose it when you need a **consistent style, format or task skill** that prompting can't hold, or a **smaller, cheaper model** that does one task as well as a large one.

Fine-tuning is a poor way to teach facts that change every week: the model can't cite them, and you would have to retrain to update them.

## Fine-tuning

**Fine-tuning** trains a base model on **labelled examples**: inputs with the outputs you want. On Bedrock you upload them as **JSONL in Amazon S3**, one example per line, as prompt and completion pairs or in a conversation format, depending on the model. Check the model's data format in the documentation.

You set **hyperparameters** such as the number of **epochs** (passes over the data), the **learning rate** and the **batch size**. Names and allowed ranges vary by model. You can add a **validation dataset**, and the job reports training and validation loss. Validation loss that rises while training loss falls is a sign of overfitting: the model is memorising examples instead of learning the task.

Quality beats quantity. A few hundred clean, consistent examples usually beat thousands of noisy ones.

## Continued pre-training

**Continued pre-training** uses **unlabelled** text, such as internal manuals, contracts or research papers, to teach the model a domain's vocabulary and background knowledge. There are no input and output pairs, just raw text. It suits a specialised field whose language a general model handles badly. You often follow it with fine-tuning to teach the actual task.

## Reinforcement fine-tuning

**Reinforcement fine-tuning** replaces fixed labels with a **reward function** that grades each answer the model produces, for example by checking that the output is valid, that a calculation is correct or that a judge model rates it highly. The model learns to produce answers that score well. It helps when there are many acceptable answers but a clear way to score them. It is offered for selected models, such as Amazon Nova 2 Lite and some open-weight models; check the current list.

## Model distillation

**Model distillation** transfers a skill from a large **teacher** model to a smaller **student** model. You provide prompts (and optionally example responses); the teacher generates high-quality responses, and Bedrock uses that synthetic data to fine-tune the student. The result is a **custom student model** that handles your task with lower latency and cost than the teacher. Only supported teacher and student pairs can be used; check the documentation.

## Custom Model Import

**Custom Model Import** brings open-weight models you have already trained or fine-tuned elsewhere into Bedrock. You point Bedrock at the model files in Amazon S3 (or at a SageMaker AI model) for a **supported architecture**, such as Llama, Mistral or Qwen. After import you call it with the same Bedrock runtime APIs, including Converse, with no servers to manage, and it is billed on demand. Check the current documentation for supported architectures and pricing.

## Serving a custom model

A customized model isn't served automatically:

- **On-demand custom model deployment**, where the model supports it, lets you call the custom model and pay per use.
- **Provisioned Throughput** gives dedicated capacity and is still required for some custom models.

Training data, outputs and the custom model can be encrypted with your own **AWS KMS** customer managed key, and customization jobs can run with VPC settings so training data stays private.

## Worked example

The insurance team collects 800 approved claim summaries and starts a fine-tuning job:

```python
import boto3

bedrock = boto3.client("bedrock", region_name="us-east-1")

bedrock.create_model_customization_job(
    jobName="claims-style-ft-1",
    customModelName="claims-summary-v1",
    roleArn="arn:aws:iam::111122223333:role/BedrockCustomizationRole",
    baseModelIdentifier="<base-model-id>",
    customizationType="FINE_TUNING",
    trainingDataConfig={"s3Uri": "s3://amzn-s3-demo-bucket/train/claims.jsonl"},
    validationDataConfig={"validators": [{"s3Uri": "s3://amzn-s3-demo-bucket/val/claims.jsonl"}]},
    outputDataConfig={"s3Uri": "s3://amzn-s3-demo-bucket/output/"},
    hyperParameters={"epochCount": "2", "batchSize": "1", "learningRate": "0.00001"},
)
```

They compare the custom model with the base model and a long few-shot prompt on a held-out evaluation set, then deploy it on demand. Customization jobs and Provisioned Throughput can cost a lot, so check the current pricing page before you run one.

## Try it

1. Open **Amazon Bedrock** in the console and find **Custom models** (or a similar label).
2. Choose **Create** and look at the job types offered and which base models each supports. Don't submit a job.
3. Open **Imported models** and read the import form: model source, KMS key and name.
4. Clean up: nothing was created, so there is nothing to delete.

## Exam tips

- "The model lacks current company facts" points to **RAG**; "it must follow our exact style or format" points to **fine-tuning**.
- **Labelled** prompt and completion pairs mean fine-tuning; **unlabelled** domain text means continued pre-training.
- "A smaller, cheaper model that performs like the large one" points to **distillation**.
- "Run our own fine-tuned Llama or Mistral model serverlessly" points to **Custom Model Import**.
- Remember serving: on-demand custom model deployment where supported, otherwise **Provisioned Throughput**.

## Key terms

- **Fine-tuning**: training a base model on labelled examples.
- **Continued pre-training**: training on unlabelled domain text.
- **Reinforcement fine-tuning**: training with a reward function that scores outputs.
- **Distillation**: a teacher model's outputs train a smaller student model.
- **Custom Model Import**: bringing supported open-weight models into Bedrock.
- **Epoch**: one full pass over the training data.
