# Running custom and imported models: on-demand deployment, Provisioned Throughput and Custom Model Import

A developer fine-tunes a model on a Friday, sets up Provisioned Throughput to test it, runs ten prompts and goes home. On Monday the bill shows a whole weekend of hourly charges for a model nobody used. A custom model isn't like a base model you simply call: it has to be **served**, and how you serve it decides what you pay.

## A custom model must be deployed first

A base serverless model on Amazon Bedrock is ready to call by its model ID. A **custom model** (from fine-tuning, reinforcement fine-tuning or distillation) is not. You choose a serving option first:

| Option | How you pay | Fits |
|---|---|---|
| On-demand deployment | Per token, like a base model | Supported models; spiky or low traffic; testing |
| Provisioned Throughput | Model units billed by the hour, with or without a term commitment | Steady, high traffic; models without on-demand support |

**On-demand deployment** is available for supported custom models. You create a deployment and call it; you pay for the tokens you use, and nothing while it's idle. Check the documentation for which models and Regions support it.

**Provisioned Throughput** reserves capacity in **model units**. You buy a number of units, and each unit gives a certain throughput (check the documentation for your model). It bills **every hour it exists**, whether or not you send requests. A term commitment lowers the hourly rate; no commitment lets you delete it any time.

The rule for Provisioned Throughput: create it for real traffic, and **delete it when you stop**. It's the same habit as for any reserved cloud capacity: if nobody is sending requests, it shouldn't exist.

## Custom Model Import

**Custom Model Import** brings open-weight models you trained or fine-tuned elsewhere into Bedrock. You upload the model weights (from S3 or SageMaker AI) for a **supported architecture**, such as Llama, Mistral or Qwen, and Bedrock serves the model as a **serverless** model. You then call it with the same Bedrock APIs, IAM and logging as other models.

This fits teams that already train models with their own tools but want Bedrock's managed serving and security. Supported architectures and sizes change, so check the current list.

## Other ways to run models

- **Bedrock Marketplace** models run on endpoints you deploy and pay for by **instance hour**.
- **Amazon SageMaker AI endpoints** give full control of the instance, container and scaling, also billed by instance hour.

Both bill while the endpoint runs, like Provisioned Throughput. Delete endpoints you no longer need. Whenever you see hours in a billing unit, add the resource to your clean-up list on the day you create it.

## A simple decision

1. **Is the base model good enough** with prompts and RAG? Then use it. Stop here.
2. If not, does **evaluation** show a gap you can't close with prompts or RAG? Then customise.
3. Pick the **cheapest serving option** that meets your latency and throughput needs:
   - on-demand deployment if your model supports it and traffic is moderate or uneven;
   - Provisioned Throughput when traffic is steady and high enough to keep the units busy, or when on-demand isn't offered for the model.
4. If you trained the model outside AWS on a supported architecture, consider **Custom Model Import**.

## Worked example: Ridgeway Gear's style model

The team's fine-tuned house-style model handles a few hundred chats a day, with quiet nights. On-demand deployment is supported for their base model, so they use it: they pay per token and nothing at night. Provisioned Throughput would bill every hour, including the quiet ones, for capacity they don't need. They write a reminder in the clean-up checklist: if anyone tests Provisioned Throughput, delete it the same day.

## Try it

1. In the Amazon Bedrock console, find where custom models, imported models and Provisioned Throughput are listed.
2. Check that the Provisioned Throughput list is empty. If anything is there that you don't need, delete it.
3. Read the Custom Model Import page and note which architectures are listed today.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Creating Provisioned Throughput for a quick test and forgetting to delete it.
- Assuming a custom model can be called like a base model without deploying it.
- Choosing Provisioned Throughput for low, spiky traffic that on-demand would serve for less.
- Leaving Marketplace or SageMaker AI endpoints running after a demo.

## Key terms

- **On-demand deployment**: serving a supported custom model with per-token billing.
- **Provisioned Throughput**: reserved capacity in model units, billed by the hour.
- **Model unit**: one block of Provisioned Throughput capacity.
- **Custom Model Import**: bringing open-weight models of supported architectures into Bedrock as serverless models.
- **Instance hour**: the billing unit for endpoints you deploy, such as Marketplace or SageMaker AI.
