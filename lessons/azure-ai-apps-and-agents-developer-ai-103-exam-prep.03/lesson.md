# Choosing Foundry services for generation, grounding, vector search, agents and multimodal work

A bike shop chain writes down what it wants from AI: product descriptions written in seconds, answers to customer questions from the repair manuals, a search box that understands "my chain slips on hills", an assistant that can check stock and book a repair, and a way to read photos and scanned invoices. That is five requirements, and Microsoft Foundry has a different service for each one. Choosing well starts with one question: **what do you need?**

## Generation: a model deployment

When one prompt and one answer are enough, you don't need an agent. Deploy a model and call it with the **Responses API** (`responses.create`). Writing a product description, summarising a review or classifying a ticket are all single-call generation tasks. It is the simplest, cheapest and fastest option, so start here and add services only when a requirement needs them.

## Grounding: which knowledge, and where it lives

**Grounding** means giving the model facts to answer from, so it doesn't rely only on its training data. The right service depends on where the facts come from:

| Source of facts | Service | Example |
|---|---|---|
| Files a user uploads in the conversation | **File search** | "Summarise the warranty PDF I just attached" |
| Curated organisational content, across several sources | **Foundry IQ knowledge bases** | Repair manuals, policies and product sheets, with citations |
| Public, current facts on the web | **Web search** | "What is the forecast for Saturday's group ride?" |

**Foundry IQ (Azure AI Search)** is the search service behind Foundry's knowledge. A **knowledge base** in Foundry IQ groups several **knowledge sources** and uses **agentic retrieval**: it plans the queries, searches the sources and returns grounded results with citations.

## Vector search: Foundry IQ indexes

When you need search that understands meaning, not just exact words, use a **Foundry IQ index** with **vector** or **hybrid** queries:

- An **embedding deployment**, such as `text-embedding-3-small`, turns each chunk of content into a vector when you index it, and turns the user's query into a vector at search time.
- A **vector query** finds the chunks whose vectors are closest in meaning.
- Design your own index when you want full control of its fields, its chunks and how results are scored.
- A **hybrid query** combines keyword search and vector search in one request, which usually works best for real users who type both exact part numbers and vague descriptions.

## Agent workflows: three options

An agent is a model with instructions, tools and a conversation that can take several steps to finish a task.

- **Foundry Agent Service prompt agents**: you configure the model, instructions and tools in the portal or with the SDK, and write no hosting code. Use them for most single agents.
- **Hosted agents**: your own agent code, packaged as a container image, run and scaled by Foundry. Use them when you need custom logic or a framework of your choice.
- **Microsoft Agent Framework**: the open-source SDK for **multi-agent orchestration**, with workflows such as sequential, concurrent and handoff patterns. You can run the result in Foundry as a hosted agent.

Foundry's visual workflows retired on 1 December 2026. For multi-agent orchestration, use Microsoft Agent Framework; for visual, low-code business flows, Azure Logic Apps can fit.

## Multimodal processing

| Need | Service |
|---|---|
| A photo, screenshot or audio clip inside a prompt | A **multimodal model** |
| Documents, images, audio and video processed at scale into Markdown and fields | **Azure Content Understanding** |
| Speech to text or text to speech | **Azure Speech** |
| A real-time voice conversation with low latency | **Voice Live** |

The difference between the first two rows matters. A multimodal model answers a question about one image in a chat. **Azure Content Understanding** is built to turn thousands of invoices, photos or recordings into clean, structured output for search, RAG and agents.

## Around every service: safety and operations

Whichever services you choose, the same layer wraps them all:

- **Guardrails** filter harmful input and output, and detect prompt attacks.
- **Evaluations** measure quality, groundedness and safety before and after release.
- **Tracing and monitoring** with Application Insights show what each request did, how long it took and how many tokens it used.

## A worked example

The bike shop maps each requirement to a service:

| Requirement | Service |
|---|---|
| Write product descriptions | Model deployment with the Responses API |
| Answer from the repair manuals, with citations | Foundry IQ knowledge base |
| Search that understands "chain slips on hills" | Foundry IQ index with hybrid queries and an embedding deployment |
| Check stock and book a repair | Foundry Agent Service prompt agent with tools |
| Read scanned invoices | Azure Content Understanding |
| Keep it safe and measurable | Guardrails, evaluations and Application Insights |

## Try it

1. Open your project in the Microsoft Foundry portal.
2. Find where model deployments, agents, knowledge and Foundry Tools are listed in the left menu.
3. For each row of the worked example, write down where in the portal you would start.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- "One prompt, one answer" needs only a **model deployment**; don't pick an agent when nothing calls for tools or multiple steps.
- Files the **user uploads** point to **file search**; curated **company** content across sources points to **Foundry IQ**.
- "Vector" or "hybrid" search points to a **Foundry IQ index** plus an **embedding deployment**.
- **Multi-agent** orchestration points to **Microsoft Agent Framework**; Foundry's visual workflows are retired.
- Documents, images, audio or video **at scale** point to **Azure Content Understanding**, not a chat call per file.

## Key terms

- **Grounding**: giving a model facts to answer from, often with citations.
- **Knowledge base**: a Foundry IQ object that groups knowledge sources for agentic retrieval.
- **Hybrid search**: keyword and vector search combined in one query.
- **Prompt agent**: an agent defined by configuration (model, instructions, tools) with no hosting code.
- **Hosted agent**: your own agent code run as a container in Foundry.
