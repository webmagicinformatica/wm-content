from h import *
L = Lesson("07", "llmops-ai-gateway", "Keys, routing, limits and cost in one place")
L.l("t1","title","Five teams in your company now call language models. Each has its own provider keys, its own retry code, its own logs, and nobody can say what the whole company spends.")
L.l("t2","title","An AI gateway fixes that by giving every application one front door to every model. Here is what belongs in it, and what it costs you to run one.")
L.l("p1","problem","Look at the situation without a gateway. Every team calls several providers directly, and each team solves the same problems in its own way.")
L.l("p2","problem","Provider keys are copied into many applications and many places. Retries and timeouts are written differently in each codebase.")
L.l("p3","problem","Logs live in different systems, so tracing one bad answer is slow. And cost tracking is a spreadsheet someone updates at the end of the month.")
L.l("g1","problem","A gateway is like a company switchboard. Everyone dials one number, and the switchboard knows which line is free and who pays for the call.")
L.l("g2","problem","Applications send requests to the gateway, usually through an OpenAI-compatible API. The gateway forwards each request to a hosted provider, a managed platform, or a self-hosted model.")
L.l("c1","central","So what should the gateway centralise? First, one API for many providers and self-hosted models, so applications don't need provider-specific code.")
L.l("c2","central","Second, credentials. Provider keys live only in the gateway. Each team gets its own gateway key, which you can limit and revoke.")
L.l("c3","central","Third, routing and fallbacks. If one model fails or slows down, the gateway can send the request somewhere else.")
L.l("c4","central","Fourth, rate limits and quotas per team or per key, so one busy client can't starve the others.")
L.l("c5","central","And finally caching, logging and tracing, cost attribution, and shared guardrails. One place to see every call, and to know who spent what.")
L.l("e1","examples","There are several ways to get one. Open-source proxies such as LiteLLM are common, and Envoy AI Gateway and other Envoy or Kong based gateways add AI features to a proven proxy.")
L.l("e2","examples","The big clouds offer managed gateways too. And on Kubernetes, the Gateway API Inference Extension routes requests to model servers inside the cluster.")
L.l("e3","examples","Whichever you shortlist, compare features on the current documentation, because these products change quickly.")
L.l("x1","code","From the application's side, very little changes. You point the standard client at the gateway's base URL instead of a provider's.")
L.l("x2","code","The key is a gateway key for your team, not a provider key. And the model name is a logical name, such as helpdesk default, that the gateway maps to a real model.")
L.l("x3","code","Change the mapping in the gateway, and every application that uses that name moves to the new model, without a code change.")
L.l("r1","risk","Now the trade-offs. A gateway adds one more network hop to every request, which adds a little latency.")
L.l("r2","risk","It is also one more critical system to run, secure and patch. It holds every provider key, so it is an attractive target for attackers.")
L.l("r3","risk","And a gateway outage is an outage of every AI feature at once. So run it with several replicas and health checks, pin its version, and treat it like core infrastructure.")
L.l("a1","app","Some things should stay in the application. Business logic, prompt assembly, retrieval and the user experience depend on the feature, not on the model.")
L.l("a2","app","The gateway handles the shared plumbing: keys, routing, limits, caching, logs and cost. The application decides what to ask, and what to do with the answer.")
L.l("q1","quiz","Quick question. Which of these belongs in each application rather than in the shared AI gateway?")
L.l("q2","quiz","Prompt assembly and retrieval. They depend on the feature, while keys, limits and cost tracking are shared concerns the gateway can handle for everyone.")
L.l("s1","recap","So, without a gateway, every team repeats keys, retries, logs and cost tracking.")
L.l("s2","recap","A gateway centralises one API, credentials, routing and fallbacks, limits, caching, logging and cost.")
L.l("s3","recap","It is also a critical system and a target, so run it like core infrastructure, and keep feature logic in the app.")
L.l("o9","outro","Next, we'll look at timeouts, retries, fallbacks and rate limits for model calls.")

L.s("title","title","The AI gateway: one front door for every model",["Like a company switchboard"])
L.s("problem","compare","Without and with a gateway",["Without a gateway | With a gateway","Each team calls providers | One front door for all","Keys in every app | Keys only in the gateway","Retries done differently | Routing and fallbacks once","Logs and cost scattered | One place for logs and cost"],
    [("p1","directly"),("p2","keys"),("p2","retries"),("p3","logs")])
L.s("central","bullets","What the gateway centralises",["**One API** for many models","**Credentials** kept out of apps","**Routing** and fallbacks","**Rate limits** and quotas per team","**Caching**, logs, tracing and **cost**"],
    [("c1","API"),("c2","credentials"),("c3","routing"),("c4","quotas"),("c5","caching")])
L.s("examples","bullets","Examples",["**LiteLLM**: open-source proxy","**Envoy AI Gateway** and Kong-based gateways","**Managed gateways** in the clouds","**Kubernetes**: Gateway API Inference Extension"],
    [("e1","LiteLLM"),("e1","Envoy"),("e2","clouds"),("e2","Kubernetes")])
L.s("code","code","The app's side of the call",["Base URL: the **gateway**","Key: a **team key**","Model: a **logical name**"],
    code="import os\nfrom openai import OpenAI\n\nclient = OpenAI(\n    base_url=\"https://ai-gateway.example.com/v1\",\n    api_key=os.environ[\"GATEWAY_KEY\"],  # a team key, not a provider key\n)\n\nresp = client.chat.completions.create(\n    model=\"helpdesk-default\",  # the gateway maps this to a real model\n    messages=[{\"role\": \"user\", \"content\": \"How do I export my notes?\"}],\n)",
    language="python", cues=[("x1","client"),("x1","URL"),("x2","logical")])
L.s("risk","bullets","The trade-offs",["One more **hop** on every request","One more system to **secure and patch**","A gateway outage stops **every AI feature**","Run it like **core infrastructure**"],
    [("r1","hop"),("r2","secure"),("r3","outage"),("r3","replicas")])
L.s("app","compare","Gateway vs application",["In the gateway | In the application","Keys and routing | Business logic","Limits and quotas | Prompt assembly","Caching, logs, cost | Retrieval and user experience"],
    [("a1","business"),("a1","prompt"),("a2","caching")])
L.s("quiz","quiz","Which belongs in each application rather than in the shared AI gateway?",["Provider API keys","Per-team rate limits","Prompt assembly and retrieval","Cost attribution by team"],[("q2","prompt")],answer="C")
L.s("recap","recap","Quick recap",["Without a gateway, every team **repeats the plumbing**","Gateway: one API, **keys**, routing, limits, cost","A **critical system**: run it like core infrastructure"],
    [("s1","without"),("s2","centralises"),("s3","critical")])
L.s("outro","outro","Thanks for learning with us",["Next: timeouts, retries, fallbacks and rate limits"])

NOTES = r"""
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
"""
L.save(NOTES, "An AI gateway gives every application one API to every model and centralises provider keys, routing and fallbacks, rate limits, caching, logging and cost attribution. You will see examples such as LiteLLM and Envoy AI Gateway, the trade-offs of adding a critical hop, and which concerns should stay in the application.",
 ["LLMOps","AIGateway"], ["AI gateway","LLM gateway","LiteLLM proxy","Envoy AI Gateway","LLM routing and fallbacks","LLM rate limits","LLM cost attribution","LLMOps"])
