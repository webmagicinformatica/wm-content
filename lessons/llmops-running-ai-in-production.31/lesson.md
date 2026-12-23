# Governance: model inventory, audit trails and the EU AI Act timeline

An auditor, or a large customer's security team, sends three questions: Which AI features do you run, and on which models? Who changed the helpdesk prompt last month, and what testing did they do? How would a user report a harmful answer? If answering takes a week of digging through chat threads, you have a governance problem. Good governance for LLM features is mostly the records your LLMOps practices already produce, kept in one place.

## An inventory of AI features

Keep one list of every AI feature, owned by someone and reviewed regularly:

| Field | Helpdesk example |
|---|---|
| Purpose and users | Answer Nimbus Notes support questions for signed-in users |
| Model and version | `qwen2.5:1.5b` primary, `qwen2.5:0.5b` fallback (pinned in `config/models.yaml`) |
| Data used | Help articles; user questions (metadata logged, content sampled and redacted) |
| Risk level | Low: informational answers, no actions, human support available |
| Owner | Support platform team |
| Deprecation dates | From the provider's notices, for hosted models |

The model inventory you keep for upgrades and deprecations is the same list; governance adds purpose, data and risk.

## Documentation

- **Model cards** (from the model provider) describe a model's training, intended use and limits.
- **System cards** (yours) describe the whole feature: what it does, the models and data it uses, evaluation results, known limits, intended and out-of-scope uses.
- **Evaluation results** linked to each version, from your eval runs in CI.

Keep them short and in the repository, next to the code they describe, so they change in the same pull request.

## Audit trails

Who changed which prompt or model, when, and on what evidence? If prompts and model config live in version control and change through pull requests with an eval gate, most of the trail already exists:

```json
{"time": "2026-12-01T10:42:00Z", "change": "prompt answer_v1 -> answer_v2",
 "author": "asha", "approved_by": "ravi", "pull_request": 42,
 "eval_run": "evals #118: 12/12, refuse 4/4", "released": "canary 5%, then 100%"}
```

Record runtime changes too: feature flag flips, prompt rollbacks during incidents, and changes to guardrail thresholds.

## Human oversight and user reports

- For **high-impact decisions** (credit, hiring, health, access to services), a person reviews or can override the model's output before it takes effect.
- Every AI feature has a **visible way for users to report problems**, and reports reach the owner and the review queue.

## The EU AI Act in brief

The EU AI Act regulates AI systems by risk level. In brief, as of December 2026:

- **Already applying**: the bans on prohibited practices; obligations for providers of **general-purpose AI (GPAI) models**, which have applied since **2 August 2025**; and transparency duties, such as telling people when they are interacting with an AI system.
- **High-risk systems**: the **Digital Omnibus on AI**, adopted in 2026, moved these obligations to **2 December 2027** for stand-alone high-risk systems and **2 August 2028** for high-risk systems embedded in regulated products.

High-risk categories include AI used in areas such as employment, education, credit and essential services. A support helpdesk like the lab's is usually not high-risk, but transparency duties can still apply. The Act is long and its guidance is still evolving: check the current official text and get legal advice for your own case.

## Frameworks that help

- **NIST AI Risk Management Framework (AI RMF)**: a voluntary US framework organised around govern, map, measure and manage.
- **ISO/IEC 42001**: an international standard for an AI management system, which organisations can be certified against.

You don't need to adopt either fully to borrow their structure for your own reviews.

## Lightweight, not heavy

Governance fails when it becomes a separate approval process that teams route around. Keep it light:

- generate records from the pipeline (pull requests, eval runs, deploys) rather than asking people to fill in forms;
- scale effort with risk: a low-risk helpdesk needs an inventory entry and a system card; a high-risk system needs much more;
- review the inventory quarterly and after incidents.

## Try it

1. Write an inventory entry for one AI feature using the table above.
2. Find the last prompt or model change and check whether you can name the author, approver and eval result.
3. Decide whether the feature could fall into an EU AI Act high-risk area, and note the open questions for legal advice.

## Common mistakes

- No single list of AI features and models.
- Prompts edited in production with no record.
- Governance documents that live in a wiki nobody updates.
- Treating every feature as high-risk, or none.
- Quoting old AI Act dates from memory.

## Key terms

- **AI inventory**: the list of AI features with purpose, model, data, risk and owner.
- **System card**: documentation of a whole AI feature, its evaluations and limits.
- **Audit trail**: a record of who changed what, when, and with what evidence.
- **GPAI model**: a general-purpose AI model under the EU AI Act.
- **Digital Omnibus on AI**: the 2026 EU amendment that moved the high-risk dates.
