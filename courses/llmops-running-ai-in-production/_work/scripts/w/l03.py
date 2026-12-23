from h import *
L = Lesson("03", "llmops-where-models-run", "Provider API, managed platform or your own GPUs")
L.l("t1","title","Your security team asks where the helpdesk's questions go when they leave your network. Your finance team asks what it will cost at ten times today's traffic.")
L.l("t2","title","Both answers depend on one decision: where your models run. There are three main options, and each one trades control against effort.")
L.l("o1","options","Option one is a provider API. You call the model maker directly, for example OpenAI, Anthropic or Google, and pay per token.")
L.l("o2","options","Option two is a managed cloud platform, such as Amazon Bedrock, Microsoft Foundry or Vertex AI. It hosts many models, and it uses your cloud's identity, network and billing.")
L.l("o3","options","Option three is self-hosting. You run open-weight models yourself with an inference server such as vLLM, SGLang or Ollama, on your own GPUs or on GPUs rented in the cloud.")
L.l("o4","options","A simple way to picture it is taxi, car rental or owning a car. Owning is cheapest only if you drive a lot, and only if you can do the maintenance.")
L.l("d1","drivers","So what drives the choice? Start with data. Where may the data be processed, and what do the provider's privacy terms say about storage and training?")
L.l("d2","drivers","Then quality. Do the models you can run yourself handle your task well enough? Then latency, and the cost at your real volume, not at demo volume.")
L.l("d3","drivers","Then operations. Does your team have the skills to run GPU servers? And what rate limits and capacity guarantees does each option give you?")
L.l("d4","drivers","Finally, lock-in. How hard would it be to move later? An OpenAI-compatible interface and a gateway make that much easier.")
L.l("h1","hidden","Self-hosting is often presented as cheaper, so look at its hidden costs. The GPU bill is only the start.")
L.l("h2","hidden","Someone has to plan capacity, upgrade the server and the models, patch security issues, and be on call when it breaks at night.")
L.l("h3","hidden","Self-hosting pays off in three cases. Steady, high volume that keeps the GPUs busy. Strict data control. Or a small, fine-tuned model that does one job well.")
L.l("c1","contrast","Put the two ends side by side. With a provider API, you have little control over the model, but almost no operating effort.")
L.l("c2","contrast","Cost grows in a straight line with tokens. And your data travels to the provider, under their terms.")
L.l("c3","contrast","Self-hosted, you control the model and the data path, but you carry the effort. Cost is mostly fixed GPU time, so it only gets cheap when the GPUs stay busy.")
L.l("y1","hybrid","In practice, hybrid is normal. Applications call one gateway, a single endpoint, and routing rules decide where each request goes.")
L.l("y2","hybrid","A hosted frontier model takes the hard requests, and a small self-hosted model takes the simple or private ones.")
L.l("y3","hybrid","One warning. Provider terms, regions, models and prices change often. Check them on the provider's current pages when you decide, and again before you renew.")
L.l("w1","plan","Here is how that plays out for the Nimbus Notes helpdesk. While volume is low, start with a provider API or a managed platform, and learn what users actually ask.")
L.l("w2","plan","Measure tokens per request, requests per day, and eval scores for each type of question.")
L.l("w3","plan","If volume grows and evals show a small open model handles the simple questions, route those to it, and keep the hard ones on the hosted model.")
L.l("w4","plan","Then revisit the decision whenever prices, terms or volumes change. In the labs, Ollama on a CPU is perfect for learning, but it is not a production serving setup.")
L.l("q1","quiz","Quick question. A team serves a few hundred requests a day, has no GPU experience, and needs the model inside its existing cloud account for compliance. Which option fits best?")
L.l("q2","quiz","A managed cloud platform. It keeps identity, network and billing in their cloud, without the effort of running GPU servers at low volume.")
L.l("r1","recap","So, models run in three main places: a provider API, a managed cloud platform, or your own servers.")
L.l("r2","recap","Choose by data terms, quality, latency, cost at your volume, operational skill, capacity and lock-in.")
L.l("r3","recap","Self-hosting costs more than the GPU, and hybrid behind one gateway is a common answer.")
L.l("o9","outro","Next, we'll look at how inference works: prefill, decode, the KV cache and batching.")

L.s("title","title","Hosted APIs, managed platforms or self-hosting: where your models run",["Taxi, car rental or owning a car"])
L.s("options","bullets","Three places a model can run",["**Provider API**: OpenAI, Anthropic, Google","**Managed platform**: Amazon Bedrock, Microsoft Foundry, Vertex AI","**Self-hosted**: vLLM, SGLang, Ollama on GPUs","Taxi, rental or **owning a car**"],
    [("o1","provider"),("o2","managed"),("o3","self-hosting"),("o4","taxi")])
L.s("drivers","bullets","What drives the choice",["**Data**: residency and privacy terms","**Quality** on your task","**Latency** and cost at your volume","**Skills**, rate limits and capacity","**Lock-in**"],
    [("d1","data"),("d2","quality"),("d2","latency"),("d3","skills"),("d4","lock-in")])
L.s("hidden","bullets","Self-hosting costs more than the GPU",["Capacity planning and **upgrades**","Security **patching** and on-call","Pays off: **steady high volume**","Pays off: **strict data control**","Pays off: a **small fine-tuned model**"],
    [("h2","upgrade"),("h2","patch"),("h3","steady"),("h3","strict"),("h3","fine-tuned")])
L.s("contrast","compare","Provider API vs self-hosted",["Provider API | Self-hosted","Little control | Full control","Almost no effort | You run everything","Cost grows with tokens | Fixed GPU time","Data goes to the provider | Data stays with you"],
    [("c1","control"),("c1","effort"),("c2","cost"),("c2","data")])
L.s("hybrid","diagram","Hybrid behind one gateway",["Applications -> AI gateway","AI gateway -> Frontier model API: hard requests","AI gateway -> Small self-hosted model: simple or private"],
    [("y1","gateway"),("y2","frontier"),("y2","small")])
L.s("plan","diagram","A plan for the helpdesk",["Start hosted -> Measure","Measure -> Route simple questions: small model","Route simple questions -> Revisit"],
    [("w1","start"),("w3","route"),("w4","revisit")])
L.s("quiz","quiz","Low volume, no GPU skills, model must stay in the team's cloud account. Best fit?",["A provider API called directly","A managed cloud platform","Self-hosted vLLM on rented GPUs","Ollama on a developer laptop"],[("q2","managed")],answer="B")
L.s("recap","recap","Quick recap",["Three options: **provider API**, **managed platform**, **self-hosted**","Choose by data, quality, latency, **cost at volume**, skills","Self-hosting costs **more than the GPU**; hybrid is normal"],
    [("r1","three"),("r2","choose"),("r3","hybrid")])
L.s("outro","outro","Thanks for learning with us",["Next: how inference works"])

NOTES = r"""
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
"""
L.save(NOTES, "You can run language models through a provider API, a managed cloud platform or your own inference servers. This lesson compares the three on control, effort, cost curve and data path, shows the hidden costs of self-hosting, and explains why a hybrid setup behind one gateway is common.",
 ["LLMOps","SelfHosting"], ["self-hosting LLMs","LLM provider API vs self-hosted","Amazon Bedrock vs self-hosting","open-weight models","vLLM self-hosting","LLM deployment options","hybrid LLM routing","LLMOps"])
