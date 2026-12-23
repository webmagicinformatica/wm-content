# Final review: gen AI fundamentals and Google Cloud's offerings (Domains 1 and 2)

A week before the exam, most people don't need more content. They need the key facts on one page, and they need to know where questions try to catch them. Domain 1 (fundamentals, about 30% of the exam) and Domain 2 (Google Cloud's offerings, about 35%) together make up roughly two-thirds of it, so this page is worth knowing well. Check the exam guide for the current weights.

## Domain 1 on one page: fundamentals of gen AI

- **The nesting**: AI is the broad field; machine learning (ML) learns from data; deep learning uses neural networks; **gen AI** creates new content. A **foundation model** is trained on broad, diverse data and adapts to many tasks. **Multimodal** means text, images, audio and video in one model. **Diffusion** models create images or video from noise.
- **ML approaches**: **supervised** (labelled data, predict a known outcome), **unsupervised** (no labels, find groups and patterns), **reinforcement** (rewards and penalties, trial and error).
- **What gen AI does**: create, summarise, discover, automate.
- **Data**: structured (rows and columns) or unstructured (emails, PDFs, images); labelled or unlabelled. Quality: complete, consistent, relevant. Accessibility: available, affordable, usable format.
- **ML lifecycle and tools**: ingestion (Pub/Sub for streams), preparation (Dataflow, Dataproc), training (AutoML or custom training), deployment, management (Model Registry for versions, Model Monitoring for drift, Pipelines for automation, Feature Store for consistent inputs).
- **The five layers**, bottom up: infrastructure, models, platforms, agents, applications. Higher layers: faster value, less control.
- **Google's models**: **Gemini** (multimodal, long context, reasoning), **Gemma** (open, lightweight, run it yourself), **Imagen** (images from text), **Veo** (video from text or images), **Gemini Nano** (on device).
- **Model choice**: modality, context window, security, availability and reliability, cost, performance, customisation.

## Domain 2 on one page: Google Cloud's offerings

- **Strengths**: **AI-first** (research turned into products), a connected **ecosystem**, an **open** approach (Model Garden, Gemma, open standards), and **enterprise-ready** (responsible, secure, private, reliable, scalable, with control over your data).
- **Infrastructure**: **AI Hypercomputer** combines hardware, software and consumption options; **TPUs** are Google-designed AI accelerators; GPUs are also offered.
- **Everyday work**: the **Gemini app** (the exam's "Gemini Advanced" is its paid tier), **Gems** (saved instructions for repeat tasks), **Gemini Notebook** (answers grounded in your sources, with citations), **Gemini for Google Workspace** (AI inside Gmail, Docs, Sheets, Meet), **Gemini Enterprise** (search and agents across company data, respecting access rights).
- **Customer experience**: **Agent Search** (search over your own content), and the **Customer Engagement Suite**: Conversational Agents, Agent Assist, Conversational Insights and Contact Center as a Service. Google now groups these as Gemini Enterprise for Customer Experience.
- **Building**: **Agent Platform** (one platform to build, deploy and govern), **Model Garden** (choose Google, partner and open models), **Agent Platform AutoML** (custom models with little code), the **RAG APIs**, and custom agents.
- **Agents**: model + reasoning loop + tools; tools are extensions, functions, data stores and plugins.
- **Pre-built APIs**: Speech-to-Text, Text-to-Speech, Translation, Document AI, Cloud Vision, Video Intelligence, Natural Language.

## Common traps

| Trap | How to read it |
|---|---|
| **Old and new names** | Agent Platform was Vertex AI; Agent Studio was Vertex AI Studio; Agent Search was Vertex AI Search; Gemini Notebook was NotebookLM; Gemini Enterprise absorbed Agentspace. Same products, so either name can point to the right answer |
| **AI Studio vs Agent Studio** | **Google AI Studio**: free, quick prototyping with a Google account. **Agent Studio**: production on Google Cloud, with IAM, data protection, quotas and monitoring |
| **Agent Search vs Grounding with Google Search** | **Agent Search**: your own content. **Grounding with Google Search**: fresh public information from the web |
| **Gemma vs Gemini** | **Gemma**: open, run and customise it yourself for control. **Gemini**: Google's managed multimodal family |

## Reading "best" and "most cost-effective"

- **"Best"** usually means the option that meets **every stated requirement** with the **least complexity**. Prefer a ready or managed product over building, unless the scenario needs something only a build can give.
- **"Most cost-effective"** means the **cheapest option that still meets the need**: a fast, lower-cost Gemini model for simple, high-volume tasks; a pre-built API for a well-defined task; buying before building.
- Underline the constraints: "no developers", "this week", "our own documents", "offline", "must stay in our control". Each one rules options out.

## A worked example

"A retailer with no ML team wants customers to search its product catalogue in plain language, quickly and cost-effectively."

- Clues: own content, customers, no ML team, quickly, cost-effective.
- Rule out training a custom model (needs skills and time), Grounding with Google Search (public web, not the catalogue) and self-hosting Gemma (needs skills to run).
- Answer: **Agent Search**.

## Try it

1. Cover this page and write Domain 1 on half a sheet of paper from memory.
2. Do the same for Domain 2.
3. Compare with this page and mark what you missed.
4. Revisit the topics you missed before your exam. Nothing to clean up.

## Exam tips

- Map each clue to one product: "our documents" to Agent Search or Gemini Notebook, "fresh public facts" to Grounding with Google Search.
- "Free prototype" is **Google AI Studio**; "production with governance" is **Agent Studio**.
- "Control, self-host, open" is **Gemma**; "on device, offline" is **Gemini Nano**.
- "Best" means meets every need with the least complexity; "most cost-effective" means the cheapest option that still meets it.

## Key terms

- **Foundation model**: a model trained on broad data that adapts to many tasks.
- **Multimodal**: handles more than one type of data, such as text and images.
- **Least complexity**: the simplest solution that meets all requirements.
