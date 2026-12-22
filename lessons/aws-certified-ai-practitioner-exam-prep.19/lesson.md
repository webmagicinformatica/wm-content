# Bedrock costs: on-demand, batch, provisioned throughput, cross-Region inference and custom models

A chatbot that costs almost nothing during testing can cost real money once a whole company uses it. Amazon Bedrock gives you several ways to pay for and run models. Each one trades something, such as speed, availability or commitment, for a lower or more predictable bill. If you understand these options, you can explain a Bedrock bill and pick the right option for a workload.

## What you pay for

When an application sends a prompt to a model and gets an answer back, that call is **inference**. Inference is usually the largest part of a Bedrock bill. Customising a model adds its own costs on top.

There are four main ways to pay for inference:

| Option | How you pay | Best for |
|---|---|---|
| On-demand | Per input and output token, no commitment | Spiky, low or unpredictable traffic |
| Batch inference | Per token, at a lower price; results arrive later | Large offline jobs |
| Provisioned throughput | Per model unit, per hour, while it exists | Steady, high traffic; some custom models |
| Cross-Region inference | Requests routed across Regions | More throughput and availability at peaks |

Check the current Amazon Bedrock pricing page for the actual prices. They differ by model and by Region.

## On-demand

On-demand is the default. You pay for the **input tokens** you send and the **output tokens** you receive. Input and output tokens are priced separately, and output tokens usually cost more. There is nothing to set up and no commitment. When nobody uses the application, it costs nothing.

The limit is capacity. On-demand capacity is shared, and your account has quotas. At very busy times, requests can be throttled (slowed or refused).

## Batch inference

Batch inference is for large jobs that do not need an answer right away. You put many prompts in a file in Amazon S3. Bedrock processes them and writes the results back to S3 later. For supported models, batch is priced lower than on-demand. The trade is time: you give up a fast answer to get a lower price.

Typical uses are nightly summaries, classifying a backlog of documents, or generating product descriptions for a whole catalogue.

## Provisioned throughput

With provisioned throughput, you buy a number of **model units** for one specific model. Each unit gives a fixed amount of throughput, measured in tokens per minute. That capacity is reserved for you, so other customers' traffic does not slow you down.

The important point is how you pay. You are billed **by the hour for every model unit, for as long as it exists**, whether you send one request or a million. You can buy it with or without a commitment term, and longer terms usually lower the hourly rate. It pays off only when traffic is steady and high.

Some custom models can only be used through provisioned throughput.

## Cross-Region inference and regional coverage

Not every model is offered in every Region. Before you design around a model, check the model catalog in your Region.

**Cross-Region inference** lets Bedrock route your requests to other Regions, usually within the same geography. You use it by calling an **inference profile** instead of a single-Region model. When one Region is busy, your request can be served from another. You get more throughput and better availability during peaks, without buying reserved capacity.

The trade is location. A request may be processed in a different Region from the one you called. If you have data residency rules, check which Regions a profile can use. Check the pricing page for how cross-Region calls are billed.

## The price of customisation

Customising a model, for example with fine-tuning, adds three costs:

- **Training:** you pay for the customisation job, based on how much training data the model processes.
- **Storage:** each custom model has a monthly storage charge for as long as you keep it.
- **Hosting:** some custom models need provisioned throughput, while others can be called on demand. Check the documentation for the model you plan to customise.

This is why prompting and retrieval (RAG) are usually tried first. A custom model is an ongoing cost, not a one-off.

## Tradeoffs in one view

- **Responsiveness:** on-demand and provisioned throughput answer in real time; batch does not.
- **Availability and redundancy:** cross-Region inference spreads load across Regions; provisioned throughput guarantees capacity in one place.
- **Performance:** reserved capacity gives predictable throughput; shared capacity can be throttled.
- **Cost:** pay only for use (on-demand, batch) or pay for capacity whether you use it or not (provisioned throughput).

## Worked example: an IT help-desk assistant

| Part of the workload | Pattern | Choice |
|---|---|---|
| Employee chat during the day | Rises and falls with no pattern | On-demand |
| Nightly summaries of the day's tickets | Large, not urgent | Batch inference |
| A laptop rollout causing a sudden peak | Short burst | Cross-Region inference profile |
| Traffic later steady and heavy all day | Predictable, high | Provisioned throughput |

To estimate each on-demand or batch part, use the prices from the current pricing page:

```text
cost per day = requests per day x (input tokens per request x input price per 1,000 tokens / 1,000
                                  + output tokens per request x output price per 1,000 tokens / 1,000)
```

For provisioned throughput, the estimate is simpler: model units x hourly price x hours it exists.

## Try it

You create nothing billable here. Never confirm a provisioned throughput purchase: it starts hourly billing straight away.

1. Open the Amazon Bedrock pricing page and find Amazon Nova Lite. Note the on-demand price for input and output tokens and the batch price.
2. In the AWS console, set the Region to US East (N. Virginia) us-east-1, open Amazon Bedrock and browse the model catalog. Switch to another Region and compare which models appear.
3. Find the cross-Region inference profiles in the Bedrock console (the menu location changes; check the current documentation) and note which Regions a US profile for Nova Lite can use.
4. Optional, with the AWS CLI configured on your computer:

```bash
aws bedrock list-foundation-models --region us-east-1 --by-provider amazon --query "modelSummaries[].modelId"
aws bedrock list-inference-profiles --region us-east-1 --query "inferenceProfileSummaries[].inferenceProfileId"
```

The first command prints a list of Amazon model IDs available in us-east-1. The second prints inference profile IDs; geographic profiles start with a prefix such as `us.`.

5. Clean up: nothing was created, so there is nothing to delete.

## Exam tips

- "Steady, predictable, high volume" or "guaranteed throughput" points to **provisioned throughput**. Remember it bills hourly while it exists.
- "Large dataset, results not needed immediately" or "nightly" points to **batch inference** and a lower price.
- "Unpredictable traffic, no commitment" points to **on-demand**, billed per input and output token.
- "Higher throughput or availability during peaks across Regions" points to **cross-Region inference**.
- A custom model costs more than training: expect storage and hosting costs too.

## Key terms

- **Inference:** sending input to a model and getting output back.
- **On-demand:** pay-per-token use with no commitment.
- **Batch inference:** asynchronous processing of many prompts from S3 at a lower price.
- **Provisioned throughput:** reserved model capacity, bought in model units and billed hourly.
- **Model unit:** a fixed amount of throughput for one model.
- **Inference profile:** a resource that routes requests to a model across one or more Regions.
- **Cross-Region inference:** routing requests to other Regions for more throughput and availability.
- **Data residency:** rules about where data may be stored or processed.
