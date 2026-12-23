# The AI gateway: one front door for every model

Five teams in your company call language models. Each has its own provider keys, its own retry logic, its own logs, and nobody can say what the company spends in total. An **AI gateway** gives every application one front door to every model, and puts the shared concerns in one place.

Think of a company switchboard: everyone dials one number, and the switchboard knows which line is free and who pays for the call.

## The problem without a gateway

- Every team calls several providers directly, with provider-specific code.
- Provider keys are copied into many applications, CI systems and laptops.
- Timeouts, retries and fallbacks are implemented differently, or not at all.
- Logs live in different systems, so tracing one bad answer is slow.
- Cost is reconstructed from invoices at the end of the month.

## What a gateway centralises

| Concern | What the gateway does |
|---|---|
| One API | Usually OpenAI-compatible, for hosted providers, managed platforms and self-hosted models |
| Credentials | Provider keys stay in the gateway; teams get their own gateway keys that can be limited and revoked |
| Routing and fallbacks | Send requests to a model by name, rules or load; fail over when a model errors or is slow |
| Rate limits and quotas | Requests and tokens per minute per team or key, and budgets |
| Caching | Exact (and sometimes semantic) response caching |
| Logging and tracing | One place to see every call, with OpenTelemetry export |
| Cost attribution | Spend per team, feature, key or customer |
| Guardrails | Shared input and output checks |

## Examples

- **Open-source proxies** such as LiteLLM, which you run yourself.
- **Envoy AI Gateway** and other Envoy- or Kong-based gateways that add AI features to a proven proxy.
- **Managed gateways** offered by the major clouds.
- On **Kubernetes**, the **Gateway API Inference Extension** routes requests to self-hosted model servers using their queue and KV cache state.

Product features differ and change often; compare them on their current documentation.

## Worked example: the application's side

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://ai-gateway.example.com/v1",
    api_key=os.environ["GATEWAY_KEY"],  # a team key, not a provider key
)

resp = client.chat.completions.create(
    model="helpdesk-default",  # the gateway maps this to a real model
    messages=[{"role": "user", "content": "How do I export my notes?"}],
)
print(resp.choices[0].message.content)
```

Three details matter:

1. The **base URL** points at the gateway, not a provider.
2. The **key** is a gateway key for this team. Provider keys never leave the gateway.
3. The **model** is a logical name. Platform engineers change what `helpdesk-default` maps to, and every app using it moves without a code change (after evals, as with any model change).

## The trade-offs

- **One more hop**: a little extra latency on every request.
- **One more critical system** to run, secure and patch. It holds every provider key, which makes it a prime target. Security incidents in gateway software have happened; we look at a real supply chain case when we cover security.
- **A single point of failure**: a gateway outage is an outage of every AI feature.

So treat it as core infrastructure: several replicas, health checks, pinned versions and image digests, short-lived scoped credentials, monitoring and an on-call owner.

## What stays in the application

- Business logic and the user experience.
- Prompt assembly: which template, which variables.
- Retrieval: which documents to fetch and how.
- What to do with the answer: validation, display, follow-up actions.

These depend on the feature, not on the model. If you push them into the gateway, it becomes a tangle of feature-specific rules that every team depends on.

## Try it

1. List every place your organisation (or an imagined one) calls a model: services, scripts, notebooks, CI jobs.
2. For each, note where the provider key lives, how retries work and where logs go.
3. Mark which concerns from the table above are duplicated.
4. Write one sentence on what would break if a gateway in front of them went down, and how you would make it highly available.

## Common mistakes

- Giving every team the raw provider key "just for now".
- Running the gateway as a single instance with no monitoring.
- Putting prompt templates and business rules into gateway configuration.
- Assuming the gateway's fallback model gives the same quality without evaluating it.
- Upgrading the gateway to a brand-new release on the day it appears.

## Key terms

- **AI gateway**: a proxy that gives applications one API to many models, with keys, routing, limits and logging.
- **Virtual or team key**: a gateway-issued key that maps to provider keys held only by the gateway.
- **Logical model name**: a name applications use, which the gateway maps to a real model.
- **Fallback**: a second model used when the first fails.
- **Cost attribution**: splitting spend by team, feature or customer.
