# Research notes: Google Cloud Digital Leader Exam Prep (24 Dec 2026)

Read in a Claude session on 24 Dec 2026 to plan CB39 (wm-lms tracker CB39). Teach the current state; mention a former
name once where learners meet older material.

## The exam
- Certification page (cloud.google.com/learn/certification/cloud-digital-leader): standard exam 90 minutes, 50-60
  multiple choice, US$99, English/Japanese/Spanish/Portuguese/French, online or onsite proctored, valid 3 years, no
  prerequisites. Renewal exam: 45 minutes, 20 questions, US$60, English/Japanese, from 180 days before expiry.
- Exam guide PDF (services.google.com/fh/files/misc/cloud_digital_leader_exam_guide_english.pdf), "launched on
  August 12, 2026": six sections, ~18/18/18/18/18/10%. Transcribed in `exam-guides/google-cloud-digital-leader.md`.
  The older guide had six sections too, but this one adds agentic AI (1.1, 3.1), AI Hypercomputer, AI-ready data
  platform, Agent Platform names, data quality dimensions, LLM attacks, Google Threat Intelligence, Google Security
  Operations, AI Protection, Model Armor, digital sovereignty and Dynamic Workload Scheduler.
- Official prep: Cloud Digital Leader learning path on Google Skills (cloudskillsboost.google/paths/9), study guide
  PDF, untimed sample questions (English only).

## Names in 2026 (and what they were)
- Gemini Enterprise Agent Platform ("Agent Platform") = successor to Vertex AI (22 Apr 2026); Agent Studio = formerly
  Vertex AI Studio; AutoML on Agent Platform (CB20 research, `google-cloud-generative-ai-leader-exam-prep.md`).
- Managed Service for Apache Spark = formerly Dataproc on Compute Engine and Serverless for Apache Spark (docs
  docs.cloud.google.com/managed-spark; Google Cloud blog "Enhancements to Managed Service for Apache Spark clusters",
  June 2026). The exam guide uses the new name.
- Data Studio = Looker Studio renamed back in April 2026 (Google Cloud blog "Looker Studio is Data Studio",
  10 Apr 2026; docs.cloud.google.com/data-studio; datastudio.google.com). Free tier and Data Studio Pro. Looker stays the
  enterprise BI platform, developed separately.
- Google Security Operations = formerly Chronicle; Google Cloud Observability = formerly the operations suite
  (Stackdriver); Cloud Run functions = formerly Cloud Functions; Gemini Notebook = formerly NotebookLM;
  Dataplex Universal Catalog = formerly Dataplex Catalog / Data Catalog.
- GKE editions: standard and enterprise tiers; the guide still names "GKE Enterprise" for hybrid and multicloud fleets
  (cloud.google.com/kubernetes-engine/enterprise/docs/concepts/gke-editions).
- Compliance Reports Manager: where customers download Google Cloud's audit reports and certificates (the guide says
  "compliance resource manager").

## Teaching choices
- Business view, no commands. Products named exactly so the renderer's logo library matches them.
- Never name Gemini model versions, prices or free-tier limits; point to the official pages.
- Labs: Gemini Notebook, gcping.com and the locations page, BigQuery sandbox (no card), Data Studio, Google AI Studio,
  document labs, and three short console labs in a trial project with a budget alert (Cloud Run hello sample, IAM and
  audit logs, budgets and the pricing calculator).
