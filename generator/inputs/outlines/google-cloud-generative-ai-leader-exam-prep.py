"""The planned outline of Google Cloud Generative AI Leader Exam Prep (wm-lms BLUEPRINT v54, CB20-02).

Planned in a Claude session from the official exam guide and study guide (read 23 Dec 2026;
generator/inputs/exam-guides/<slug>.md, research notes in generator/inputs/research/<slug>.md). Written in Claude
sessions (no API key, owner 22 Dec) against the generator's dry-run prompts and saved with tools/ingest_answers.py.
Run once to write courses/<slug>.yaml and the lesson and lab meta files (re-running keeps keys by title; written work
is never retitled):

    python3 generator/inputs/outlines/google-cloud-generative-ai-leader-exam-prep.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "google-cloud-generative-ai-leader-exam-prep"

BROWSER = "your browser, signed in with a personal Google account (free)"
STUDIO = "Google AI Studio (aistudio.google.com) in your browser, signed in with a personal Google account (free)"
CLOUD = "your own Google Cloud project with the free trial or billing, in the Google Cloud console in your browser"
DOCS = "a document or spreadsheet of your choice (Google Docs or Sheets work well), plus the Gemini app to help draft"


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": exam}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, *, analogy=""):
    """A new shared Google lesson (gcp-ai module): written course-neutral, for this and later Google courses."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


def R(ref, title, exam=()):
    """A shared library lesson reused as written: its title, length and brief are the library's; only the exam
    tags are this course's. It keeps its one existing video (which must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=BROWSER, ui="90%", env="browser"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: the Generative AI Leader exam and your study kit",
    "lessons": [
        L("The Generative AI Leader exam: four domains, 50 to 60 questions, 90 minutes", 5,
          "Explain who the Generative AI Leader exam is for, how it is delivered and weighted, and how this course maps to it.",
          ["who it is for: any job role, technical or not; it tests strategic understanding and business-level knowledge of Google Cloud's gen AI offerings, not building or coding",
           "format: 50 to 60 multiple-choice questions in 90 minutes, online-proctored or at a test centre, in English, Japanese or Spanish; no prerequisites; valid for 3 years with a renewal exam",
           "the four domains and weights: Fundamentals of gen AI ~30%, Google Cloud's gen AI offerings ~35%, Techniques to improve gen AI model output ~20%, Business strategies for a successful gen AI solution ~15%",
           "fee (US$99 plus tax at the time of writing): check the current details on the official certification page",
           "the official prep: the exam guide, the study guide, the free Generative AI Leader learning path on Google Skills and the untimed sample questions",
           "how the course sections, labs, quizzes and two full practice exams map to the four domains"],
          "the four domains as a bar chart of weights, then the course path with each section lighting up its domain.", []),
        R("core-exam.02", "Reading an exam guide: domains, weights and objectives"),
        L("Product names in 2026: Agent Platform, Agent Studio, Agent Search and Gemini Notebook", 5,
          "Recognise the current names of Google's gen AI products and match them to the older names found in blogs and older study material.",
          ["Vertex AI grew into Gemini Enterprise Agent Platform (Agent Platform for short) in April 2026: Google Cloud's unified platform to build, deploy, govern and optimise models and agents",
           "Vertex AI Studio is now Agent Studio; Vertex AI Search is now Agent Search; AutoML is Agent Platform AutoML",
           "NotebookLM was renamed Gemini Notebook in July 2026; Google Agentspace became part of Gemini Enterprise",
           "the Customer Engagement Suite (Conversational Agents, Agent Assist, Conversational Insights, Contact Center as a Service): the study guide groups it as Gemini Enterprise for Customer Experience, and conversational agents are built in CX Agent Studio",
           "the exam guide still says Gemini Advanced for the paid tier of the Gemini app: Google now sells it as Google AI plans",
           "model versions change every few months: learn the families (Gemini, Gemma, Imagen, Veo) and check Model Garden for current versions"],
          "a two-column 'then and now' table that turns each old name into its 2026 name.", ["D2"],
          analogy="A company that renames its departments still has the same teams: learn the new door signs, and you'll find everyone."),
        L("Your study kit: the Gemini app, Gemini Notebook, Google AI Studio and a Google Cloud trial", 5,
          "Set up the free tools used in this course's labs and know which lab needs a Google Cloud project.",
          ["a personal Google account opens the Gemini app (gemini.google.com), Gemini Notebook and Google AI Studio (aistudio.google.com) at no cost; availability depends on your country and age",
           "most labs use only these free tools; one lab looks around a Google Cloud project, where the free trial credit for new customers covers it (check the current offer)",
           "never paste confidential work data into a personal account: use public or made-up material in every lab",
           "a Google Workspace or Gemini Enterprise account at work may have more features, set by your administrator; the labs don't need one",
           "how to use the study kit: Gemini Notebook over the exam guide for questions, the Gemini app for drafting, AI Studio for experiments"],
          "four tool tiles (Gemini app, Gemini Notebook, Google AI Studio, Google Cloud console) each with 'free' or 'trial' under it, and the lab numbers that use it.", []),
    ],
    "labs": [
        LAB("Lab: Build your exam study notebook in Gemini Notebook", 4, 20,
            ["Sign in to Gemini Notebook (notebooklm.google.com redirects there) with a personal Google account and create a notebook named 'Generative AI Leader exam'.",
             "Add the official exam guide and study guide as sources by pasting their public PDF links (from the certification page) as website sources.",
             "Ask the notebook three questions: the four domains and their weights, what Agent Search is, and what SAIF stands for; open a citation for each answer and check it against the PDF.",
             "Generate a study guide or briefing document from the sources and save it as a note.",
             "Open the Gemini app and ask it for a four-week study plan that fits 30 minutes a day; save the plan as a note in your notebook."],
            "Your notebook has the two official sources, three answers whose citations you opened, a saved study guide note and your study plan.",
            "Nothing to delete. Keep the notebook: later labs and your revision use it."),
    ],
    "quiz": {"focus": [
        "Who the exam is for (any role, business-level knowledge)",
        "Which domain carries the most weight",
        "How many questions and how long",
        "What the exam does not test (coding, implementation)",
        "The current name of Vertex AI",
        "The current name of Vertex AI Search",
        "What Gemini Notebook was formerly called",
        "Why labs use public or made-up data in a personal account",
        "Where to check the current exam fee and languages",
        "Turning an objective into study tasks",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Generative AI fundamentals",
    "lessons": [
        R("core-ai.01", "AI vs ML vs deep learning vs generative AI", exam=["D1"]),
        L("Foundation models, LLMs, multimodal and diffusion models", 6,
          "Define foundation models, large language models, multimodal models and diffusion models, and explain prompt engineering and prompt tuning in a sentence each.",
          ["a foundation model is a large model trained on massive, diverse, mostly unlabeled data, so one model can be adapted to many tasks",
           "a large language model (LLM) is a foundation model for understanding and generating human language; natural language processing (NLP) is the wider field of AI and language",
           "a multimodal foundation model works across text, images, audio, video and code in one model (Gemini is multimodal)",
           "a diffusion model creates an image or video by starting from noise and removing it step by step, guided by the prompt (Imagen and Veo use diffusion)",
           "prompt engineering: designing the input to get the output you want; prompt tuning: learning a small set of prompt values (a 'soft prompt') on examples while the model itself stays unchanged",
           "why leaders care: one foundation model can serve many use cases, so the work moves from building models to choosing, prompting, grounding and governing them"],
          "a large model in the centre trained on books, code, images and video, with arrows out to many tasks; then a noisy image clearing step by step into a picture.", ["D1"],
          analogy="A foundation model is a well-read graduate: broad knowledge from day one, then a short induction for your company's specific job."),
        R("core-ai.02", "How an LLM writes answers: next-token prediction", exam=["D1"]),
        R("core-ai.03", "Tokens and context windows", exam=["D1"]),
        L("How machines learn: supervised, unsupervised and reinforcement learning", 5,
          "Choose between supervised, unsupervised and reinforcement learning for a business problem and give an example of each.",
          ["supervised learning: learns from labeled examples to predict a known answer (spam or not, next month's demand, will this customer churn)",
           "unsupervised learning: finds groups and patterns in unlabeled data (customer segments, unusual transactions)",
           "reinforcement learning: learns by trying actions and receiving rewards or penalties (route planning, game play); reinforcement learning from human feedback helps make LLM answers helpful and safe",
           "foundation models are pre-trained largely self-supervised on unlabeled data, then fine-tuned with labeled examples and feedback",
           "exam clue words: 'historical labeled data' means supervised, 'group similar' means unsupervised, 'reward' or 'trial and error' means reinforcement"],
          "three panels: labeled emails sorted into spam and not spam, unlabeled dots forming clusters, and an agent on a grid collecting rewards.", ["D1"]),
        L("What gen AI does for a business: create, summarize, discover and automate", 6,
          "Classify business use cases into create, summarize, discover and automate, and match them to text, image, code and video generation, data analysis and personalisation.",
          ["create: new content such as marketing copy, product images, code, video and personalised offers",
           "summarize: condense long material, such as call transcripts, contracts, reports and meeting notes",
           "discover: find the right information at the right time, such as answers from company documents or insights from data",
           "automate: take over repetitive manual work, such as classifying tickets, extracting invoice fields and drafting replies",
           "examples by function: marketing, customer service, sales, HR, software development, finance; and by industry: retail, healthcare, financial services, media",
           "a good first use case is frequent, text-heavy, low-risk if a draft is wrong, and has a human reviewer"],
          "a 2-by-2 grid labeled Create, Summarize, Discover, Automate, each filling up with example use cases from different departments.", ["D1", "D4"]),
    ],
    "labs": [
        LAB("Lab: Create, summarize, discover and automate in the Gemini app", 6, 20,
            ["Open the Gemini app with a personal Google account and start a new chat.",
             "Create: ask for three product descriptions for a made-up product, each for a different audience.",
             "Summarize: paste a public article or report (for example a public company press release) and ask for a five-bullet executive summary and three risks.",
             "Discover: ask a question that needs current information and check whether Gemini shows its sources; open one source.",
             "Automate: give Gemini ten made-up customer messages and ask it to classify each as billing, delivery or product, as a table.",
             "Write one line per task in a note: which of the four it was, and where a human would still need to check the result."],
            "You have four outputs (descriptions, summary, sourced answer, classification table) and a note naming the category and the human check for each.",
            "Nothing to delete. You can delete the chat from your Gemini activity if you don't want to keep it."),
    ],
    "quiz": {"focus": [
        "AI, ML, deep learning and gen AI nested",
        "What makes a model a foundation model",
        "Multimodal model in a scenario",
        "What a diffusion model does",
        "Prompt engineering vs prompt tuning",
        "Tokens and the context window",
        "Supervised vs unsupervised from a scenario",
        "Reinforcement learning clue words",
        "Classifying a use case as create, summarize, discover or automate",
        "A good first gen AI use case",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Data for AI and the machine learning lifecycle",
    "lessons": [
        L("Data for AI: structured and unstructured, labeled and unlabeled", 5,
          "Tell structured from unstructured data and labeled from unlabeled data with real examples, and explain what each means for an AI project.",
          ["structured data: organised in rows and columns, easy to search (sales tables, CRM records, spreadsheets), often in databases such as BigQuery or Cloud SQL",
           "unstructured data: no predefined format (emails, PDFs, call recordings, images, video, chat logs); most company data is unstructured, and gen AI is good at it",
           "semi-structured data in a sentence (JSON, forms with free-text fields)",
           "labeled data has tags or answers attached (a photo marked 'damaged', a ticket marked 'billing'); unlabeled data is raw; labeling takes time and money",
           "business implications: unstructured data used to be hard to use; foundation models can read it, but it still needs to be found, cleaned and permissioned"],
          "a gallery of data samples (a sales table, a PDF contract, a call recording, a product photo), sorted into structured and unstructured, then a tag appearing on some of them to show labeled.", ["D1"]),
        L("Data quality and accessibility: the six things to check", 6,
          "Assess whether data is good enough and reachable enough for an AI use case using completeness, consistency, relevance, availability, cost and format.",
          ["quality: accurate, complete (no big gaps), consistent (same formats and definitions across sources), relevant (about the task) and current",
           "accessibility: available when needed, at an acceptable cost to store, move and process, in a usable format, with permission to use it",
           "garbage in, garbage out: a model trained or grounded on poor data gives poor answers, and bias in data becomes bias in output",
           "practical checks: who owns the data, where it lives, how often it changes, whether it contains personal data, and whether access rights follow the user",
           "why data readiness is often the longest part of an AI project, and why leaders should fund it early"],
          "a checklist of six data checks with green, amber and red lights for an example dataset of support tickets.", ["D1", "D4"],
          analogy="Data for AI is like ingredients for a restaurant: a great chef can't fix spoiled or missing ingredients."),
        L("The ML lifecycle on Google Cloud: from data to a managed model", 6,
          "Name the stages of the machine learning lifecycle and the Google Cloud tools used at each stage.",
          ["data ingestion: bringing data in (Cloud Storage for files, BigQuery for analytics data, Pub/Sub for streams)",
           "data preparation: cleaning, labeling and transforming (BigQuery, Dataflow, Dataproc; data labeling); features managed in Agent Platform Feature Store",
           "model training: on Agent Platform with AutoML (little code) or custom training (any framework) on GPUs and TPUs; or tuning a foundation model",
           "model deployment: making the model available, as an endpoint for online predictions or as batch predictions",
           "model management: versioning in Model Registry, monitoring for drift with Model Monitoring, automation with Agent Platform Pipelines (MLOps)",
           "for gen AI, many teams skip training and start from a foundation model in Model Garden, but the same lifecycle thinking applies"],
          "a circular lifecycle of five stages (ingest, prepare, train, deploy, manage), each with Google Cloud product names appearing beside it.", ["D1", "D3"]),
    ],
    "labs": [
        LAB("Lab: Assess data readiness for a gen AI use case", 3, 25,
            ["Pick a use case from your work or use the guide's example: an assistant that answers customer questions about orders and returns.",
             "List every data source the use case needs (for example order tables, return policy PDFs, past support emails) in a table.",
             "For each source, record whether it is structured or unstructured, labeled or unlabeled, who owns it and where it lives.",
             "Score each source red, amber or green on completeness, consistency, relevance, availability, cost and format, with a one-line reason.",
             "Write three actions that would raise the lowest scores, and name which ML lifecycle stage each action belongs to."],
            "Your data readiness table covers every source with six scores and reasons, and lists three actions with their lifecycle stage.",
            "Nothing to delete. Keep the document: the business case lab later in the course builds on it.",
            where=DOCS, env="documents"),
    ],
    "quiz": {"focus": [
        "Structured vs unstructured from examples",
        "Labeled vs unlabeled data",
        "Why most company data is unstructured",
        "Completeness vs consistency",
        "Relevance and format in a scenario",
        "Data accessibility and cost",
        "Ordering the ML lifecycle stages",
        "Which tool versions models",
        "Which tool watches for drift",
        "Feature Store's purpose",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "The gen AI landscape and Google's foundation models",
    "lessons": [
        L("The five layers of gen AI: infrastructure, models, platforms, agents and applications", 6,
          "Place any gen AI product on one of five layers and explain what each layer means for a business decision.",
          ["infrastructure: the compute, storage and networking that train and run models (GPUs, TPUs, data centres, cloud)",
           "models: the foundation models themselves (Gemini, Gemma, Imagen, Veo and third-party or open models)",
           "platforms: APIs, data management, deployment, evaluation and governance tools that sit between models and what you build (Gemini Enterprise Agent Platform)",
           "agents: software that pursues a goal by reasoning, using tools and acting (agents built with Agent Platform, or ready-made in Gemini Enterprise)",
           "applications: the user-facing layer people use (the Gemini app, Gemini in Workspace, a customer chat on your website)",
           "business implications: the higher the layer, the faster to value and the less control; the lower, the more control and the more skills and cost; most companies buy at the top and build in the middle"],
          "a five-layer stack from infrastructure at the bottom to applications at the top, with Google product logos placed on each layer, and a 'speed vs control' arrow alongside.", ["D1"]),
        N("gcp-ai.06", "Google's foundation models: Gemini, Gemma, Imagen and Veo", 6,
          "Match Google's foundation models to their strengths and use cases: Gemini, Gemma, Imagen, Veo and Gemini Nano.",
          ["Gemini: Google's most capable multimodal model family (text, images, audio, video and code in and out), with long context and reasoning; versions come in larger and faster, cheaper sizes",
           "Gemma: a family of lightweight open models built from the same research; download, customise and run on your own hardware, on a laptop or in your own cloud, for local or specialised use",
           "Imagen: text-to-image diffusion models for high-quality images and image editing",
           "Veo: video generation from text or still images",
           "Gemini Nano: the smallest Gemini, built to run on devices (on-device AI, offline and private)",
           "versions change often: pick the family by need, then check Model Garden for the current version, price and limits"],
          "four model cards (Gemini, Gemma, Imagen, Veo) with an icon of their input and output, and Gemini Nano on a phone.", ["D1"]),
        L("Choosing a foundation model for a business use case", 6,
          "Choose a foundation model for a use case by weighing modality, context window, security, availability and reliability, cost, performance and customisation.",
          ["modality: the input and output types the use case needs (text only, images, audio, video)",
           "context window: how much text the model can consider at once; larger windows handle long documents but cost more per request",
           "security and privacy: where data is processed, whether it is used for training, data residency and access controls",
           "availability and reliability: uptime commitments, regional availability, quotas and fallbacks",
           "cost and performance: quality, speed (latency) and price per token; a smaller model is often good enough and much cheaper",
           "fine-tuning and customisation: whether the model can be tuned or grounded for your domain; open models like Gemma for full control"],
          "a scorecard with seven criteria and three candidate models (a large Gemini, a fast Gemini, Gemma) scored for a customer-support use case.", ["D1", "D4"]),
    ],
    "labs": [
        LAB("Lab: Compare Gemini models in Google AI Studio", 3, 20,
            ["Open Google AI Studio with a personal Google account and start a new chat prompt.",
             "Choose a fast, low-cost Gemini model in the model picker and paste a short public article; ask for a three-bullet summary for an executive.",
             "Run the same prompt with a larger Gemini model and compare quality, speed and the token count shown.",
             "Add an image (a public chart or a photo you took) and ask a question about it to see multimodal input.",
             "Record in a short table which model you would choose for a high-volume support summary and which for a board briefing, and why."],
            "Your table compares two Gemini models on quality, speed and tokens, with an image question answered and a choice made for two use cases.",
            "Nothing to delete. AI Studio keeps prompts in your Google Drive; delete them there if you don't want them."
            , where=STUDIO),
    ],
    "quiz": {"focus": [
        "Placing a product on the right layer",
        "Speed vs control across the layers",
        "Gemini's strengths",
        "When Gemma fits better than Gemini",
        "Imagen vs Veo",
        "On-device AI with Gemini Nano",
        "Choosing by modality",
        "Context window trade-off",
        "Cost and performance trade-off",
        "Why to check Model Garden for versions",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Why Google Cloud for gen AI",
    "lessons": [
        L("Google's AI-first approach, ecosystem and open approach", 5,
          "Explain how Google's AI-first approach, its integrated ecosystem and its open approach benefit an organisation choosing a gen AI platform.",
          ["AI-first: decades of research (the Transformer architecture came from Google researchers in 2017, plus Google DeepMind's work) turned into products quickly",
           "an integrated ecosystem: gen AI built into Search, Workspace, Android, Chrome and Google Cloud, so people meet it where they already work",
           "open approach: Model Garden offers Google, third-party and open models; Gemma is open; open-source frameworks such as the Agent Development Kit; open protocols for agents (Agent2Agent, MCP)",
           "benefits: choice, no lock-in to one model, and the ability to switch models as better ones arrive",
           "commitment to future innovation: models and features ship continuously, so plans should expect change"],
          "a hub of Google products around a Gemini core, then a Model Garden shelf with Google, partner and open models side by side.", ["D2"]),
        L("Enterprise-ready AI: responsible, secure, private, reliable and in your control", 6,
          "Describe what makes Google Cloud's AI platform enterprise-ready and how it gives an organisation control over its data and models.",
          ["responsible: Google's AI Principles, safety filters and evaluation tools built into the platform",
           "secure and private: your prompts and data aren't used to train Google's models without permission, data is encrypted, access is controlled with IAM, and data residency choices are available",
           "reliable and scalable: global infrastructure, service level agreements and capacity for production traffic",
           "control over your data: governance, choice of first-party and open models, pre-built or customisable solutions, and agents that act within permissions you set",
           "democratised AI: low-code and no-code tools (Agent Studio, Gemini Enterprise, AppSheet), pre-trained APIs and models let non-specialists build",
           "check the current terms: data handling commitments are in Google Cloud's service terms and AI documentation"],
          "five shields (responsible, secure, private, reliable, scalable) around an enterprise building, then a ladder from no-code to full code.", ["D2"]),
        N("gcp-ai.10", "AI-optimised infrastructure: AI Hypercomputer, TPUs and GPUs", 5,
          "Explain the components of Google Cloud's AI-optimised infrastructure and why they matter for cost and speed.",
          ["AI Hypercomputer: Google Cloud's integrated system of hardware, software and consumption options tuned for AI training and serving",
           "TPUs (Tensor Processing Units): accelerators Google designs for AI, used to train and serve Gemini, available in Google Cloud",
           "GPUs: NVIDIA GPUs available alongside TPUs, for workloads and frameworks that need them",
           "data centres and global network: energy-efficient data centres and a private network that moves data quickly",
           "flexible consumption: on-demand, committed use, Spot and scheduled capacity to balance cost and availability",
           "AI on the edge: Gemini Nano and LiteRT run models on devices when latency, connectivity or privacy require it"],
          "a stack of AI Hypercomputer layers (accelerators, storage, network, software, consumption) with a TPU chip highlighted, and a phone at the edge.", ["D2", "D1"]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "What AI-first means in practice",
        "Benefit of the integrated Google ecosystem",
        "Benefit of the open approach",
        "Model Garden's choice of models",
        "Data used for training: the enterprise commitment",
        "How IAM supports control",
        "Democratised AI tools",
        "What a TPU is",
        "What AI Hypercomputer combines",
        "When to run AI at the edge",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Gen AI for everyday work: Gemini, Workspace and Gemini Enterprise",
    "lessons": [
        L("The Gemini app and Gems: a personal AI assistant at work", 6,
          "Describe what the Gemini app and its paid tier offer, and when a Gem saves a team time.",
          ["the Gemini app: chat with Gemini to write, summarise, translate, brainstorm, analyse files and create images, on the web and on phones",
           "the paid tier (the exam guide says Gemini Advanced; Google now sells Google AI plans) adds the most capable models, longer context and more features; for work accounts the Gemini app comes with enterprise-grade data protection",
           "Gems: saved custom assistants with your own instructions (and files) for repeated tasks, such as a brand-voice writer or a meeting-notes formatter",
           "saved info and prompt templates: store preferences once instead of repeating them",
           "business value: time saved on drafting and research for everyone, not only technical staff"],
          "a Gem being created: name, instructions and a knowledge file, then the same request answered by plain Gemini and by the Gem.", ["D2", "D3"]),
        L("Gemini Notebook: research grounded in your own sources", 5,
          "Explain how Gemini Notebook grounds answers in the sources you add and where it fits in a business.",
          ["Gemini Notebook (formerly NotebookLM): add documents, PDFs, websites, videos and notes, then ask questions answered only from those sources, with citations",
           "outputs: summaries, study guides, briefing documents, mind maps and audio overviews (a podcast-style discussion)",
           "notebooks also open inside the Gemini app; Gemini Enterprise can offer it to employees with enterprise protections (the exam guide mentions a Gemini Notebook API)",
           "use cases: onboarding packs, policy Q&A, research synthesis, preparing for meetings",
           "why it reduces hallucinations: it is grounded in your sources and shows where each answer came from"],
          "sources dropping into a notebook, a question answered with numbered citations, and a citation opening to the exact passage.", ["D2", "D3"]),
        L("Gemini in Google Workspace and Gemini for Google Cloud", 6,
          "Recognise what Gemini does inside Gmail, Docs, Sheets, Slides, Meet and Chat, and what Gemini for Google Cloud does for technical teams.",
          ["Gemini in Gmail (draft and summarise), Docs (write and refine), Sheets (organise and analyse), Slides (create images and slides), Meet (take notes, translate captions) and Chat (summarise threads)",
           "business value: AI where people already work, with the organisation's admin controls and data protections",
           "included in Workspace business and enterprise plans: check the current plan details",
           "Gemini for Google Cloud: Gemini Cloud Assist (design, operate and troubleshoot cloud apps), Gemini Code Assist (write and debug code), Gemini in BigQuery (analyse data) and Gemini in Security Command Center (security investigations)",
           "low-code ways to use Gemini: Apps Script and AppSheet"],
          "the Workspace app icons lighting up one by one with a short example of what Gemini does in each, then the Google Cloud console with Gemini Cloud Assist.", ["D2"]),
        L("Gemini Enterprise: search, assistants and agents across your company's data", 6,
          "Describe Gemini Enterprise and its business value: one place where employees search company data and use or build agents.",
          ["Gemini Enterprise is the front door to AI at work: chat, multimodal search across company sources and agents, in one interface",
           "connectors bring in data from Google Workspace, Microsoft 365, Salesforce, Jira, ServiceNow and more, and results respect each user's access rights",
           "agents: Google-made agents (for example for deep research and data analysis), partner agents, and custom agents built without code or by developers with Agent Platform",
           "governance: admins control which agents and data sources are available, with enterprise security and auditing",
           "use cases: a sales rep preparing for a call, HR answering policy questions, an analyst researching a market",
           "editions and pricing change: check the current Gemini Enterprise editions page"],
          "an employee's question fanning out to Drive, a CRM and a ticketing system, coming back as one cited answer, and an agent gallery beside it.", ["D2"]),
    ],
    "labs": [
        LAB("Lab: Build a Gemini skill and a policy notebook for a team task", 4, 25,
            ["In the Gemini app, create a skill for a repeated team task (for example 'Meeting notes to action items'): give it a name, instructions with the output format and a tone.",
             "Test the skill with a made-up meeting transcript; refine the instructions once and test again.",
             "In Gemini Notebook, create a notebook with two or three public policy documents (for example a public company's travel or returns policy).",
             "Ask three policy questions, including one the sources can't answer, and note how the notebook handles it.",
             "Write a short note comparing the skill and the notebook: which one to use when, and what a team would gain."],
            "Your skill produces formatted action items from a transcript, your notebook answers with citations and declines the unanswerable question, and your note compares the two.",
            "Delete the skill and the notebook if you don't want to keep them (the Skills page and the notebook's menu)."),
    ],
    "quiz": {"focus": [
        "What a Gemini skill (formerly a Gem) is for",
        "Paid tier of the Gemini app",
        "Gemini Notebook grounding and citations",
        "Gemini Notebook use case",
        "Gemini in a Workspace app scenario",
        "Gemini for Google Cloud for an operations team",
        "What Gemini Enterprise connects to",
        "Permission-aware results in Gemini Enterprise",
        "Custom agents in Gemini Enterprise",
        "Choosing between the Gemini app, Workspace and Gemini Enterprise",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Gen AI for the customer experience",
    "lessons": [
        R("gcp-ai.02", "Agent Search: connecting enterprise data to agents", exam=["D2", "D3"]),
        L("Search for customers: Agent Search on your website and Google Search", 5,
          "Explain how Google Cloud's external search offerings improve the customer experience and when to use each.",
          ["Agent Search (formerly Vertex AI Search) on your website or app: search and recommendations over your own catalogue, help centre and documents, with gen AI answers and citations",
           "use cases: retail product search and recommendations, media content discovery, a self-service help centre",
           "Google Search: customers already find you there; Grounding with Google Search lets your own AI answers draw on fresh public information",
           "business value: higher conversion, fewer support contacts and answers that stay current as content changes",
           "choosing: your own content for your customers means Agent Search; fresh public facts means grounding with Google Search"],
          "a shopper typing a natural-language query on a retail site, receiving product results and a short cited answer.", ["D2"]),
        L("The Customer Engagement Suite: conversational agents, Agent Assist, insights and CCaaS", 7,
          "Match the parts of Google Cloud's Customer Engagement Suite to customer-service goals and explain their business value.",
          ["Conversational Agents (built in CX Agent Studio): virtual agents for chat and voice that answer and complete tasks for customers 24/7, combining generative answers with fixed steps where needed",
           "Agent Assist: helps live human agents during a conversation with suggested answers, knowledge, live summaries and transcripts",
           "Conversational Insights (Customer Experience Insights): analyses all customer conversations for topics, sentiment and trends",
           "Google Cloud Contact Center as a Service (CCaaS): a cloud-native contact centre that ties the parts together across channels",
           "the study guide groups these as Gemini Enterprise for Customer Experience",
           "business value: shorter wait times, faster resolution, lower cost per contact and better agent experience; measure with containment rate, average handle time and customer satisfaction"],
          "a customer journey: a virtual agent answers first, hands over to a human agent with Agent Assist suggestions, and every conversation flows into an insights dashboard.", ["D2"]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "What Agent Search does with company content",
        "Permission-aware search results",
        "External search on a retail site",
        "Agent Search vs Grounding with Google Search",
        "Conversational Agents for 24/7 self-service",
        "Agent Assist for live agents",
        "Conversational Insights for trends",
        "What CCaaS is",
        "Metrics for a contact centre AI project",
        "Choosing the right part of the suite from a scenario",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Building with AI on Google Cloud: Agent Platform and agents",
    "lessons": [
        N("gcp-ai.07", "Gemini Enterprise Agent Platform: Model Garden, Agent Studio, AutoML and MLOps", 6,
          "Describe Gemini Enterprise Agent Platform and what Model Garden, Agent Studio, Agent Platform AutoML and its MLOps tools are for.",
          ["Gemini Enterprise Agent Platform (formerly Vertex AI) is Google Cloud's unified platform to build, deploy, govern and optimise ML models, gen AI apps and agents",
           "Model Garden: a catalogue of Google models (Gemini, Gemma, Imagen, Veo), partner models and open models to try, tune and deploy",
           "Agent Studio (formerly Vertex AI Studio): design and test prompts and agents in the console, then deploy them",
           "Agent Platform AutoML: train custom models on your own data with little or no code; custom training for full control",
           "MLOps: Model Registry, Model Monitoring, Feature Store, Pipelines and evaluation to manage models over time",
           "business value: one governed platform from experiment to production, with enterprise security"],
          "the Agent Platform console as a hub: Model Garden shelf, Agent Studio canvas, an AutoML training run and an MLOps dashboard around it.", ["D2"]),
        L("Google AI Studio or Agent Studio: prototype fast, then run in production", 5,
          "Decide when to use Google AI Studio and when to use Agent Studio on Agent Platform.",
          ["Google AI Studio (aistudio.google.com): a free, browser-based place to try Gemini models and prompts quickly with a Google account and get an API key and code",
           "Agent Studio (in the Google Cloud console, part of Agent Platform): build and deploy production-ready gen AI apps and agents at scale",
           "what Agent Studio adds: Google Cloud IAM, enterprise data protection, data residency, quotas and service level agreements, integration with your cloud data and monitoring",
           "a common path: prototype an idea in AI Studio, then move it to Agent Studio and Agent Platform for production",
           "exam clue words: 'quick prototype, individual developer, free' points to AI Studio; 'enterprise, governance, scale, production' points to Agent Studio"],
          "a split screen: AI Studio with a single prompt on the left, Agent Studio on the right with IAM, monitoring and a production badge; an arrow from left to right.", ["D2"]),
        R("gcp-ai.01", "The Google Cloud agent stack: from Gemini Enterprise to the Agent Development Kit", exam=["D2"]),
        R("core-ai.09", "Agents and tool calling", exam=["D2"]),
        L("How agents work: the reasoning loop, tools and the three types of agent", 6,
          "Explain an agent's reasoning loop and its tools (extensions, functions, data stores and plugins), and tell deterministic, generative and hybrid agents apart.",
          ["an agent is an application that tries to achieve a goal by observing, reasoning and acting with the tools it has",
           "components: the model (the brain), the reasoning loop (observe, interpret, plan, act, repeat) and tools",
           "tools: extensions connect to external APIs; functions define actions the model asks your code to run; data stores give access to information for grounding; plugins add new skills and integrations",
           "Google Cloud services agents use as tools: Cloud Storage, databases, Cloud Run and Cloud Run functions, Agent Platform and the pre-built AI APIs",
           "deterministic agents follow predefined paths; generative agents are defined in natural language with an LLM; hybrid agents combine both for control and flexibility",
           "business view: agents automate multi-step work, but need clear goals, limited permissions and human checks for risky actions"],
          "a loop of observe, reason, act around a model, with tool icons (an API, a function, a data store, a plugin) plugging into the act step.", ["D2"]),
        N("gcp-ai.08", "Google's pre-built AI APIs: speech, translation, documents, vision, video and language", 6,
          "Match Google Cloud's pre-built AI APIs to business tasks and explain when a pre-built API beats a foundation model.",
          ["Speech-to-Text (transcribe audio and video) and Text-to-Speech (natural voices for apps and IVR)",
           "Translation API (text, documents, websites) and Document Translation (keeps the original layout)",
           "Document AI: extract fields from invoices, receipts, forms and IDs, classify and summarise documents",
           "Cloud Vision API (labels, text, objects, landmarks, content moderation in images) and Video Intelligence API (search and analyse video content)",
           "Natural Language API: sentiment, entities and content classification in text",
           "pre-built APIs are ready to call, predictable and priced per use; find them in the Google Cloud API Library; agents can use them as tools"],
          "a grid of API tiles, each with an input (audio, text, document, image, video) turning into a structured output.", ["D2"]),
    ],
    "labs": [
        LAB("Lab: Look around Agent Platform in a Google Cloud trial project", 2, 30,
            ["In the Google Cloud console, create a project for this course (or use a new trial project) and set a budget of a small amount with alerts at 50%, 90% and 100%.",
             "Open Agent Platform from the console search and enable the API when asked.",
             "In Model Garden, find Gemini, Gemma, Imagen and Veo and note one use case and the deployment options for each.",
             "In Agent Studio, send a prompt to a Gemini model (for example summarising a public press release) and compare it with what you saw in AI Studio.",
             "Open the API Library and find three of the pre-built AI APIs; note what each would do for a business you know."],
            "Your project has a budget with three alerts, your notes list four models from Model Garden, an Agent Studio prompt answered, and three APIs are matched to business tasks.",
            "Shut down the project (IAM and Admin > Settings > Shut down) if you made it only for this lab, or keep it with the budget for later practice. A few prompts cost a few cents at most.",
            where=CLOUD, env="console", ui="95%"),
    ],
    "quiz": {"focus": [
        "What Agent Platform is (formerly Vertex AI)",
        "What Model Garden offers",
        "AutoML for a team without ML engineers",
        "AI Studio vs Agent Studio from a scenario",
        "The agent reasoning loop",
        "Extensions vs functions vs data stores",
        "Deterministic vs generative vs hybrid agents",
        "Document AI for invoices",
        "Speech-to-Text and Translation in a scenario",
        "Pre-built API vs foundation model",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Model limitations and prompt engineering",
    "lessons": [
        L("The limits of foundation models: data dependency, knowledge cutoff, bias, hallucinations and edge cases", 6,
          "Identify the common limitations of foundation models in a scenario and name the practice that addresses each.",
          ["data dependency: a model is only as good as its training data and the data you give it",
           "knowledge cutoff: a model knows nothing after its training date unless you ground it",
           "bias and fairness: patterns in training data can be amplified into unfair outputs",
           "hallucinations: confident, plausible and wrong answers",
           "edge cases: rare or unusual inputs that expose weaknesses",
           "Google-recommended fixes: grounding and RAG, prompt engineering, fine-tuning, and human in the loop (HITL)"],
          "five limitation cards each paired with its fix card, matched by lines.", ["D3"]),
        R("core-ai.05", "Hallucinations and how to catch them", exam=["D3"]),
        R("core-ai.06", "Prompt basics: the four-part prompt", exam=["D3"]),
        L("Prompting techniques: zero-shot, one-shot, few-shot, role prompting and prompt chaining", 6,
          "Choose zero-shot, one-shot, few-shot, role prompting or prompt chaining for a task and explain why it works.",
          ["prompt engineering: designing and refining inputs so an LLM gives useful, consistent output; it is the cheapest way to improve results",
           "zero-shot: the task with no examples; one-shot: one example; few-shot: several examples that show the format and style",
           "role prompting: give the model a persona (for example 'You are a compliance reviewer') to set tone, focus and expertise",
           "prompt chaining: break a task into steps and feed each answer into the next prompt, or build up context across a conversation",
           "reuse: save good prompts as templates, Gems or saved info",
           "exam clue words: 'consistent format' points to few-shot; 'multi-step task' points to chaining; 'specific tone or expertise' points to role prompting"],
          "the same task prompted four ways (zero-shot, few-shot with two examples, with a role, and as a three-step chain), each with its output getting closer to the target.", ["D3"]),
        L("Advanced prompting: chain-of-thought, ReAct and metaprompting", 5,
          "Explain chain-of-thought, ReAct and metaprompting and when each improves results.",
          ["chain-of-thought (CoT): ask for, or show examples of, step-by-step reasoning before the answer; helps with maths, logic and multi-step decisions",
           "ReAct (reason and act): the model alternates reasoning with actions such as searching or calling a tool, then uses what it observes; the pattern behind agents",
           "metaprompting: using a prompt to make the model write, improve or critique other prompts",
           "many current models reason internally before answering; clear instructions still matter",
           "limits: longer outputs cost more and take longer; check reasoning, don't trust it blindly"],
          "a question solved three ways: a direct wrong answer, a chain-of-thought answer with steps, and a ReAct loop of think, search, observe, answer.", ["D3"]),
    ],
    "labs": [
        LAB("Lab: Try prompting techniques in Google AI Studio", 5, 25,
            ["In Google AI Studio, ask a zero-shot prompt that classifies five made-up customer reviews as positive, negative or mixed.",
             "Rewrite it as a few-shot prompt with two labeled examples and a required output format; compare the consistency.",
             "Add a role ('You are a customer insights analyst') and ask for one recommendation; note the change in tone.",
             "Chain two prompts: first extract the complaints, then ask for an action plan from that list.",
             "Ask a short multi-step pricing question with and without 'think step by step' and compare the answers; record which technique helped most for each task."],
            "You have zero-shot and few-shot classifications, a role-based recommendation, a two-step chain and a chain-of-thought comparison, with notes on what worked.",
            "Nothing to delete. Delete the saved prompts from your Google Drive if you don't want them.",
            where=STUDIO),
    ],
    "quiz": {"focus": [
        "Knowledge cutoff in a scenario",
        "Data dependency",
        "Edge cases",
        "Matching a limitation to its fix",
        "Spotting a hallucination",
        "Zero-shot vs few-shot",
        "Role prompting",
        "Prompt chaining",
        "Chain-of-thought for a reasoning task",
        "ReAct and tool use",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Grounding, RAG, model settings and keeping models healthy",
    "lessons": [
        L("Grounding: first-party, third-party and world data", 5,
          "Explain grounding and tell grounding with first-party enterprise data, third-party data and world data apart.",
          ["grounding connects a model's output to verifiable sources so answers are accurate, current and cited",
           "first-party enterprise data: your own documents, databases and systems (policies, product data, tickets)",
           "third-party data: licensed or partner data sources you bring in (market data, industry databases)",
           "world data: public, current information on the web, for example through Grounding with Google Search",
           "choosing: company-specific questions need first-party data; current public events need world data; specialist facts may need third-party data"],
          "three source buckets (company, partner, web) feeding a model, each with a sample question it answers.", ["D3"]),
        R("core-ai.08", "RAG: answering from your own documents", exam=["D3"]),
        L("Google Cloud's grounding offerings: Agent Search, RAG APIs and Grounding with Google Search", 6,
          "Choose between pre-built RAG with Agent Search, the RAG APIs and Grounding with Google Search for a business scenario.",
          ["RAG step by step: retrieval, augmentation (adding what was found to the prompt), generation, and optional iteration",
           "pre-built RAG with Agent Search: a managed, out-of-the-box search and answer system over your data, with citations and permissions, fastest to value",
           "RAG APIs (RAG Engine, Vector Search, embeddings, ranking and grounded generation on Agent Platform): building blocks for developers who need control over each step",
           "Grounding with Google Search: answers based on fresh public web information, with source links",
           "how RAG changes output: more accurate, current and specific answers with sources, but only as good as the retrieved content"],
          "a decision tree: 'your own data?' leads to Agent Search (out of the box) or RAG APIs (custom); 'public, current facts?' leads to Grounding with Google Search.", ["D3", "D2"]),
        L("Sampling parameters: tokens, temperature, top-p, safety settings and output length", 6,
          "Explain how token count, temperature, top-p, safety settings and output length change a model's behaviour, and choose settings for a use case.",
          ["token count: what you pay for and what fills the context window, input and output",
           "temperature: low gives focused, repeatable answers (extraction, classification, policy answers); high gives varied, creative output (slogans, ideas)",
           "top-p (nucleus sampling): limits choices to the most likely tokens whose probabilities add up to p; lower is more focused",
           "safety settings: thresholds for blocking harmful content categories",
           "output length (maximum output tokens): caps length and cost; too low cuts answers off",
           "change one setting at a time and test; some newer reasoning models handle some settings differently, so check the model's documentation"],
          "two dials (temperature, top-p) turning from low to high with sample outputs changing from identical to varied, then a safety slider and an output-length ruler.", ["D3"]),
        R("core-ai.11", "Prompting vs RAG vs fine-tuning", exam=["D3"]),
        L("Human in the loop and keeping models healthy: monitoring, versions and drift", 6,
          "Describe when to keep a human in the loop and the Google-recommended practices for monitoring and evaluating gen AI models over time.",
          ["human in the loop (HITL): people review, correct or approve AI output; essential for sensitive areas (healthcare, finance, legal), high-risk decisions and content moderation",
           "pre-generation review (check before outputs reach users) and post-generation review (feedback after deployment to improve)",
           "monitoring practices: key performance indicators, performance tracking, drift monitoring (Model Monitoring) and evaluation on a test set",
           "versioning (Model Registry) and automatic model upgrades: pin versions for stability, plan upgrades, retest before switching",
           "security patches and updates; Agent Platform Feature Store keeps the features models use consistent",
           "who owns it: every AI system needs an owner who watches the metrics and acts"],
          "a production dashboard with KPIs and a drift line crossing a threshold, then a human reviewer approving a flagged output.", ["D3"]),
    ],
    "labs": [
        LAB("Lab: Grounding and temperature in Google AI Studio", 4, 20,
            ["In Google AI Studio, ask about a recent public event or a current fact without grounding and note the answer and any date it gives.",
             "Turn on Grounding with Google Search in the run settings, ask again and open the sources shown.",
             "Set temperature low and ask three times for a one-line product slogan; then set it high and ask three times; compare the variety.",
             "Lower the maximum output length and see the answer get cut off; set it back.",
             "Write which settings you would use for a policy answer bot and for a marketing brainstorm, and why."],
            "You have an ungrounded and a grounded answer with sources, two sets of slogans at different temperatures and your recommended settings for two use cases.",
            "Nothing to delete. Turn grounding off again if you don't want it on by default.",
            where=STUDIO),
    ],
    "quiz": {"focus": [
        "What grounding means",
        "First-party vs world data",
        "RAG steps in order",
        "Agent Search vs RAG APIs",
        "Grounding with Google Search use case",
        "Low temperature use case",
        "Top-p",
        "Output length cut-off",
        "Prompting vs RAG vs fine-tuning choice",
        "When a human must stay in the loop",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Business strategy: choosing, adopting and measuring gen AI",
    "lessons": [
        L("Choosing the right gen AI solution: needs, constraints and resources", 6,
          "Choose a gen AI solution for a business need by weighing business requirements, technical constraints and resources.",
          ["types of gen AI solution: text generation, image generation, code generation, and personalised experiences",
           "needs: scale (how many users), customisation (how specialised), user interaction (chat, voice, embedded), privacy (how sensitive the data), latency (how fast), connectivity (online, offline, edge)",
           "resources: people (AI skills available), money (budget), time (deadline)",
           "build, buy or blend: use a ready product (Gemini app, Workspace, Gemini Enterprise), configure a managed service (Agent Search, conversational agents), or build on Agent Platform",
           "start with the business problem and the metric, not the model"],
          "a decision path from a business problem through needs and resources to three outcomes: buy, configure or build, with Google products at each.", ["D4"]),
        L("Bringing gen AI into an organisation: strategy, people and change", 6,
          "Describe the steps to integrate gen AI into an organisation, combining top-down and bottom-up approaches.",
          ["top-down: leaders set the vision, priorities, guardrails and funding; bottom-up: employees find practical uses and give feedback; you need both",
           "strategic focus: a few use cases with clear business value, not dozens of pilots",
           "exploration: safe sandboxes and experimentation to discover what works",
           "resourcing: invest in data strategy, reuse existing tools, and build skills through training",
           "responsible AI from the start: policies, review boards and secure configuration",
           "change management: communicate why, train people, involve users early, celebrate wins, and continuously improve from feedback"],
          "two arrows meeting in the middle: leadership vision coming down, employee ideas coming up, with six strategy blocks between them.", ["D4"]),
        L("Measuring the impact of gen AI: KPIs, ROI and business value", 6,
          "Choose metrics that show the impact of a gen AI initiative and build a simple ROI case.",
          ["define success before you start: a baseline, a target and an owner for each metric",
           "efficiency metrics: time saved per task, cost per contact, throughput",
           "quality metrics: accuracy, resolution rate, error rate, customer satisfaction (CSAT)",
           "growth metrics: conversion, revenue per customer, time to market",
           "adoption metrics: active users, tasks completed with AI, employee satisfaction",
           "ROI = (value gained minus cost) divided by cost; include licences, usage, people and change costs; review at regular checkpoints and stop what doesn't work"],
          "a before-and-after dashboard for a support assistant: handle time down, CSAT up, cost per contact down, with an ROI calculation underneath.", ["D4"]),
    ],
    "labs": [
        LAB("Lab: Write a one-page gen AI business case", 3, 30,
            ["Start from your data readiness document (or the guide's example use case) and state the business problem in two sentences with today's baseline numbers.",
             "Describe the solution: which Google Cloud offering you would use (buy, configure or build) and why, against the needs and resources checklist.",
             "Choose four metrics (efficiency, quality, growth or adoption) with baseline, target and owner.",
             "Estimate a simple first-year ROI with stated assumptions for costs and value.",
             "Add a rollout plan: pilot group, training, feedback loop and a go or stop checkpoint; ask the Gemini app to critique the page as a sceptical finance director and improve one weak point."],
            "Your one-page business case has a problem with a baseline, a justified solution choice, four metrics with targets and owners, an ROI estimate and a rollout plan.",
            "Nothing to delete. Keep the page: the responsible AI lab adds a risk register to it.",
            where=DOCS, env="documents"),
    ],
    "quiz": {"focus": [
        "Matching a need (latency, privacy, scale) to a solution",
        "People, money and time constraints",
        "Buy vs configure vs build",
        "Top-down vs bottom-up",
        "Strategic focus over many pilots",
        "Change management step",
        "Setting a baseline",
        "Efficiency vs quality metrics",
        "Computing ROI",
        "When to stop a pilot",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Secure AI",
    "lessons": [
        N("gcp-ai.09", "Google's Secure AI Framework (SAIF) and security across the ML lifecycle", 6,
          "Explain why AI systems need their own security, the purpose of Google's Secure AI Framework (SAIF) and its six core elements.",
          ["secure AI: protecting AI systems and their data from attacks and misuse at every stage: data, training, deployment and use",
           "AI-specific threats: data poisoning, model theft, prompt injection, sensitive data disclosure and misuse of outputs",
           "SAIF: Google's conceptual framework for securing AI systems, shared with the industry",
           "the six elements: expand strong security foundations to AI, extend detection and response to AI, automate defences, harmonise platform-level controls, adapt controls with faster feedback loops, contextualise AI risks in business processes",
           "business value: a common language for security, risk and AI teams, and a checklist for reviewing AI projects"],
          "the ML lifecycle as a pipeline with threat icons at each stage, then six SAIF tiles covering the pipeline.", ["D4"]),
        R("core-ai-risk.02", "Prompt injection explained", exam=["D4"]),
        L("Google Cloud security tools for AI: IAM, Security Command Center, Model Armor and monitoring", 6,
          "Recognise the Google Cloud security tools that protect AI systems and what each is for.",
          ["secure-by-design infrastructure: Google's custom hardware, encryption by default and a hardened global network",
           "Identity and Access Management (IAM): who and what (people, services, agents) can use which models, data and tools, with least privilege",
           "Security Command Center: a central view of security posture, vulnerabilities and threats, including AI workloads",
           "Model Armor: screens prompts and responses for prompt injection, jailbreaks, sensitive data and harmful content",
           "workload monitoring tools: Cloud Logging, Cloud Monitoring and audit logs to see what AI systems do",
           "Sensitive Data Protection to find and de-identify sensitive data before it reaches a model"],
          "an AI application in the centre surrounded by security tools as layers: IAM at the door, Model Armor at the prompt, Security Command Center watching, logs recording.", ["D4"]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "What secure AI means",
        "Data poisoning",
        "Purpose of SAIF",
        "A SAIF element in a scenario",
        "Prompt injection",
        "Least privilege with IAM",
        "Security Command Center's role",
        "Model Armor's role",
        "Audit logs and monitoring",
        "Protecting sensitive data before it reaches a model",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Responsible AI in business",
    "lessons": [
        L("Responsible AI and Google's AI Principles: transparency and accountability", 6,
          "Explain why responsible AI matters to a business, summarise Google's AI Principles and describe transparency and accountability in practice.",
          ["responsible AI: AI that is safe, fair, private, transparent and accountable, considered across the whole lifecycle, from data to monitoring",
           "why it matters: trust, regulation, brand reputation and avoiding harm to people",
           "Google's AI Principles (revised 2025): bold innovation, responsible development and deployment, and collaborative progress",
           "transparency: tell people when they are dealing with AI, document data and models (for example model cards), explain limits",
           "accountability: named owners, review processes, the ability to audit and to correct mistakes",
           "governance in practice: an AI policy, a review board for high-risk use cases and a register of AI systems"],
          "a lifecycle ring with responsible AI checkpoints at each stage, and the three principles as pillars.", ["D4"]),
        R("core-ai-risk.01", "Privacy, bias and copyright: what not to share", exam=["D4"]),
        L("Privacy in practice: anonymisation, pseudonymisation and data governance", 5,
          "Describe the privacy risks of gen AI and how anonymisation, pseudonymisation and governance reduce them.",
          ["privacy risks: personal data in prompts and training data, outputs that reveal personal data, data kept longer than needed",
           "anonymisation: removing or changing data so a person can no longer be identified; it can't be reversed",
           "pseudonymisation: replacing identifiers with tokens or codes that can be linked back with a separate key; still personal data in law",
           "tools: Sensitive Data Protection can find and de-identify data (masking, tokenisation, generalisation)",
           "governance: data minimisation, access controls, retention limits and consent; follow local law (for example India's DPDP Act or the GDPR)"],
          "a customer record passing through two machines: one producing an anonymised record that can't be traced back, the other a pseudonymised record with a locked key box beside it.", ["D4"]),
        L("Bias, fairness and explainability in AI systems", 6,
          "Explain how data quality leads to bias, how to assess fairness and why explainability matters for trust and accountability.",
          ["bias enters through unrepresentative or historical data, labels, and how a system is used",
           "fairness: similar people should get similar outcomes; test outputs across groups and look for gaps",
           "data quality implications: incomplete or skewed data produces skewed results; fix the data, not only the output",
           "explainability: being able to say why a model produced an output (feature attributions, citations, examples); explainability tools on Agent Platform",
           "high-impact decisions such as lending, hiring and healthcare need explainability, human review and documentation",
           "a fairness review: define groups, metrics and acceptable gaps before launch, then monitor"],
          "a hiring model's outcomes shown as bars for two groups with a gap, then the same chart after rebalancing the data, with an explanation panel beside a single decision.", ["D4"]),
    ],
    "labs": [
        LAB("Lab: Add a responsible AI and security risk register to your business case", 4, 30,
            ["Open your business case and add a risk register table with columns: risk, area (privacy, bias, security, transparency, reliability), likelihood, impact, mitigation, owner.",
             "List at least six risks for your use case, including one privacy risk, one bias or fairness risk, one prompt injection or misuse risk and one hallucination risk.",
             "For each, choose a mitigation from the course (for example grounding, human review, de-identification, IAM least privilege, Model Armor, monitoring) and name an owner.",
             "Write a three-line transparency notice telling users they are dealing with AI and how to reach a person.",
             "Ask the Gemini app to act as a risk reviewer and find one risk you missed; add it."],
            "Your business case has a risk register of at least seven risks with mitigations and owners, and a transparency notice.",
            "Nothing to delete. Keep the business case as a portfolio piece.",
            where=DOCS, env="documents"),
    ],
    "quiz": {"focus": [
        "Why responsible AI matters to a business",
        "Google's AI Principles",
        "Transparency in practice",
        "Accountability in practice",
        "Anonymisation vs pseudonymisation",
        "A privacy risk in a gen AI app",
        "How data quality causes bias",
        "Assessing fairness",
        "Why explainability matters for high-impact decisions",
        "Copyright and sensitive data in prompts",
    ]},
})

# ------------------------------------------------------------------------------------------------ 14
S.append({
    "title": "Final review and exam readiness",
    "lessons": [
        L("Final review: gen AI fundamentals and Google Cloud's offerings (Domains 1 and 2)", 7,
          "Recall the key facts of Domains 1 and 2 and avoid the traps exam questions set there.",
          ["Domain 1 in one page: AI, ML, gen AI and foundation models; ML approaches; data types and quality; the ML lifecycle tools; the five layers; Gemini, Gemma, Imagen, Veo; model choice criteria",
           "Domain 2 in one page: AI-first, open and enterprise-ready; AI Hypercomputer and TPUs; the Gemini app, Gems, Gemini Notebook, Workspace and Gemini Enterprise; Agent Search and the Customer Engagement Suite; Agent Platform, Model Garden, AutoML; AI Studio vs Agent Studio; agent tools and pre-built APIs",
           "common traps: old and new product names, AI Studio vs Agent Studio, Agent Search vs Grounding with Google Search, Gemma vs Gemini",
           "how to read 'best' and 'most cost-effective' in a scenario"],
          "two one-page summary boards, Domain 1 and Domain 2, filling in, then a 'traps' list with crossed-out wrong choices.", ["D1", "D2"]),
        L("Final review: improving output and business strategy (Domains 3 and 4)", 7,
          "Recall the key facts of Domains 3 and 4 and apply them to scenario questions.",
          ["Domain 3 in one page: limitations and their fixes; prompting techniques; CoT and ReAct; grounding types; Agent Search, RAG APIs and Grounding with Google Search; sampling parameters; HITL and monitoring",
           "Domain 4 in one page: choosing a solution by needs and resources; top-down and bottom-up adoption; measuring impact; SAIF and security tools; responsible AI, privacy, fairness, explainability and accountability",
           "common traps: fine-tuning when grounding is enough; high temperature for factual tasks; measuring without a baseline; anonymised vs pseudonymised",
           "the leader's lens: the right answer usually ties to business value, responsibility and the least complex solution that meets the need"],
          "two one-page summary boards, Domain 3 and Domain 4, then three sample scenarios answered with the leader's lens.", ["D3", "D4"]),
        R("core-exam.04", "Answering scenario questions: keywords and elimination"),
        R("core-exam.06", "Using mock tests well: review, gap list and retake"),
        R("core-exam.07", "Exam day: online proctoring checklist and time management"),
        R("core-exam.08", "After you pass: badge, LinkedIn, resume and renewals"),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Mixed Domain 1 scenario",
        "Mixed Domain 2 product choice",
        "AI Studio vs Agent Studio",
        "Gemini Notebook vs Gemini Enterprise",
        "Grounding vs fine-tuning",
        "Sampling settings for a factual task",
        "Choosing a solution under a tight budget",
        "Measuring impact",
        "SAIF or a security tool",
        "Responsible AI scenario",
    ]},
})

OUTLINE = {
    "slug": SLUG,
    "title": "Google Cloud Generative AI Leader Exam Prep",
    "subtitle": "Gen AI fundamentals, Gemini and Google Cloud's gen AI offerings, better model output, and a strategy for responsible adoption, for the Generative AI Leader exam",
    "level": "beginner",
    "project": "A study notebook and a gen AI business case for a use case the learner chooses: data readiness, a solution "
               "choice on Google Cloud, metrics and ROI, and a responsible AI and security risk register, plus hands-on "
               "practice in the Gemini app, Gemini Notebook, Google AI Studio and one Google Cloud trial project",
    "prerequisites": ["ai-for-beginners"],
    "exam": {"code": "Generative AI Leader", "domains": [
        {"tag": "D1", "name": "Fundamentals of gen AI", "weight": "~30%"},
        {"tag": "D2", "name": "Google Cloud's gen AI offerings", "weight": "~35%"},
        {"tag": "D3", "name": "Techniques to improve gen AI model output", "weight": "~20%"},
        {"tag": "D4", "name": "Business strategies for a successful gen AI solution", "weight": "~15%"},
    ]},
    "page": {
        "description": (
            "<p>Prepare for the <strong>Google Cloud Certified Generative AI Leader</strong> exam, the certification for "
            "leaders, managers and professionals in any role who guide generative AI at work. No coding is needed. Short "
            "video lessons explain gen AI in plain English: foundation models, data and the ML lifecycle, Google's "
            "models (Gemini, Gemma, Imagen and Veo) and the 2026 product line-up: the Gemini app and Gems, Gemini "
            "Notebook, Gemini in Workspace, Gemini Enterprise, Agent Search, the Customer Engagement Suite and Gemini "
            "Enterprise Agent Platform.</p>"
            "<p>You then learn how to get better output (prompting, grounding, RAG and model settings) and how to lead "
            "adoption: choosing a solution, measuring impact, Google's Secure AI Framework and responsible AI. Every "
            "section follows the official exam guide, with lessons tagged by domain, a 10-question quiz with explained "
            "answers and short hands-on labs in free tools. You finish with a gen AI business case of your own, a final "
            "review and two full practice exams.</p>"
        ),
        "highlights": [
            "Follows the official exam guide's four domains and weights",
            "Current 2026 product names: Agent Platform, Agent Studio, Agent Search and Gemini Notebook",
            "Short video lessons, each tagged with its exam domain",
            "A 10-question quiz with explained answers after every section",
            "Hands-on labs in the Gemini app, Gemini Notebook and Google AI Studio, free with a Google account",
            "Build a gen AI business case with metrics, ROI and a responsible AI risk register",
        ],
        "who_this_is_for": [
            "Anyone preparing for the Google Cloud Certified Generative AI Leader exam",
            "Managers, product owners, consultants and business leaders guiding gen AI projects",
            "Sales, marketing, HR and operations professionals who want to use gen AI with confidence",
            "Technical professionals who need the business and strategy view of gen AI on Google Cloud",
        ],
        "prerequisites": [
            "No coding or cloud experience needed",
            "A personal Google account for the free labs",
            "Optional: a Google Cloud free trial for one look-around lab (costs cents at most)",
        ],
        "learning_outcomes": [
            "Explain gen AI concepts, ML approaches, data quality and the ML lifecycle in business terms",
            "Choose among Gemini, Gemma, Imagen and Veo and pick a model for a use case",
            "Describe Google Cloud's gen AI offerings: Gemini app, Gemini Notebook, Workspace, Gemini Enterprise, Agent Search and the Customer Engagement Suite",
            "Explain Gemini Enterprise Agent Platform, Model Garden, Agent Studio, AI agents and pre-built AI APIs",
            "Improve model output with prompting techniques, grounding, RAG and sampling settings",
            "Choose a gen AI solution, plan adoption and measure its impact",
            "Apply Google's Secure AI Framework, Google Cloud security tools and responsible AI practices",
        ],
        "seo_title": "Google Cloud Generative AI Leader Exam Prep Course",
        "seo_description": "Prepare for the Google Cloud Generative AI Leader exam: gen AI basics, Gemini, Agent Platform, prompting and grounding, strategy and responsible AI, with quizzes and labs.",
        "tools": ["Gemini", "Gemini Enterprise", "Agent Platform", "Google AI Studio", "Gemini Notebook", "Google Workspace"],
    },
    "sections": S,
    "notes": [
        "Built from the official exam guide and study guide (generator/inputs/exam-guides/google-cloud-generative-ai-leader-exam-prep.md, read 23 Dec 2026). Research notes with sources: generator/inputs/research/google-cloud-generative-ai-leader-exam-prep.md.",
        "Audience: leaders and professionals in any role. No code in lessons or labs; explain every technical term in plain words with a business example. Tie each concept to a business decision.",
        "Use the 2026 names: Gemini Enterprise Agent Platform (Agent Platform; formerly Vertex AI), Agent Studio (formerly Vertex AI Studio), Agent Search (formerly Vertex AI Search), Agent Platform AutoML, Gemini Notebook (formerly NotebookLM), Gemini Enterprise (absorbed Google Agentspace), CX Agent Studio for conversational agents. The exam guide still says 'Gemini Advanced' for the Gemini app's paid tier and 'Customer Engagement Suite': use the guide's terms and say once what they are called now. Mention a former name once where learners meet older material.",
        "Never name a Gemini model version (they change monthly): say a fast, low-cost Gemini model or a larger Gemini model, and 'check Model Garden for current versions'. Exam facts (fee, length, languages) change: tell learners to check the certification page. Pricing and editions (Gemini Enterprise, Workspace, Google AI plans) change: say so.",
        "Labs are free or nearly free: the Gemini app, Gemini Notebook and Google AI Studio with a personal Google account (availability depends on country and age), one look-around lab in a Google Cloud trial project with a budget alert and clean-up, and three document labs that build one business case (data readiness, business case, risk register). Never ask learners to paste confidential or personal data into a personal account: use public or made-up material.",
        "New shared lessons gcp-ai.06 to gcp-ai.10 (Google's foundation models, Agent Platform, pre-built AI APIs, SAIF, AI-optimised infrastructure): write them course-neutral (no 'in this course' or exam-only framing) for later Google courses. Reused as written: core-exam.02, .04, .06, .07, .08, core-ai.01, .02, .03, .05, .06, .08, .09, .11, core-ai-risk.01, .02, gcp-ai.01, .02.",
    ],
    "source": "planned in a Claude session from the official exam guide; content written in Claude sessions (no API)",
}


def main() -> int:
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
