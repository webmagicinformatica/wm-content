# Amazon Bedrock: foundation models as a managed service

Imagine your team wants a chatbot that summarises support tickets. The first questions come quickly. Do you need to buy GPU servers? Do you need a contract with each AI company whose model you want to try? Do you need to learn a different API for every model? Amazon Bedrock exists so that the answer to all three is no.

## What Amazon Bedrock is

Amazon Bedrock is a managed AWS service that gives you **foundation models through one API**. A foundation model is a large model pre-trained on broad data that you can adapt to many tasks, such as summarising, answering questions or generating images.

- **Many models, one place.** The models come from Amazon's own family, **Amazon Nova**, and from other AI companies. The model catalog shows the current list, and it changes over time.
- **Serverless.** You don't choose instance types, patch servers or plan capacity. AWS runs the models for you.
- **Pay per use.** With on-demand use you pay per token, the small pieces of text a model reads and writes. Input and output tokens are priced separately. Check the current Amazon Bedrock pricing page for prices.

## How you work with models: catalog, playgrounds and the Converse API

A team usually moves through three steps.

1. **Model catalog.** Each model is listed with its provider, the kinds of input and output it supports (text, images and so on) and its documentation. If the console asks you to request access or accept terms for a model, you do that once.
2. **Playgrounds.** You type a prompt in the console, change settings such as temperature, and see the answer, the token counts and the latency. No code is needed.
3. **Converse API.** When you build an application, it calls the Converse API. It uses the same request and response shape for many different models, so switching models is often just a change of model ID. Some features differ by model, so check the documentation for what each model supports.

## The building blocks

Around the models, Bedrock adds managed features, so you don't build every part of a generative AI application yourself.

| Building block | What it does |
|---|---|
| Knowledge Bases | Retrieval augmented generation (RAG): the model answers from your own documents, with citations |
| Agents | The model plans steps and calls tools, such as your APIs or a knowledge base, to complete a task |
| Guardrails | Safety policies on prompts and responses: denied topics, content filters, masking personal data |
| Prompt Management | Stores prompts as templates with variables and versions |
| Model Evaluation | Compares models on your own test prompts |
| Custom models | Customise supported models, for example by fine-tuning on your own examples |

A common path is to start with prompting, add a knowledge base for your own data, wrap it in a guardrail, and only customise a model if that is still not enough.

## Your data, security and compliance

Security teams usually ask first: what happens to our prompts?

- Bedrock **does not use your prompts and outputs to train its base models**, and does not share them with the model providers.
- Your data stays in the **Region you choose**, unless you turn on a feature that routes requests across Regions, such as cross-Region inference. Check the current Bedrock data protection documentation for the details.

Bedrock runs on AWS infrastructure, so the usual AWS controls apply:

- **IAM** (Identity and Access Management) policies decide which users and applications can call which models.
- **Encryption**: data is encrypted at rest with AWS KMS (Key Management Service) keys and in transit with TLS.
- **AWS PrivateLink** lets applications in your VPC reach Bedrock without using the public internet.
- **AWS CloudTrail** records every Bedrock API call: who made it and when.

Responsibility is shared. Under the **AWS shared responsibility model**, AWS secures the infrastructure and runs the service; you decide who has access, what data you send, which safety policies (such as guardrails) you apply and how you use the outputs. Bedrock is also in scope for common compliance programmes, such as SOC and ISO; check AWS Services in Scope and the reports in AWS Artifact for the current list.

## Why businesses use it

Compare Bedrock with hosting a model yourself, for example on Amazon EC2 or a SageMaker AI endpoint.

| Host your own model | Amazon Bedrock |
|---|---|
| Run and patch GPU servers | No infrastructure to manage |
| Set up hosting before testing an idea | Call an API straight away |
| Pay for capacity even when idle | Pay per use on demand |
| Each model may bring its own interface | One API for many models |

These differences give the business advantages you will often hear: a **low barrier to entry**, **speed to market**, **no infrastructure** and **cost-effectiveness**. Self-hosting still makes sense when you need full control over the model and how it runs.

## Worked example: one call with the Converse API

This Python example uses the AWS SDK (boto3). It asks Amazon Nova Lite for a short answer and prints the reply and the token usage. Copy the exact model ID from the model catalog, because IDs differ by model and Region.

```python
import boto3
client = boto3.client("bedrock-runtime", region_name="us-east-1")

response = client.converse(
    modelId="amazon.nova-lite-v1:0",
    messages=[{"role": "user",
               "content": [{"text": "Explain a foundation model in two sentences."}]}],
    inferenceConfig={"maxTokens": 300, "temperature": 0.2},
)

print(response["output"]["message"]["content"][0]["text"])
print(response["usage"])
```

- The client talks to the Bedrock runtime in your chosen Region.
- `converse` takes a model ID, a list of messages and inference settings: here at most 300 output tokens and a low temperature for a focused answer.
- `usage` shows the input and output tokens you are billed for.

The same call with the AWS CLI:

```bash
aws bedrock-runtime converse \
  --region us-east-1 \
  --model-id amazon.nova-lite-v1:0 \
  --messages '[{"role":"user","content":[{"text":"Explain a foundation model in two sentences."}]}]' \
  --inference-config '{"maxTokens":300,"temperature":0.2}'
```

To try another provider's model, change only the model ID.

## Try it

This uses the console only. You pay for the few tokens you send and receive; check the current Amazon Bedrock pricing page.

1. Sign in to the AWS console and choose a Region where Amazon Bedrock is available, for example US East (N. Virginia).
2. Open **Amazon Bedrock** and go to the **model catalog**. Find **Amazon Nova Lite** and read its card: provider, input and output types.
3. Open the model in the **chat playground**. If the console asks you to request access or accept terms, do it.
4. Send: `Explain what a foundation model is in two sentences.` Look at the metrics for input tokens, output tokens and latency.
5. Raise the temperature, send the same prompt again and compare the answers.
6. Clean up: playground chats create no resources, so there is nothing to delete.

Menu labels can change; if yours differ, check the current Amazon Bedrock documentation.

## Exam tips

- "Managed access to many foundation models, no servers, pay per use" points to **Amazon Bedrock**.
- Remember that Bedrock does **not** use your prompts and outputs to train base models.
- Match the need to the building block: your own documents with citations is **Knowledge Bases**; safety and PII masking is **Guardrails**; multi-step tasks with tools is **Agents**; versioned prompts is **Prompt Management**; comparing models is **Model Evaluation**.
- Advantages are often worded as accessibility, lower barrier to entry, speed to market and cost-effectiveness.
- Security answers for Bedrock use familiar AWS services: IAM, KMS encryption, PrivateLink and CloudTrail.

## Key terms

- **Foundation model**: a large model pre-trained on broad data and adapted to many tasks.
- **Amazon Nova**: Amazon's own family of foundation models, available in Bedrock.
- **Model catalog**: the Bedrock list of available models and their details.
- **Playground**: a console page for trying prompts and settings without code.
- **Converse API**: one request and response shape for calling many Bedrock models.
- **Token**: a small piece of text a model reads or writes; the unit of on-demand pricing.
- **Serverless**: AWS runs the infrastructure; you only call the service.
