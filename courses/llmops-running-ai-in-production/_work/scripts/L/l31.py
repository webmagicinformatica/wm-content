import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.31"
TITLE = "Governance: model inventory, audit trails and the EU AI Act timeline"
notes = r'''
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
'''
lines = [
 ("t1","title","A large customer's security team asks three questions. Which AI features do you run, on which models? Who changed the helpdesk prompt last month, and how was it tested? How do users report a harmful answer?"),
 ("t2","title","If answering takes a week of digging, you have a governance problem. Good governance is mostly the records your LLMOps practices already produce, kept in one place."),
 ("i1","inventory","Start with an inventory: one list of every AI feature. For each, record the purpose and users, the model and version, and the data it uses."),
 ("i2","inventory","Add a risk level, an owner, and the provider's deprecation dates. The model inventory you keep for upgrades is the same list; governance adds purpose, data and risk."),
 ("i3","inventory","Then documentation. Model cards come from the provider. A system card is yours: what the feature does, its models and data, eval results, known limits and intended use. Keep it in the repository."),
 ("i4","inventory","For the helpdesk, the entry is short: support answers for signed-in users, two pinned small models, help articles as data, low risk because it takes no actions, and the support platform team as owner."),
 ("a1","audit","Next, audit trails. If prompts and model config change through pull requests with an eval gate, most of the trail already exists."),
 ("a2","audit","One record links the change, here prompt version one to version two, to its author and approver."),
 ("a3","audit","It also links the eval run and how it was released, first to a canary, then to everyone. Record runtime changes too, such as flag flips and rollbacks during incidents."),
 ("h1","oversight","For high-impact decisions, such as credit, hiring or access to services, a person reviews or can override the output. And every AI feature needs a visible way for users to report problems."),
 ("h2","oversight","Reports should reach the feature's owner and the review queue, the same loop that online evaluation uses, so a report becomes a labelled case rather than a forgotten email."),
 ("e1","euact","Now the EU AI Act, in brief. It regulates AI systems by risk level. Some obligations already apply, including the bans on prohibited practices and transparency duties."),
 ("e2","euact","Obligations for providers of general-purpose AI models have applied since the second of August twenty twenty-five.", {"cap":"Obligations for providers of general-purpose AI models have applied since 2 August 2025."}),
 ("e3","euact","For high-risk systems, the Digital Omnibus adopted in twenty twenty-six moved the obligations to the second of December twenty twenty-seven for stand-alone systems.", {"cap":"For high-risk systems, the Digital Omnibus adopted in 2026 moved the obligations to 2 December 2027 for stand-alone systems."}),
 ("e4","euact","And to the second of August twenty twenty-eight for high-risk systems embedded in regulated products.", {"cap":"And to 2 August 2028 for high-risk systems embedded in regulated products."}),
 ("e5","euact","A support helpdesk is usually not high-risk, but transparency duties can still apply. The guidance is still evolving, so check the current official text and get legal advice for your case."),
 ("e6","euact","High-risk areas include AI used in employment, education, credit and essential services. If your feature touches one of these, involve legal advice early, not weeks before launch."),
 ("f1","frameworks","Two frameworks help structure the work. The NIST AI Risk Management Framework is a voluntary framework built around govern, map, measure and manage."),
 ("f2","frameworks","ISO 42001 is an international standard for AI management systems that organisations can be certified against. You can borrow their structure without adopting them fully.", {"cap":"ISO/IEC 42001 is an international standard for AI management systems that organisations can be certified against. You can borrow their structure without adopting them fully."}),
 ("f3","frameworks","Above all, keep governance light. Generate records from the pipeline instead of forms, scale effort with risk, and review the inventory every quarter and after incidents."),
 ("q1","quiz","Quick question. Under the Digital Omnibus, from when do the EU AI Act's obligations apply to a stand-alone high-risk AI system?"),
 ("q2","quiz","From the second of December twenty twenty-seven. Systems embedded in regulated products follow on the second of August twenty twenty-eight.", {"cap":"From 2 December 2027. Systems embedded in regulated products follow on 2 August 2028."}),
 ("r1","recap","So, keep an inventory of AI features with purpose, model, data, risk and owner, plus a short system card."),
 ("r2","recap","Let pull requests and eval runs form the audit trail, and give users a way to report problems."),
 ("r3","recap","Know the EU AI Act dates, check the current text, and keep governance light and scaled to risk."),
 ("o1","outro","Next, we'll look at running inference on Kubernetes: GPUs, KServe, llm-d and the Inference Gateway."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Records that satisfy auditors, without slowing delivery"]},
 {"id":"inventory","template":"bullets","title":"Inventory and documentation",
  "items":["**Purpose**, users, **model** and version","**Data**, **risk** level, owner","**System card** in the repository"],
  "cues":[("i1","purpose"),("i2","risk"),("i3","system")]},
 {"id":"audit","template":"code","title":"One audit trail record","language":"json",
  "code":"{\"time\": \"2026-12-01T10:42:00Z\",\n \"change\": \"prompt answer_v1 -> answer_v2\",\n \"author\": \"asha\", \"approved_by\": \"ravi\",\n\n \"pull_request\": 42,\n \"eval_run\": \"evals #118: 12/12, refuse 4/4\",\n \"released\": \"canary 5%, then 100%\"}",
  "items":["Pull requests form the **trail**","Record **runtime** changes too"],
  "cues":[("a2","author"),("a3","eval")]},
 {"id":"oversight","template":"bullets","title":"Human oversight",
  "items":["People review **high-impact** decisions","Users can **report** problems"],
  "cues":[("h1","high-impact"),("h1","report")]},
 {"id":"euact","template":"diagram","title":"EU AI Act timeline",
  "items":["Prohibited practices -> GPAI obligations: 2 Aug 2025","GPAI obligations -> Stand-alone high-risk: 2 Dec 2027","Stand-alone high-risk -> Embedded high-risk: 2 Aug 2028"],
  "cues":[("e2","general-purpose"),("e3","stand-alone"),("e4","embedded")]},
 {"id":"frameworks","template":"bullets","title":"Frameworks and a light touch",
  "items":["**NIST AI RMF**: govern, map, measure, manage","**ISO/IEC 42001**: AI management systems","Records from the **pipeline**, effort by **risk**"],
  "cues":[("f1","NIST"),("f2","ISO"),("f3","pipeline")]},
 {"id":"quiz","template":"quiz","title":"After the Digital Omnibus, when do high-risk obligations apply to a stand-alone system?",
  "items":["2 August 2025","2 August 2026","2 December 2027","2 August 2028"],"answer":"C",
  "cues":[("q2","December")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["**Inventory** and system cards","Pull requests as the **audit trail**","EU AI Act **dates**; light, risk-based"],
  "cues":[("r1","inventory"),("r2","audit"),("r3","dates")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: running inference on Kubernetes"]},
]
yt = {"summary":"Governance for LLM features is mostly the records good LLMOps already produces. This lesson covers an AI feature inventory, system cards, audit trails built from pull requests and eval runs, human oversight, the EU AI Act timeline after the 2026 Digital Omnibus, and frameworks such as the NIST AI RMF and ISO/IEC 42001.",
      "hashtags":["LLMOps","AIGovernance"],
      "tags":["AI governance","EU AI Act timeline","Digital Omnibus AI","AI inventory","audit trail","system card","NIST AI RMF","ISO 42001","LLMOps"]}
build(KEY, notes, "Inventory, audit trails and the EU AI Act dates", lines, scenes, yt, "llmops-governance")
