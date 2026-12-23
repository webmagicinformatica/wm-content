# Deployment types in Foundry: Global Standard, Data Zone, Provisioned and Batch

A bank in Europe wants to use a chat model, but its compliance team has one rule: customer prompts must be processed inside the EU. A retailer wants to summarise millions of product reviews overnight for the lowest possible price. A call-centre app needs fast, steady answers at peak hours. All three can use the same model. What changes is the **deployment type** they choose in Microsoft Foundry.

## What a deployment is

Before an app can call a model, you **deploy** it in your Foundry resource. A deployment has:

- a **deployment name**, which your code uses to call it (it can differ from the model name);
- a **model version**;
- a **deployment type**, which decides where your data is processed and how you pay;
- a **tokens-per-minute (TPM) limit**, the rate limit for that deployment.

When your app sends more tokens per minute than the limit allows, the service answers with HTTP **429 Too Many Requests**. That is throttling: wait and retry, send fewer or shorter requests, or ask for more quota.

## The three families

Deployment types fall into three groups: **standard** (pay per token), **provisioned** (reserved capacity) and **batch** (discounted, asynchronous). Each comes in a global, a data zone or a regional flavour, which decides where your prompts are processed. Data stored at rest stays in the geography you chose either way.

| Type | Where prompts are processed | How you pay | Best for |
|---|---|---|---|
| Global Standard (default) | Any Azure region | Per token | Getting started, most apps |
| Data Zone Standard | Inside one data zone, such as the US or the EU | Per token | Data residency rules |
| Standard | Inside one Azure geography | Per token | Stricter, single-geography rules |
| Global, Data Zone or Regional Provisioned | Global, data zone or geography | Reserved provisioned throughput units (PTUs) | Steady, high-volume, low-latency traffic |
| Global or Data Zone Batch | Global or data zone | About half the standard price | Large jobs that can wait |

There is also a **Developer** type, used only to evaluate fine-tuned models, with no service level agreement.

You can combine the two choices: provisioned comes in global, data zone and regional flavours, and batch in global and data zone flavours, so reserved capacity or batch pricing can still respect residency rules.

## Standard: pay as you go

**Global Standard** is the default. Microsoft routes each request to wherever there is capacity, so it has the lowest price, the widest region coverage, and it usually gets new models first. It is "best effort": when the service is busy, response times can vary.

**Data Zone Standard** keeps processing inside a data zone, such as the United States or the European Union. **Standard** keeps it inside a single Azure geography. Some organisations must show exactly where their data is handled, and a data zone or a geography gives them that boundary. You give up some capacity and price advantage in exchange.

## Provisioned: reserved capacity

With a **provisioned** deployment you reserve throughput, measured in **provisioned throughput units (PTUs)**. You pay for the reserved capacity whether you use it or not. In return you get guaranteed throughput and steadier latency. It suits large, predictable workloads such as a busy production chat app. It is a poor fit for a prototype with a few calls a day.

## Batch: cheap and patient

A **batch** deployment takes a file of many requests, processes them asynchronously and returns the results within a **24-hour target**, at about **50% of the standard price**. Nobody waits for each answer, so it suits overnight work such as classifying, summarising or translating large collections of documents. It is the wrong choice when a person is waiting in a chat window.

## Worked example

| Requirement | Deployment type |
|---|---|
| "Customer prompts must be processed only inside the EU" | Data Zone Standard (EU data zone) |
| "Summarise millions of reviews overnight at the lowest cost" | Global Batch |
| "Guaranteed throughput and steady latency at peak hours" | Provisioned |
| "A team is trying a new model for the first time" | Global Standard |
| "The app gets 429 errors at busy times" | The TPM limit is reached: retry with a pause, reduce tokens, or raise the quota |

## Try it

1. In the Foundry portal (ai.azure.com), open a model from the catalog and select **Deploy**, then the option to customise the deployment.
2. Open the **Deployment type** list and read the options offered for that model in your region. Not every model offers every type.
3. Look at the **Tokens per minute rate limit** setting and the quota it shows.
4. Cancel without deploying, or, if you did deploy, delete the deployment from **Build** > **Models**. Portal labels change from time to time; look for the same settings by name.
5. Clean up: nothing to delete if you cancelled.

## Exam tips

- "Data must stay in the EU" or "data residency" points to **Data Zone Standard** (or a data zone or regional type).
- "Guaranteed throughput", "predictable latency" or "reserved capacity" points to **Provisioned**.
- "Large volume, not urgent, lowest cost" points to **Batch**.
- "Getting started" or "lowest price with the newest models" points to **Global Standard**.
- A **429** error means the deployment's tokens-per-minute limit was reached.

## Key terms

- **Deployment**: a named instance of a model version in your Foundry resource that apps call.
- **Deployment type**: the setting that decides where prompts are processed and how you are billed.
- **Data zone**: a group of Azure regions in one area, such as the US or the EU, used for data residency.
- **Tokens per minute (TPM)**: the rate limit of a standard deployment.
- **Provisioned throughput unit (PTU)**: a unit of reserved model capacity.
- **Throttling**: the service refusing extra requests with HTTP 429 when a limit is reached.
