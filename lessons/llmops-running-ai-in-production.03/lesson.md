# Hosted APIs, managed platforms or self-hosting: where your models run

Sooner or later two questions arrive. Security asks where user questions go when they leave your network. Finance asks what the feature will cost at ten times today's traffic. Both depend on where your models run.

A useful picture: a taxi, a rental car, or owning a car. Owning is cheapest only if you drive a lot, and only if you can do the maintenance yourself.

## The three options

| | Provider API | Managed cloud platform | Self-hosted open weights |
|---|---|---|---|
| Examples | OpenAI, Anthropic, Google | Amazon Bedrock, Microsoft Foundry (formerly Azure AI Foundry), Vertex AI | vLLM, SGLang or Ollama on your GPUs or cloud GPUs |
| Control | Low: the provider's models and settings | Medium: many models, your cloud's controls | High: you choose model, version and server |
| Effort | Lowest | Low | Highest: you run the servers |
| Cost curve | Grows with tokens | Grows with tokens (some offer reserved capacity) | Mostly fixed GPU time, cheap only when busy |
| Data path | To the provider, under their terms | Stays in your cloud provider's environment, under its terms | Stays where you run it |

**Provider APIs** give you the newest models with the least work. **Managed platforms** host models from several makers and use your cloud's identity, private networking and billing, which often simplifies compliance and procurement. **Self-hosting** means you download open-weight models and serve them with an inference server.

## What drives the choice

- **Data residency and privacy terms**: which regions may process the data, what is stored and for how long, and whether it can be used for training. Read the current terms, not a blog post.
- **Quality needed**: can an open model you can run handle the task as well? Test on your own examples.
- **Latency**: network distance, model size and how busy the servers are.
- **Cost at your volume**: per-token pricing is easy at low volume; fixed GPU cost only wins when utilisation is high.
- **Operational skill**: does your team know how to run GPU servers, inference servers and model upgrades?
- **Rate limits and capacity guarantees**: hosted options limit requests and tokens per minute; some sell reserved or provisioned throughput.
- **Vendor lock-in**: an OpenAI-compatible interface and a gateway make it easier to move.

## Self-hosting costs more than the GPU

The GPU bill is visible. The rest is not:

- capacity planning and load testing;
- upgrades of the inference server and of model versions;
- security patching of images, drivers and dependencies;
- monitoring and on-call for a critical service.

Self-hosting tends to pay off in three situations: steady, high volume that keeps GPUs busy; strict data control that rules out sending data elsewhere; or a small, fine-tuned model that does one narrow job well and cheaply.

## Hybrid is normal

Many teams combine options: a hosted frontier model for hard requests and a small self-hosted model for simple or private ones. Both sit behind one AI gateway, so applications call one endpoint and routing rules decide where each request goes. If one side fails, the other can act as a fallback, after you have evaluated it.

## Worked example

The Nimbus Notes helpdesk answers questions about a note app. Most questions are simple ("How do I reset my password?"); a few are complex billing disputes. A sensible plan:

1. Start with a provider API or managed platform while volume is low and you are still learning what users ask.
2. Measure: tokens per request, requests per day, and eval scores per question type.
3. If volume grows and evals show a small open model handles the simple questions, route those to a self-hosted model and keep the hard ones on the hosted model.
4. Revisit the decision when prices, terms or volumes change.

In the labs you self-host on a CPU with Ollama, which is ideal for learning and costs nothing, but it is not a production serving setup.

## Try it

1. Pick one AI feature you know. Write its daily request volume, the data it handles and the latency users expect.
2. Score each of the three options from 1 to 3 on data, quality, latency, cost at volume, skills and lock-in.
3. Write down what would make you change the decision (for example, volume above a level or a new data rule).
4. Check one provider's current pricing and data terms pages and note the date you checked.

## Common mistakes

- Comparing only token prices with GPU prices, and ignoring people and on-call time.
- Choosing self-hosting for privacy without checking whether a managed platform's terms already meet the requirement.
- Assuming a self-hosted open model matches a frontier model without running your own evals.
- Copying prices or limits from memory or old articles; they change often.

## Key terms

- **Provider API**: a model maker's hosted API, paid per token.
- **Managed cloud platform**: a cloud service hosting models from several makers inside your cloud account's controls.
- **Open-weight model**: a model whose weights you can download and run.
- **Inference server**: software that loads a model and serves requests, such as vLLM.
- **Hybrid routing**: sending different requests to different models behind one gateway.
