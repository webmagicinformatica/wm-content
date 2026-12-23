# AI-103 (Developing AI Apps and Agents on Azure) research notes

Researched 23 Dec 2026 from official Microsoft pages. Builds on the AI-901 notes
(`azure-ai-fundamentals-ai-901-exam-prep.md`, same day), which cover Foundry resources and projects, endpoints and
auth, the Foundry SDK 2.x and Responses API, guardrails, deployment types, Foundry IQ, Azure Language, Azure Speech,
Voice Live, multimodal input, image generation and Content Understanding, with their sources. Only what AI-103 adds is
here.

## Exam
- Study guide https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103 (updated
  2026-11-30): "Skills measured as of April 16, 2026"; five functional groups 25–30 / 30–35 / 10–15 / 10–15 / 10–15;
  pass 700; GA features mostly, commonly used preview features possible. Transcribed in `exam-guides/`.
- Certification page https://learn.microsoft.com/en-us/credentials/certifications/azure-ai-apps-and-agents-developer-associate/
  (updated 2026-12-15): Microsoft Certified: Azure AI Apps and Agents Developer Associate; intermediate; 100 minutes;
  proctored, may have interactive components; 10 languages; price by country; retake after 24 hours; renew yearly for
  free. Course AI-103T00 "Develop AI apps and agents on Azure" (4 days).
- AI-102 (Azure AI Engineer Associate) retired 30 June 2026 (AI-102 study guide notice; Pearson VUE Microsoft updates
  page maps it to AI-103).

## Changes to teach (2026)
- **Foundry Agent Service** (overview, updated 2026-12-18): agent types are prompt agents, voice-based prompt agents
  (Voice Live, GA) and hosted agents (your code as a container or .zip: Microsoft Agent Framework, LangGraph, OpenAI
  Agents SDK, Claude Agent SDK or custom; dedicated Entra identity, managed endpoint, autoscale). The Responses API
  called directly from your code is an "ephemeral agent". **Toolboxes** group tools (web search, file search, code
  interpreter, MCP servers, OpenAPI) behind one managed MCP endpoint, versioned; function calling runs in your code
  and can't go in a toolbox. MCP auth: key, Entra (agent or project managed identity), OAuth identity passthrough (OBO),
  unauthenticated. Publishing: versions, stable endpoints, Microsoft Teams, Microsoft 365 Copilot, Entra Agent
  Registry; A2A v1.0 GA. Private networking for prompt agents; hosted agents support BYO VNet. BYO resources: storage,
  Foundry IQ (Azure AI Search), Azure Cosmos DB for conversation state. Agent optimizer (preview).
- **Foundry workflows retired 1 Dec 2026** (workflow concept page): the visual designer and in-portal execution are no
  longer supported; build new multi-agent orchestration with **Microsoft Agent Framework** (sequential, concurrent,
  group chat, handoff, human in the loop; declarative YAML or code) and deploy as a hosted agent; or Azure Logic Apps
  for a visual designer; or A2A for simple hand-offs. Teach the patterns, not the retired designer.
- **Memory (preview)** (what-is-memory, updated 2026-12-16): managed long-term memory in memory stores; types user
  profile, chat summary and procedural memory; use the **memory search tool** on a prompt agent (scope `{{$userId}}`)
  or the Memory Store APIs; item-level CRUD, default TTL; needs Azure OpenAI chat and embedding deployments; no VNet;
  short-term memory is the conversation. Use Foundry IQ for curated organisational knowledge, file search for
  user-provided files.
- **Observability** (observability concept page, updated 2026-12-16): evaluation (built-in evaluators: quality
  coherence/fluency, RAG groundedness/relevance, safety hate-unfairness/violence/protected material, agent tool call
  accuracy/task completion; custom evaluators), monitoring (Application Insights dashboards: tokens, latency, errors,
  quality; continuous evaluation of sampled production traffic; scheduled evaluation for drift; scheduled red teaming;
  Azure Monitor alerts), tracing (OpenTelemetry, Application Insights; LangChain, LangGraph, OpenAI Agents SDK, Agent
  Framework). AI red teaming agent uses PyRIT. Playground evaluations are on by default and billed.
- **Content Understanding** (overview, updated 2026-12-14): part of the Foundry resource; GA API `2025-11-01`; preview
  `2026-06-01-preview` adds **agentic mode** for complex multi-step reasoning over document evidence (the earlier preview
  called this "pro mode", the name the exam guide uses), in-page segmentation, signature detection. Analyzer =
  content extraction + segmentation (`enableSegment`) + fields (extract/classify/generate) + confidence and grounding
  (`estimateFieldSourceAndConfidence`) + your own model deployments; Markdown or JSON output; inherits the deployment's
  guardrails (annotate-only possible). Content Understanding Studio complements the Foundry portal.
- **Azure AI Search is now "Foundry IQ (Azure AI Search)"** (search overview, updated 2026-11-17): classic search
  (index, indexer, skillset, data source, vectorizers; full-text, vector, hybrid, multimodal; semantic ranker) and
  agentic retrieval (knowledge bases of knowledge sources, query planning, subqueries, semantic reranking, answer
  synthesis; GA with some preview capabilities). Pricing models Dedicated or Serverless. Push or pull (indexer)
  ingestion; integrated vectorization; document-level permissions (REST `2026-10-01`). Python package
  `azure-search-documents`. Search Index Data Reader for query identities, Search Index Data Contributor to write.
- Renames carried from the AI-901 notes: Foundry User/Owner/Account Owner/Project Manager roles (formerly Azure AI
  User...), guardrails (formerly content filters), Assistants API and `azure-ai-inference` retired 26 Aug 2026,
  `azure-ai-projects` 2.x, OpenAI v1 endpoint with `OpenAI(base_url=...)`.

## Uncertain
1. The exam guide still says "pro-mode Content Understanding pipelines"; current docs name the multi-step mode
   "agentic mode" (preview). Teach both names.
2. Serverless pricing details for Foundry IQ (Azure AI Search) were not read; labs use the Free tier (one per
   subscription) and say so.
3. Video editing with Sora 2 (remix of a generated video) is taught from the Azure OpenAI video generation docs as a
   preview capability; exact parameter names change, so lessons show the flow, not every field.
