# Monitoring models and agents: metrics, drift, safety events and grounding quality

The bike shop's support agent has been live for a month. Nobody has complained, but one Tuesday a customer posts a screenshot: the agent recommended a part the shop stopped selling a year ago. When did answers start slipping? Was it one answer or hundreds? Without monitoring you can't say. With it, an alert would have fired days earlier.

Monitoring an AI system covers four things: **is it up and fast**, **is it still good**, **is it safe**, and **who gets told** when something changes.

## Platform metrics in Azure Monitor

Every model deployment emits **platform metrics** to Azure Monitor, with no code. Open the Foundry resource in the Azure portal and choose **Metrics**, then split by deployment. Useful ones:

- **requests** and **tokens** (input and output) per deployment;
- **latency**, including time to the first token and time between tokens, which shape how fast a streamed answer feels;
- **throttled requests** (429s), a sign that quota is too low;
- **errors**, such as 4xx and 5xx responses.

Check the current documentation for the exact metric names, which change from time to time.

## Application Insights and the agent dashboard

Connect an **Application Insights** resource to your Foundry project. Agents and instrumented apps then send **traces** there: each model call, tool call and agent step, with its duration and token count. In the Foundry portal, the agent's monitoring view shows token usage, latency, errors, runs and evaluation scores over time, built on that same data.

Metrics tell you *something* changed. Traces tell you *which* request and *which* step.

## Quality over time

Speed is easy to measure. Quality needs evaluators. Two patterns:

| Pattern | What it does | Catches |
|---|---|---|
| **Continuous evaluation** | Scores a sample of real production traffic with evaluators such as groundedness, relevance and task adherence | Slow decline in live answers |
| **Scheduled evaluation** | Runs a fixed test set on a schedule and compares scores | Drift after a model, prompt or data change |

Sampling keeps cost down: evaluators use a judge model, so scoring every request would be expensive.

## What drift means for LLM apps

**Drift** is a change in behaviour over time. For an LLM app it has three usual causes:

1. **The model changed.** A deployment moved to a new model version, perhaps by an automatic upgrade.
2. **The data changed.** The index was rebuilt, documents were added or removed, or a source went stale.
3. **The users changed.** People started asking about new products or in new ways your instructions never planned for.

A fixed test set catches the first two, because the questions stay the same. Continuous evaluation of live traffic catches the third.

## Safety events

Safety needs its own signals:

- **Guardrail actions**: how often content was annotated or blocked, and in which category.
- **Prompt Shields detections**: user prompt attacks (jailbreaks) and indirect attacks hidden in documents or tool output.
- **Risk and safety evaluators** run on sampled production traffic, scoring for categories such as violence or self-harm.
- **Abuse monitoring**: Microsoft's own monitoring for misuse of its models, described in the product's data and privacy documentation.

A sudden rise in blocked prompts may be an attack. A sudden rise in blocked *outputs* may mean your instructions or data changed.

## Alerts

Turn signals into **Azure Monitor alert rules**, each sending to an **action group** (email, SMS, a webhook or a ticket):

- throttled requests above a threshold for five minutes;
- error rate above a few percent;
- latency well above normal;
- a groundedness or relevance score below the threshold you set.

## A worked example

The bike shop sets up:

1. Application Insights connected to `ai103-project`.
2. Continuous evaluation on a sample of the support agent's traffic, scoring **groundedness**, **relevance** and **task adherence**.
3. A weekly scheduled evaluation on 50 fixed questions.
4. Alert rules for throttling, errors and groundedness.

When the product catalogue in the index went stale, the groundedness score dipped below the threshold. The alert fired, the team traced a few low-scoring answers, saw the cited documents were old, and re-indexed the catalogue.

## Try it

1. In the Azure portal, open your Foundry resource in `rg-ai103-labs` and choose **Metrics**. Chart total tokens for your `gpt-5.4-mini` deployment, split by deployment.
2. In the Foundry portal, open `ai103-project` and connect an Application Insights resource if one isn't connected yet.
3. Run your lab script a few times, then open the tracing or monitoring view and find your calls.
4. In Azure Monitor, create an alert rule on throttled requests with an email action group.
5. Clean up: delete the alert rule and action group. Keep Application Insights for later labs, or delete it if you won't use it.

## Exam tips

- "Detect quality decline in live traffic" points to **continuous evaluation** on sampled production data.
- "Detect drift after a model version change" points to a **scheduled evaluation** on a fixed test set.
- **Throttled requests** point to quota; **errors** and **latency** point to the deployment or the app.
- Safety signals include **guardrail blocks**, **Prompt Shields** detections and **risk and safety evaluators**.
- Alerts come from **Azure Monitor alert rules** with **action groups**.

## Key terms

- **Platform metrics**: numbers Azure collects automatically for a resource.
- **Continuous evaluation**: scoring a sample of production traffic with evaluators.
- **Drift**: a change in a system's behaviour over time.
- **Action group**: the list of people or systems an alert notifies.
- **Groundedness**: how well an answer is supported by its sources.
