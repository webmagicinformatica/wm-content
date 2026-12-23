import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.35"
TITLE = "Capstone: an LLMOps readiness review for your own service"
notes = r'''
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
- no fallback and no kill switch, so an outage or a harmful answer can't be stopped quickly;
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
'''
lines = [
 ("t1","title","Launch is next Tuesday, and the product owner asks: are we ready? Without a structure, the answer depends on who is in the room and what they remember."),
 ("t2","title","A production readiness review replaces that with ten areas, evidence for each, an owner for every gap, and an explicit go or no-go decision."),
 ("a1","areas","The review walks the whole loop. First, serving and capacity: benchmarks at expected load, and capacity or rate limits confirmed for the peak."),
 ("a2","areas","Second, the gateway and resilience: timeouts, retries, an evaluated fallback and sensible caching. Third, prompts and models as code, versioned, pinned and reviewed."),
 ("a3","areas","Fourth, evals with a gate on every pull request. Fifth, tracing and metrics: one trace per request, with latency, token, cost and error metrics."),
 ("a4","areas","Sixth, SLOs, symptom alerts and runbooks, with a drill done. Seventh, cost: cost per request known, budgets and quotas in place."),
 ("a5","areas","Eighth, guardrails with measured error rates, and a pinned, scanned supply chain. Ninth, governance and data: an inventory entry, an owner and a retention policy. And tenth, a release plan with a practised rollback."),
 ("e1","evidence","For each area, write three things. First, what exists, with evidence. We have evals is a claim; a link to last night's eval run is evidence."),
 ("e2","evidence","Second, a status: green for ready, amber for working with known gaps, red for missing or unproven."),
 ("e3","evidence","Third, the gaps, each as an issue with an owner and a definition of done."),
 ("g1","gonogo","Not every gap blocks a launch, so decide the blockers in advance. A reasonable set: no evals in CI, no tracing, no fallback and no kill switch, no budget or quota, and no runbook."),
 ("g2","gonogo","Everything else can be scheduled: launch with the gap recorded, an owner and a date. Then write the decision down with a short paragraph of reasons, so everyone knows which risks were accepted."),
 ("w1","example","Here is the lab helpdesk. The gateway and resilience area is green: timeouts, retries with jitter, a fallback and a cache."),
 ("w2","example","Serving, evals, tracing and the release plan are amber. They work, but with gaps such as CPU-only benchmarks and no long-term metrics storage."),
 ("w3","example","Governance is red: no written retention policy, no inventory entry and no named owner. And there is no kill switch, which for a real launch would be a no-go on its own."),
 ("w4","example","So the two top gaps become issues with owners, and the decision is no-go until both are closed."),
 ("k1","alive","A readiness review isn't a one-time gate. Repeat it after big changes, such as a new model, a new agent tool or a new data source, and after every significant incident."),
 ("k2","alive","Repeat it on a schedule too, because providers, prices and regulations keep moving. Keep the checklist in your repository as a template, so every new feature starts from it."),
 ("n1","next","Where next? Go deeper into Kubernetes and GPU operations, and into your own cloud's AI platform, such as Amazon Bedrock, Microsoft Foundry or Vertex AI."),
 ("n2","next","Learn security testing, red teaming your features and agents against the OWASP lists. And follow the OpenTelemetry GenAI conventions as they move towards stable."),
 ("q1","quiz","Quick question. A feature has strong evals and tracing, but no fallback and no way to switch it off quickly. Go or no-go?"),
 ("q2","quiz","No-go. Without a fallback or a kill switch, an outage or a harmful answer can't be stopped quickly. That's a basic, not a gap to schedule later."),
 ("r1","recap","So, review ten areas, from serving and resilience to governance and the release plan."),
 ("r2","recap","Back every status with evidence, and give every gap an owner and a definition of done."),
 ("r3","recap","Decide the blockers in advance, write down the go or no-go, and repeat the review after changes and incidents."),
 ("o1","outro","Run this review on your own service this week, and keep the checklist next to your code."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Ten areas, evidence, owners and a decision"]},
 {"id":"areas","template":"bullets","title":"The ten areas",
  "items":["**Serving** and capacity","**Gateway** and resilience","**Prompts** and models as code","**Evals** and CI gates","**Tracing** and metrics","**SLOs**, alerts and runbooks","**Cost** and budgets","**Guardrails** and supply chain","**Governance** and data","**Release** plan and rollback"],
  "cues":[("a1","serving"),("a2","gateway"),("a2","prompts"),("a3","evals"),("a3","tracing"),("a4","SLOs"),("a4","cost"),("a5","guardrails"),("a5","governance"),("a5","release")]},
 {"id":"evidence","template":"bullets","title":"For each area",
  "items":["What exists, with **evidence** links","Status: **green**, amber or red","Gaps with an **owner** and definition of done"],
  "cues":[("e1","evidence"),("e2","status"),("e3","owner")]},
 {"id":"gonogo","template":"compare","title":"Go or no-go",
  "items":["Blockers | Can be scheduled","No evals in CI | CPU-only benchmarks","No tracing | No long-term metrics storage","No fallback or kill switch | Smoke-only eval gate","No budget, quota or runbook | Unscanned dependencies"],
  "cues":[("g1","blockers"),("g1","tracing"),("g1","fallback"),("g2","scheduled")]},
 {"id":"example","template":"diagram","title":"The lab helpdesk, reviewed",
  "items":["Gateway and resilience: green","Serving, evals, tracing: amber","Governance: red","Top two gaps -> Issues with owners -> No-go for now"],
  "cues":[("w1","green"),("w2","amber"),("w3","red"),("w4","issues")]},
 {"id":"alive","template":"bullets","title":"Keep it alive",
  "items":["After **big changes**","After **incidents**","On a **schedule**","A **template** in the repository"],
  "cues":[("k1","changes"),("k1","incident"),("k2","schedule"),("k2","template")]},
 {"id":"next","template":"bullets","title":"What to learn next",
  "items":["**Kubernetes** and GPU operations","Your cloud's **AI platform**","**Red teaming** LLM features","**OpenTelemetry** GenAI conventions"],
  "cues":[("n1","Kubernetes"),("n1","platform"),("n2","red"),("n2","OpenTelemetry")]},
 {"id":"quiz","template":"quiz","title":"Strong evals and tracing, but no fallback and no kill switch. Go or no-go?",
  "items":["Go, evals and tracing are enough","No-go until a fallback or kill switch exists","Go, and add the kill switch next year","No-go until the model is replaced"],"answer":"B",
  "cues":[("q2","without")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["Ten areas across the **LLMOps loop**","**Evidence**, status and **owners**","Blockers decided **in advance**; repeat it"],
  "cues":[("r1","ten"),("r2","evidence"),("r3","blockers")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":[]},
]
yt = {"summary":"A production readiness review turns 'are we ready?' into ten areas with evidence, status, owners and an explicit go or no-go decision. This lesson walks through the checklist from serving and resilience to governance and rollback, the blockers that should stop a launch, a worked review of the lab helpdesk, and how to keep the review alive.",
      "hashtags":["LLMOps","ProductionReadiness"],
      "tags":["production readiness review","LLMOps checklist","go no-go decision","LLM launch checklist","kill switch","AI feature readiness","LLM production","LLMOps"]}
build(KEY, notes, "Ten areas, evidence, owners and a go or no-go", lines, scenes, yt, "llmops-readiness-review")
