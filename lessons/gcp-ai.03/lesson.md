# Choosing a model for an agent: LLM or SLM, self-hosted or managed, open or proprietary

Imagine an agent that answers support questions well. The problem is that every reply takes several seconds, and the monthly model bill keeps growing. Is the model too big? Is it hosted in the wrong place? Is it the wrong kind of model for the job?

Choosing a model is one of the first design decisions you make for an agent. It shapes cost, security, latency (how long a response takes) and how you build the rest of the system. This page shows you how to weigh those factors.

## Three questions and one design choice

Picking a model sounds like one decision. In practice it is three questions, plus a fourth about how your agent is built:

- **Size**: do you need a large language model (LLM), or will a small language model (SLM) do the job?
- **Hosting**: do you call a managed model as a service, or run the model yourself?
- **Licence**: is the model open-weight or proprietary?
- **Architecture**: does one model do everything, or do different steps use different models?

## Large or small language models

A **large language model** has more capacity for deep reasoning. It handles ambiguous requests, long instructions and multi-step plans better. That capacity costs more for each request and usually takes longer to respond. An agent often calls the model several times for one task, so the extra cost and delay add up quickly.

A **small language model** is cheaper and faster. It suits narrow, well-defined steps: classifying a ticket, extracting fields from text, or routing a request to the right place. It is weaker on open-ended reasoning.

A useful rule: give each step the smallest model that does it well, and prove "well" with an evaluation, not a guess.

## Managed or self-hosted

A **managed model** is offered as a service, sometimes called software as a service (SaaS). On Google Cloud you call Gemini and other models through **Agent Platform** (the platform formerly known as Vertex AI). You pay for what you use, and Google runs the servers, the scaling and the updates. It is the fastest way to start and leaves you the least to operate.

**Self-hosting** means you deploy an open model yourself, for example on **Google Kubernetes Engine (GKE)** or on **Cloud Run with GPUs**. You choose the machines, the region and the exact model version. The price is more work: you pay for GPUs while they run, and you handle patching, scaling and monitoring. Cloud Run can scale down when idle; GKE gives the most control and the most to operate. Check the current documentation for GPU options in each service.

Choose self-hosting when strict control, isolation or data residency really requires it, not by default.

## Open or proprietary

A **proprietary model**, such as Gemini, is used through the provider's service. You never see the weights (the learned parameters of the model), and the provider decides when versions change and when old ones retire.

An **open-weight model**, such as Google's Gemma family, can be downloaded, fine-tuned and pinned to an exact version. That gives you more control over behaviour and change.

Two cautions:

- **Open does not mean free of rules.** Licences differ. Some limit how or where you may use the model. Read the licence before you build on it.
- **Ask where data lives.** Managed models run in Google Cloud locations you choose, while self-hosting keeps prompts and weights on infrastructure you run. Not every model is available in every region, so check the current model availability and data residency documentation.

## Model Garden and Gemini tiers

**Model Garden** is the model catalogue in Agent Platform. It lists Google models, partner models and open models together. Each model has a **model card** describing its intended uses, its licence and where it is available. Some models you call as managed APIs; others you deploy to an endpoint or to your own cluster.

Gemini itself comes in **tiers**, from more capable models for hard reasoning to faster, lower-cost models for simple steps. Model names and versions change often, so check the current model list in the documentation rather than memorising names.

## A decision table

| Option | Cost | Security and control | Latency | Operations |
|---|---|---|---|---|
| Managed large model | Highest per request | Provider's service, regional choice | Slower | Lowest |
| Managed small model | Low per request | Provider's service, regional choice | Fast | Lowest |
| Self-hosted open model on Cloud Run | GPUs while running | You control weights and version | Depends on GPU and size | Medium |
| Self-hosted open model on GKE | GPUs and cluster | Most control and isolation | Depends on GPU and size | Highest |

For current prices, check the current pricing pages.

## Worked example: a strong planner with fast workers

Many agents mix models. A large model plans the work and handles the hard, unclear parts of a request. Routine steps go to small, fast models: one labels the ticket's topic, another pulls an order number out of the text. The planner then writes the final reply. Most calls now go to the cheaper model, so cost and latency drop, while quality holds on the hard parts.

In the Agent Development Kit (ADK), each agent sets its own model, so the split is one line per agent. This example reads the model ids from environment variables, so you can change them without editing code:

```python
import os
from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool

classifier = Agent(
    name="classifier",
    model=os.environ["WORKER_MODEL"],
    description="Labels a support ticket with its product area.",
    instruction="Return only the product area of the ticket.",
)

root_agent = Agent(
    name="planner",
    model=os.environ["PLANNER_MODEL"],
    instruction="Plan how to resolve the request. Use the classifier tool for simple labelling.",
    tools=[AgentTool(agent=classifier)],
)
```

Wrapping the classifier in `AgentTool` makes it a tool the planner calls and gets an answer back from, so the planner keeps control and writes the reply. Listing it in `sub_agents` instead would transfer the conversation to the classifier.

Set `PLANNER_MODEL` to a capable Gemini model and `WORKER_MODEL` to a faster, lower-cost one, using ids from the current model list. Run the same evaluation on the old and new setups before you switch.

## Try it

1. In the Google Cloud console, select a project and open **Model Garden** in Agent Platform (Vertex AI). Menu paths change; check the current documentation if you cannot find it.
2. Filter for Gemini models. Open two model cards and note which is positioned for complex reasoning and which for speed and low cost.
3. Search for an open model such as Gemma. Open its card and note the licence and the deployment options it offers.
4. For an agent you know, write a small table: each step, its difficulty, and the model size you would give it.
5. Do not click **Deploy**: deploying creates an endpoint that can bill while it runs. If you only browsed, there is nothing to clean up.

## Exam tips

- "Least operational effort" or "fastest to start" points to a managed Gemini model on Agent Platform.
- "Weights must stay on our infrastructure", "pin an exact version" or strict isolation points to self-hosting an open model on GKE or Cloud Run with GPUs.
- A high-volume, narrow step with a latency or cost limit points to a small model; multi-step planning over unclear requests points to a large model.
- When both appear in one scenario, the answer is often to mix models: a strong planner with small workers.
- Open-weight does not remove licence or residency checks; Model Garden model cards are where you look first.

## Key terms

- **LLM (large language model)**: a model with high reasoning capacity, at higher cost and latency.
- **SLM (small language model)**: a smaller, faster, cheaper model for narrow tasks.
- **Managed (SaaS) model**: a model you call as a service; the provider runs it.
- **Self-hosted model**: a model you deploy and operate on your own infrastructure.
- **Open-weight model**: a model whose weights you can download, tune and run, under its licence.
- **Model Garden**: the catalogue of Google, partner and open models in Agent Platform.
- **Data residency**: the requirement that data stays in a particular location.
