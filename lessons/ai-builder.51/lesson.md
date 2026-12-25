# Open-weight models: when running your own makes sense

A bank's security team says customer messages may not leave the bank's network. A start-up processes millions of short classification requests a day. A field app has to work on a ship with no internet. In each case someone asks: "Could we just run our own model?" Sometimes the answer is yes. Often it is "not yet".

## What open-weight means

An **open-weight model** publishes its trained **weights**, the numbers that make up the model, so you can download and run it on your own hardware. Well-known families include **Llama** (Meta), **Qwen** (Alibaba), **Mistral**, **Gemma** (Google), **DeepSeek**, and OpenAI's **gpt-oss**.

"Open weights" is not always "open source". **Licences differ**: some are permissive (Apache 2.0, MIT), others are custom licences with conditions such as limits on very large commercial users, acceptable-use rules, or naming requirements. Read the licence of the exact model and version before you build a product on it.

## Reasons to self-host

- **Data must not leave your network**: regulation, contracts or policy forbid sending it to an outside provider.
- **Steady, high volume**: when GPUs are busy all day, owning the capacity can cost less per request than paying per token.
- **Low latency at the edge** or **offline use**: on a device, in a factory, on a ship.
- **A fine-tuned small model for one narrow task**: classification, extraction or routing, where a small tuned model can match a large general one.
- **Control**: the model never changes under you unless you change it.

## Reasons not to

- **Quality**: frontier hosted models are still stronger on hard reasoning, long context and complex agent tasks.
- **Operations**: GPUs, capacity planning, scaling, upgrades, monitoring and security become your job.
- **Utilisation**: a GPU that sits idle half the day costs the same. Spiky traffic usually favours pay-per-token.
- **Speed of improvement**: hosted models improve without you doing anything.

## The middle ground

You don't have to choose between "their model, their servers" and "our model, our servers". Many providers and cloud platforms host **open models behind an API**: you pay per token or per hour, get the open model's licence and portability, and avoid running GPUs yourself. Some cloud platforms also run them in your chosen region or inside your cloud account.

## Size and memory

A model's memory need depends mainly on its **parameter count** and its **quantisation** (how many bits store each weight):

- At 16 bits, each parameter takes 2 bytes, so a 7-billion-parameter model needs about 14 GB just for the weights.
- At 4 bits (a common quantisation), the same model needs roughly a quarter of that, about 3.5 to 4 GB, plus memory for the context.
- Quantisation saves memory with some loss of quality; measure it on your task.

As a rule of thumb, models up to a few billion parameters run on a laptop (slowly on CPU, faster with a GPU or Apple silicon), mid-size models need a single good GPU, and the largest open models need several data-centre GPUs.

## A decision tree

1. **Must the data stay inside your network?** If yes: self-host, or a hosted open model running inside your own cloud account.
2. **Is the task hard (complex reasoning, long documents, agents)?** If yes and data may leave: a **hosted frontier API**.
3. **Is volume steady and high, and the task narrow?** If yes: a **hosted open model**, or self-host a small tuned model if you have the team.
4. **Does your team have GPU and operations skills?** If no: prefer hosted options.

## Evaluate on your own task

Public leaderboards measure general skills. Your decision should rest on **your evaluation set**: run the same cases through the hosted model and two or three open candidates, and compare accuracy, latency, cost per request and failure types. A small open model that passes your evals is a real option; one that only does well on a leaderboard is not.

## Worked example

A clinic network wants to triage appointment messages into five categories. Data is sensitive, volume is steady, and the task is narrow. The team runs its 200-message evaluation set on a hosted frontier model, a hosted open model in its cloud region, and a small open model on its own server. If the small model's accuracy is close enough and the operations work is acceptable, it self-hosts; if not, the hosted open model in-region is the fallback.

## Try it

1. Pick two open model families and find the licence of one model in each.
2. Note one condition in each licence that would matter for a commercial product.
3. Work out the approximate 4-bit memory need of a 3-billion and a 14-billion-parameter model.
4. Nothing to clean up.

## Common mistakes

- Assuming "open" means any use is allowed.
- Self-hosting for cost before measuring utilisation.
- Choosing by leaderboard instead of your own evaluation set.
- Forgetting that someone must patch, scale and monitor the model servers.

## Key terms

- **Weights**: the learned numbers that make up a model.
- **Open-weight model**: a model whose weights you can download, under its licence.
- **Quantisation**: storing weights in fewer bits to save memory.
- **Parameters**: the count of weights, usually given in billions.
