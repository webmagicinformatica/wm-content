# Research notes: Google Cloud Generative AI Leader Exam Prep (23 Dec 2026)

Read in a Claude session on 23 Dec 2026 to plan CB20 (wm-lms BLUEPRINT v54). Teach the current state; mention a
former name once where learners meet older material.

## The exam
- Certification page (cloud.google.com/learn/certification/generative-ai-leader): 90 minutes, 50-60 multiple choice,
  US$99, English/Japanese/Spanish, online or onsite proctored, valid 3 years, no prerequisites, any job role.
- Exam guide and study guide PDFs (services.google.com/fh/files/misc/generative_ai_leader_exam_guide_english.pdf and
  ..._study_guide_english.pdf): four sections ~30/35/20/15%. Transcribed in `exam-guides/<slug>.md`.
- Official prep: Generative AI Leader learning path on Google Skills (cloudskillsboost.google/paths/1951), sample
  questions (untimed, English only).

## Names in 2026 (and what they were)
- **Gemini Enterprise Agent Platform** ("Agent Platform") launched 22 Apr 2026 as the successor to Vertex AI (Google
  Cloud blog "Introducing Gemini Enterprise Agent Platform"; docs.cloud.google.com/gemini-enterprise-agent-platform).
  The API is still `aiplatform.googleapis.com`. Components in the docs: Agent Development Kit, Studio (Agent Studio,
  formerly Vertex AI Studio), Agent Garden, Model Garden, RAG Engine, Vector Search, Agent Runtime (formerly Agent
  Engine), Sessions, Memory Bank, Agent Registry, Agent Identity, Agent Gateway, agent evaluation, observability.
- **Agent Search** = formerly Vertex AI Search (search and recommendations, prebuilt RAG with citations,
  permission-aware). Same as CB2's `gcp-ai.02`.
- **Gemini Notebook** = formerly NotebookLM, renamed 16 Jul 2026 (blog.google "NotebookLM is now Gemini Notebook";
  Workspace Updates, July 2026). Still at notebooklm.google.com redirects; notebooks also inside the Gemini app.
- **Gemini Enterprise** (Oct 2025, formerly Google Agentspace): employees' front door to agents and search across
  company data; no-code agent building (Workflow Builder, formerly Agent Designer, as taught in CB2).
- **Customer Engagement Suite** (exam guide's name): Conversational Agents (now built in **CX Agent Studio**), Agent
  Assist, Conversational Insights (the study guide: Customer Experience Insights), Contact Center as a Service. The
  study guide groups them as Gemini Enterprise for Customer Experience.
- **Gemini app** plans: the exam guide still says "Gemini Advanced"; Google sells the paid tiers as Google AI plans
  (Pro, Ultra). Teach "Gemini Advanced (the guide's name for the paid tier)" and tell learners to check current plans.
- Workspace: "Gemini for Google Workspace" / "Google Workspace with Gemini" (Gemini in Gmail, Docs, Sheets, Slides,
  Meet, Chat; included in Business and Enterprise plans since 2025).
- Gemini for Google Cloud: Gemini Cloud Assist, Gemini Code Assist, Gemini in BigQuery, Gemini in Security Command
  Center.
- Model versions change monthly (Agent Platform release notes list many new Gemini models in Oct-Dec 2026): name
  families only (Gemini, Gemma, Imagen, Veo, Gemini Nano), never version numbers; say "check Model Garden".

## Other facts used
- AI Hypercomputer: Google Cloud's integrated supercomputing architecture (TPUs, GPUs, storage, networking, software,
  flexible consumption). TPUs: Google-designed accelerators. LiteRT (formerly TensorFlow Lite) and Gemini Nano for on-device AI.
- SAIF (Secure AI Framework, saif.google): six core elements: expand strong security foundations to the AI ecosystem;
  extend detection and response; automate defenses; harmonize platform-level controls; adapt controls for faster
  feedback loops; contextualize AI system risks in surrounding business processes.
- Google's AI Principles (ai.google/principles, revised Feb 2025): bold innovation, responsible development and
  deployment, collaborative progress.
- Model Armor: screens prompts and responses (prompt injection, jailbreak, sensitive data, harmful content).
- Sensitive Data Protection (formerly Cloud DLP): de-identification by masking, tokenization (pseudonymization),
  generalization.
- Google AI Studio (aistudio.google.com): free prototyping with the Gemini API in many countries; Grounding with Google
  Search toggle, temperature and other run settings, "Get code". Agent Studio: in the Google Cloud console, enterprise
  controls (IAM, VPC Service Controls, data residency, SLAs).
