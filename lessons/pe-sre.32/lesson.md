# Platforms for AI workloads: model gateways, GPU capacity and AI on the golden path

Three product teams add AI features in the same quarter. Each one signs up for a different model provider, pastes an API key into its configuration, and has no idea what its feature costs or how often it gives a wrong answer. Then someone asks which customer data is being sent to which model, and nobody can say. This is what happens when AI arrives through extension cords instead of proper wiring.

## AI features are ordinary workloads

An AI feature is still a service: it has code, dependencies, users, failures and a bill. So it needs the same **golden path** as any other workload, plus a few AI-specific parts. A template for an AI service should create:

- the usual repository, pipeline, manifests and catalog entry;
- a **model gateway client** already configured, instead of a raw provider key;
- **evals in CI**: a set of test prompts with expected qualities, run on every change to the prompt, model or code;
- **tracing** with OpenTelemetry, using the **GenAI semantic conventions** for model calls, tokens and latency;
- an **SLO** covering latency and error rate, and ideally answer quality measured by evals.

Adding AI to a platform is like adding a new kind of power outlet to a building: it needs proper wiring, meters and breakers, not extension cords.

## Model gateways

A **model gateway** (also called an AI gateway) is one front door to every model the organisation uses, hosted or self-hosted. Open-source options such as LiteLLM and Envoy AI Gateway exist, and the major clouds offer their own. A gateway gives you:

| Feature | Why it matters |
|---|---|
| **Keys** | Teams get a gateway credential; provider keys stay in one place |
| **Quotas** | Limits per team, so one feature can't use the whole budget |
| **Routing** | Send a request to the right model by task, cost or region |
| **Fallbacks** | Switch to another model or provider when one fails or is slow |
| **Logging** | Record requests and responses, with privacy controls |
| **Cost attribution** | Tokens and spend per team and per feature |

## GPU capacity

GPUs are **scarce and expensive**, so share them carefully:

- **Shared GPU node pools** with taints, so only GPU workloads land there.
- **Quotas per team** on GPU resources, and **queueing** for batch and training jobs so they wait for capacity instead of failing.
- **Autoscaling on inference demand**, such as queue length or requests in flight, rather than CPU.
- **Dynamic Resource Allocation (DRA)** in Kubernetes, which lets workloads request devices such as GPUs through device classes and claims, so devices can be described, shared and allocated more flexibly than with a simple count.

## Self-hosted inference as a platform capability

Some teams need to run open models themselves for cost, latency or data reasons. Offer that as a platform capability rather than letting each team build it:

- **vLLM**: a high-throughput inference server for large language models.
- **KServe**: a Kubernetes platform for serving models, with autoscaling and standard APIs.
- **llm-d**: a Kubernetes-native project for distributed LLM inference at scale.
- The **Gateway API Inference Extension**: extends Kubernetes Gateway API with routing that understands model servers, such as sending a request to the replica with the most free capacity.

Self-hosted models get the same observability, policies and SLOs as any other service.

## Guardrails

- **Approved models list**: which models and providers may be used, for which data.
- **Data classification rules**: for example, no personal data to external models unless a contract allows it.
- **Prompt and response logging** with privacy controls: redaction, retention limits and restricted access.
- **Evaluation before release**: a change to a prompt or model doesn't ship until its evals pass.

## Cost

Show **tokens and GPU hours per team and per feature** through the same FinOps showback the platform already uses. The gateway provides token counts; GPU node pools and labels provide GPU hours. A feature's cost per request or per user makes the trade-off between a large and a small model visible.

## Worked example

A team wants a support-reply assistant. They pick the "AI service" template. It creates the service with a gateway client, a starter eval set and tracing. The gateway routes to an approved hosted model, with a fallback to a self-hosted model on the shared GPU pool. Evals run in CI on every prompt change. The service page in the portal shows latency, eval scores and this month's token cost. When a cheaper model passes the same evals, the team switches with a one-line routing change.

## Try it

1. List every AI feature or experiment in your organisation and the model each one calls.
2. Note how each one stores its provider key and whether its cost is visible.
3. Write five test prompts for one feature, with what a good answer must include.
4. Decide which of the gateway features in the table would have helped most.

## Common mistakes

- Giving each team its own provider keys with no gateway.
- Shipping prompt changes without evals.
- Leaving GPUs idle in one team's pool while another team waits.
- Logging prompts and responses with no privacy controls.
- Tracking AI cost only on the monthly invoice.

## Key terms

- **Model gateway**: a single front door to models, with keys, quotas, routing and cost attribution.
- **Evals**: automated tests of a model-based feature's output quality.
- **Dynamic Resource Allocation (DRA)**: a Kubernetes API for requesting and sharing devices such as GPUs.
- **vLLM**: an inference server for large language models.
- **GenAI semantic conventions**: OpenTelemetry's standard attribute names for AI model calls.
