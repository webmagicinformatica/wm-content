# Microsoft Azure AI Apps and Agents Developer (AI-103): exam guide

Source: Microsoft Learn, "Study guide for Exam AI-103: Developing AI Apps and Agents on Azure"
(learn.microsoft.com/credentials/certifications/resources/study-guides/ai-103, page updated 30 Nov 2026) and the
certification page "Microsoft Certified: Azure AI Apps and Agents Developer Associate"
(learn.microsoft.com/credentials/certifications/azure-ai-apps-and-agents-developer-associate, updated 15 Dec 2026).
Read on 23 Dec 2026. The functional groups, weights and skills below are transcribed from the study guide's
"Skills measured as of April 16, 2026". Exam facts change, so lessons tell learners to check them on the exam page.

**What changed:** AI-103 replaced AI-102 (Microsoft Certified: Azure AI Engineer Associate). AI-102 and its
certification retired on 30 June 2026; AI-103 earns the new **Microsoft Certified: Azure AI Apps and Agents Developer
Associate**. AI-103 is built around **Microsoft Foundry** (formerly Azure AI Foundry): generative AI apps and agents
take about a third of the exam, and planning, operating, securing and governing AI solutions another quarter or more.
Classic single-purpose services are now **Foundry Tools** (formerly Azure AI services), and Azure AI Search is now
**Foundry IQ (Azure AI Search)**. Python is the expected language.

**Exam facts (23 Dec 2026):** associate (intermediate) level; 100 minutes; passing score 700 (scaled, 1 to 1,000);
proctored, may include interactive components; most questions cover generally available (GA) features, some may cover
commonly used Preview features. Languages: English, Chinese (Simplified), Chinese (Traditional), French, German,
Japanese, Korean, Italian, Portuguese (Brazil), Spanish; localized versions are updated about eight weeks after
English, and 30 extra minutes can be requested when the exam isn't in your language. Price depends on the country
where it is taken. Retake after 24 hours (longer for later retakes). A free Practice Assessment is available (AI Skills
Navigator) and an exam sandbox demonstrates the interface. Associate certifications expire after one year and are
renewed free with an online assessment on Microsoft Learn. Instructor-led course: AI-103T00 "Develop AI apps and agents
on Azure" (4 days).

**Audience profile:** an Azure AI engineer who builds, manages and deploys agents and AI solutions that take advantage
of Microsoft Foundry, with experience developing apps in Python and familiarity with the capabilities of general AI,
generative AI and Azure services. Responsibilities: planning and managing Azure AI solutions; implementing generative
AI and agentic solutions; computer vision; text analysis; information extraction. Works with business stakeholders,
solution architects, data scientists, DevOps engineers and cloud security engineers.

**Skills at a glance:**
- Plan and manage an Azure AI solution (25–30%)
- Implement generative AI and agentic solutions (30–35%)
- Implement computer vision solutions (10–15%)
- Implement text analysis solutions (10–15%)
- Implement information extraction solutions (10–15%)

## Domain 1: Plan and manage an Azure AI solution (25–30%)

### 1.1 Choose the appropriate Foundry services for generative AI and agents
- Choose an appropriate model for each task, including large language models (LLMs), small language models, multimodal models, and Foundry Tools
- Choose the appropriate Foundry services for generative tasks, grounding, vector search, agent workflows, or multimodal processing
- Choose an appropriate method for retrieval and indexing
- Choose appropriate memory, tool, and knowledge integration services for agent solutions

### 1.2 Set up AI solutions in Foundry
- Design Azure infrastructure for AI apps and agent-based solutions
- Choose appropriate deployment options
- Configure model and agent deployments
- Integrate Foundry projects with continuous integration and continuous deployment (CI/CD) pipelines

### 1.3 Manage, monitor, and secure AI systems
- Manage quotas, scaling, rate limits, and cost footprints for model and agent workloads
- Monitor model performance, drift, safety events, and grounding quality
- Monitor data ingestion quality, search index health, and relevance performance
- Configure security, including managed identity, private networking, keyless credentials, and role policies

### 1.4 Implement responsible AI across generative AI and agentic systems
- Configure safety filters, guardrails, risk detection, and content moderation
- Apply responsible AI instrumentation, including evaluators, safety evaluations, and explanation tooling
- Implement auditing through trace logging, provenance metadata, and approval workflows
- Govern agent behavior with oversight modes, constraints, and tool-access controls

## Domain 2: Implement generative AI and agentic solutions (30–35%)

### 2.1 Build generative applications by using Foundry
- Deploy and consume LLMs, small models, code models, and multimodal models
- Implement retrieval-augmented generation (RAG) in an application
- Design workflows, tool-augmented flows, and multistep reasoning pipelines
- Evaluate models and apps, including detecting fabrications, relevance, quality, and safety
- Integrate generative workflows into applications by using Foundry SDKs and connectors
- Configure an application to connect to a Foundry project

### 2.2 Build agents by using Foundry
- Define agent roles, goals, conversation-tracking approach, and tool schemas
- Build agents that integrate retrieval, function-calling, and conversation memory
- Integrate agent tools, including APIs, knowledge stores, search, content understanding, and custom functions
- Implement orchestrated multi-agent solutions
- Build autonomous or semiautonomous workflows with safeguards and approval flow controls
- Integrate monitoring into deployed agents, evaluate agent behavior, and perform error analysis

### 2.3 Optimize and operationalize generative AI systems
- Tune generation behavior, such as prompt engineering and adjusting model parameters
- Implement model reflection, chain-of-thought evaluations, and self-critique loops
- Set up observability by implementing tracing, token analytics, safety signals, and latency breakdowns
- Orchestrate multiple models, flows, or hybrid LLM and rules engines

## Domain 3: Implement computer vision solutions (10–15%)

### 3.1 Design and implement image- and video-generation solutions
- Implement a solution that generates images from text prompts and reference media
- Implement a solution that generates videos from text prompts and reference media
- Configure image-editing workflows, including inpainting, mask-based edits, and prompt-driven modifications
- Implement workflows to edit generated videos
- Select and apply appropriate generation and editing controls provided by the platform

### 3.2 Design and implement multimodal understanding workflows
- Build a solution that analyzes visual context by using multimodal models
- Configure apps to produce concise or detailed captions for single or multiple images
- Implement a solution that enables question-answering grounded in visual evidence
- Configure generation of alt-text and extended image descriptions aligned to accessibility guidelines
- Implement visual understanding by configuring Azure Content Understanding in Foundry Tools to extract visual characteristics
- Implement video analysis workflows to process and interpret video segments
- Configure single-task and pro-mode Content Understanding pipelines
- Implement solutions that identify objects, components, or regions within images or video

### 3.3 Implement responsible AI for multimodal content
- Implement filters to classify unsafe or disallowed visual content
- Detect and mitigate indirect prompt injection by using embedded text in images
- Enforce visual policy rules, such as applying watermarks, flagging prohibited symbols, upholding brand usage requirements, and detecting potentially inappropriate content

## Domain 4: Implement text analysis solutions (10–15%)

### 4.1 Apply language model text analysis
- Implement solutions to extract entities, topics, summaries, and structured JSON outputs by using generative prompting and Foundry Tools
- Configure detection of sentiment, tone, safety issues, and sensitive content
- Build solutions that translate text by using Azure Translator in Foundry Tools or LLM-powered translation flows
- Customize language model outputs for domain tasks, such as compliance summarization and domain extraction

### 4.2 Implement speech solutions
- Implement workflows to convert speech to text and text to speech for agentic interactions
- Integrate speech as an agent modality, including custom speech models
- Enable multimodal reasoning from audio inputs
- Translate speech into other languages by using language models and Foundry Tools

## Domain 5: Implement information extraction solutions (10–15%)

### 5.1 Build retrieval and grounding pipelines
- Ingest and index content, such as documents, images, audio, and video
- Configure semantic search, hybrid search, and vector search for grounding
- Implement enrichment by using custom or built-in skills for text, images, and layout
- Configure RAG ingestion flow, including documents and using optical character recognition (OCR)
- Connect retrieval pipelines directly to workflows and agent tools

### 5.2 Extract content from documents
- Extract information by using multimodal pipelines that combine OCR, layout analysis, and field extraction
- Produce clean, grounded representations to use with agents and RAG by using Content Understanding
- Implement analyzers for generating structured or markdown outputs for downstream reasoning by using Content Understanding
