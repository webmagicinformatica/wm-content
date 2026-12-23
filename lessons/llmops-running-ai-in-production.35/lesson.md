# Capstone: an LLMOps readiness review for your own service

Launch is next Tuesday. The product owner asks the question every LLM feature eventually faces: "Are we ready?" Without a structure, the answer depends on who is in the room and what they remember. A **production readiness review** replaces that with a checklist of ten areas, evidence for each, a named owner for every gap, and an explicit go or no-go decision.

## The ten areas

The review walks the whole LLMOps loop:

| # | Area | Ready looks like |
|---|---|---|
| 1 | Serving and capacity | Benchmarks at expected load; capacity or rate limits confirmed for the peak |
| 2 | Gateway and resilience | Timeouts, retries with backoff, an evaluated fallback, sensible caching |
| 3 | Prompts and models as code | Versioned prompts, pinned models, config in the repository, reviewed changes |
| 4 | Evals and CI gates | An eval set covering common, edge and must-refuse cases; a gate on every pull request |
| 5 | Tracing and metrics | One trace per request with model and token attributes; latency, token, cost and error metrics |
| 6 | SLOs, alerts and runbooks | Written SLOs, symptom alerts, a runbook per alert, a drill done |
| 7 | Cost and budgets | Cost per request known; budgets, alerts and per-user quotas |
| 8 | Guardrails and supply chain | Tested guardrails with known false positive and negative rates; pinned, scanned dependencies; keys in a secrets manager |
| 9 | Governance and data | Inventory entry, owner, logging and retention policy, a way for users to report problems |
| 10 | Release plan and rollback | Canary or staged rollout, a feature flag or kill switch, a practised rollback |

## Evidence, status and owner

For each area write three things:

- **What exists, with evidence**: links to the benchmark file, the eval run, the dashboard, the runbook, the manifest. "We have evals" is a claim; a link to last night's run is evidence.
- **Status**: green (ready), amber (works with known gaps) or red (missing or unproven).
- **Gaps and owners**: each gap becomes an issue with an owner and a definition of done.

## Go or no-go

Not every gap blocks a launch. Decide in advance which basics do. A reasonable set of **blockers**:

- no evals in CI for prompt and model changes;
- no tracing, so a bad answer can't be explained;
- no fallback, so a provider outage takes the feature down;
- no kill switch, so a harmful answer can't be stopped quickly;
- no budget or quota, so cost can run away;
- no runbook for the main alerts.

Everything else can be scheduled: launch with the gap recorded, an owner and a date. Write the decision down with a short paragraph of reasons, so everyone knows what risk was accepted.

## Worked example: the lab helpdesk

The capstone lab fills in the checklist for the Nimbus Notes helpdesk, with links to files in the repository:

| Area | Status | Note |
|---|---|---|
| Serving and capacity | Amber | Measured on a CPU only; one Ollama pod; no autoscaling |
| Gateway and resilience | Green | Timeouts, retries with jitter, fallback, cache |
| Evals and CI gates | Amber | Gate runs smoke cases on the small model only |
| Tracing and metrics | Amber | Works locally; no long-term storage |
| Governance and data | Red | No written retention policy, no inventory entry, no owner |
| Release plan and rollback | Amber | Rollout and rollback proven in kind; no kill switch |

The two most important gaps (no retention policy and owner; no kill switch) become issues. For a real launch, the missing kill switch alone would be a no-go; as a lab, the decision is "no-go until both issues are closed".

## Keep it alive

A readiness review is not a one-time gate. Repeat it:

- before launch and after any big change (a new model, a new tool for an agent, a new data source);
- after every significant incident, to check that the lessons landed;
- on a regular schedule, because providers, prices and regulations move.

Keep the checklist in the repository as a template, so every new LLM feature starts from it.

## What to learn next

- Deeper **Kubernetes and GPU operations**: scheduling, autoscaling and cost for inference at scale.
- **Your cloud's AI platform**: Amazon Bedrock, Microsoft Foundry or Vertex AI, and their identity, network and quota controls.
- **Security testing**: red teaming LLM features and agents against the OWASP lists.
- The **OpenTelemetry GenAI conventions** as they move towards stable.

## Try it

1. Copy the ten-area table into your own repository as `docs/readiness.md`.
2. Fill it in for a real or planned LLM feature, with a link as evidence for every green.
3. Mark each area green, amber or red, and open an issue for the two most important gaps.
4. Write a go or no-go decision with a paragraph of reasons.

## Common mistakes

- Statuses without evidence links.
- Treating every gap as a blocker, or none.
- Gaps without owners or dates.
- Running the review once and never again.
- Leaving governance and data policy until after launch.

## Key terms

- **Production readiness review**: a structured check that a service is ready to launch.
- **Evidence**: a link to an artefact that proves a claim, such as an eval run.
- **Go or no-go**: the explicit launch decision, with reasons.
- **Kill switch**: a flag that turns a feature off quickly.
