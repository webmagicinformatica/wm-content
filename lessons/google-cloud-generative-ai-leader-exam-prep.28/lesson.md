# Human in the loop and keeping models healthy: monitoring, versions and drift

A health insurer launches an assistant that summarises claims for its assessors. At launch, the summaries are excellent. Six months later, a new claim form is introduced, and the summaries quietly start missing key details. No one notices for weeks, because no one is watching the numbers and no person checks the summaries any more. Gen AI systems are not "build once and forget". They need **people in the loop** and **ongoing care**.

## Human in the loop (HITL)

**Human in the loop** means people **review, correct or approve** AI output at chosen points. It is essential for:

- **Sensitive areas**: healthcare, finance and legal work, where a mistake can harm someone.
- **High-risk decisions**: approving a loan, rejecting a claim, changing a diagnosis.
- **Content moderation**: deciding whether borderline content breaks the rules.

HITL is not a sign that the AI failed. It puts human judgement where it matters most, and lets the AI handle the routine work.

## Two kinds of review

| | Pre-generation review | Post-generation review |
|---|---|---|
| When | **Before** outputs reach users | **After** deployment |
| What | A person checks, edits or approves the output | Users and reviewers give feedback on outputs already used |
| Example | An assessor approves each claim summary before a decision | Assessors rate summaries; low ratings are studied to improve prompts or data |
| Benefit | Stops errors reaching people | Finds patterns and improves the system over time |

Many systems use both: pre-generation review for high-risk outputs, post-generation feedback for everything.

## Monitoring: is it still working?

Google-recommended practices for watching a model in production:

- **Key performance indicators (KPIs)**: the business measures you set at the start, such as accuracy of summaries, time saved per claim, or user satisfaction.
- **Performance tracking**: watching those measures over time, on a dashboard, with alerts.
- **Drift monitoring**: **drift** is when the data a model sees in production changes from the data it was built and tested on, so quality slips. The new claim form is drift. On Agent Platform, **Model Monitoring** watches for drift and alerts you when it crosses a threshold you set.
- **Evaluation on a test set**: keep a fixed set of example inputs with known good answers, and re-run it regularly and after every change. If the score drops, investigate.

## Versions and upgrades

Models change, and so do your prompts and settings.

- **Versioning**: keep track of which model version, prompt and settings are in use. On Agent Platform, **Model Registry** stores and versions your models, so you can see what is deployed and roll back.
- **Automatic model upgrades**: some ways of calling a model move to newer versions automatically. That brings improvements, but behaviour can change.
- Good practice: **pin a version** for stability in important systems, **plan upgrades**, and **retest on your test set before switching**.

## Other healthy habits

- **Security patches and updates**: keep the software, libraries and infrastructure around the model up to date.
- **Agent Platform Feature Store**: a **feature** is an input value a model uses, such as "number of claims this year". Feature Store keeps those values defined and served **consistently**, so the model sees the same kind of data in training and in production.
- **An owner**: every AI system needs a named person or team who **watches the metrics and acts** when they move. Without an owner, alerts are ignored.

## A worked example

The insurer fixes its process:

1. It sets KPIs: summary accuracy, measured by assessor ratings, and time saved per claim.
2. A dashboard tracks them, and drift monitoring alerts the owner when incoming claims differ from what the system was tested on.
3. When the new claim form arrives, the drift line crosses the threshold. The owner is alerted the same week.
4. The team updates the prompt for the new form and re-runs the test set before switching.
5. Meanwhile, summaries flagged as low confidence go to an assessor, who checks and approves them before any decision.

## Try it

1. Pick a gen AI use in your organisation, or an imaginary one such as a support assistant.
2. Write three KPIs, one drift signal you would watch, and who the owner is.
3. Mark which outputs need pre-generation review and which only need post-generation feedback.
4. Write five test questions with good answers to re-run after every change. Nothing to clean up.

## Exam tips

- **HITL** for sensitive areas, high-risk decisions and content moderation.
- **Pre-generation review** checks outputs before users see them; **post-generation review** uses feedback after deployment.
- **Model Monitoring** watches for **drift**; **Model Registry** handles **versioning**.
- Pin versions, plan upgrades and **retest** before switching; **Feature Store** keeps features consistent.

## Key terms

- **Human in the loop (HITL)**: people review, correct or approve AI output.
- **Drift**: production data changing from the data a model was built and tested on.
- **KPI**: a key performance indicator, a business measure of success.
- **Model Registry**: Agent Platform's store for model versions.
- **Feature Store**: keeps model input features consistent between training and production.
