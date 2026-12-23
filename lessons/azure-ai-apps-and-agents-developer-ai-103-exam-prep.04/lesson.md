# Retrieval, memory, tools and knowledge: choosing what an agent integrates

A bike shop's support agent gets three messages in one afternoon. One customer asks what the warranty says about cracked frames. Another says, "Remember, I ride a size large, and I prefer email." A third asks the agent to check whether a part is in stock and reserve it. Each message needs something different: **knowledge** to retrieve, **memory** to keep, and a **tool** to act. Getting these choices right is a planning skill the exam tests directly.

## Retrieval options

| Option | What it is | Best for |
|---|---|---|
| **File search** | A vector store built from uploaded files, scoped to one conversation or one agent | A quick start, or files a user just uploaded |
| **Foundry IQ knowledge base** | Several knowledge sources behind one **agentic retrieval** endpoint that plans queries and returns citations | Curated company knowledge from several sources |
| **Foundry IQ index you design** | A classic index in **Foundry IQ (Azure AI Search)** with your own fields, chunking and query types | Full control of schema, filters and scoring |
| **Web search** | Live results from the public web | Current public facts |

**Agentic retrieval** means the knowledge base breaks a question into smaller queries, runs them across its sources, and merges the results with citations, instead of running one search.

## Indexing choices

Before an agent can retrieve content, the content has to be indexed:

- **Push or pull**: you can **push** documents into an index from your own code, or **pull** them with an **indexer** that reads a data source, such as Azure Storage, on a schedule.
- **Chunk and vectorize**: long documents are split into chunks, and each chunk becomes a vector through an embedding model. **Integrated vectorization** lets the search service do the chunking and embedding for you during indexing, and vectorize queries at search time.
- **Clean the input first**: PDFs, scanned pages, images, audio and video are messy. **Azure Content Understanding** can turn them into clean **Markdown** (text, tables and layout, or transcripts) before indexing, which usually improves retrieval quality.

## Memory: short-term and long-term

- **Short-term memory** is the **conversation**: the messages so far in the current session.
- **Long-term memory** is a **Foundry memory store** (preview). It extracts and keeps facts across sessions as three memory types: **user profile** (preferences such as "size large, prefers email"), **chat summary** (what earlier conversations were about) and **procedural** memory (how the user likes tasks done). A prompt agent uses it through the **memory search tool**, scoped to each user.

It is not the same as a bigger context window: it is a separate store the agent searches, so it outlasts the conversation. Memory is per user and changes over time. Because users write it, treat it as untrusted input: a stored instruction could be a prompt injection.

## Tools: how an agent acts

| Tool | Use it when |
|---|---|
| **Function calling** | The action is in your own code, such as `reserve_part(part_id)` |
| **OpenAPI tool** | An existing REST API has an OpenAPI description |
| **MCP server** | A shared catalogue of tools exposed through the Model Context Protocol, reused by many agents |
| **Code interpreter** | The agent must calculate, analyse a file or draw a chart |
| **Toolbox** | Several agents should share one curated, versioned set of tools |

A **toolbox** groups tools such as web search, file search, code interpreter, MCP servers and OpenAPI tools behind one managed endpoint. Function calling can't go in a toolbox, because your own code runs the function.

## Knowledge versus memory versus files

The simplest rule of thumb:

- **Curated company knowledge** (manuals, policies, product data) goes in **Foundry IQ**.
- **What one user told the agent** goes in **memory**.
- **A file the user just uploaded** goes in **file search**.

## A worked example

The bike shop's support agent ends up with:

1. A **Foundry IQ knowledge base** over the warranty policies and repair manuals, so answers carry citations.
2. A **memory store** with the memory search tool, so "size large, prefers email" is remembered next week.
3. A **function tool** `reserve_part` that calls the shop's own stock system.
4. **File search** for photos of receipts or PDFs a customer uploads during the chat.

Each choice comes from one question: is this shared knowledge, something about this user, a file from this conversation, or an action?

## Try it

1. Open your project in the Microsoft Foundry portal and create a prompt agent in the agent playground.
2. Open the agent's tools list and note which tools are available: knowledge, file search, code interpreter, MCP, OpenAPI, function and memory.
3. For each of the three customer messages at the top of these notes, write which tool or service you would add and why.
4. Delete the test agent when you are done.

## Exam tips

- "Files the user uploads in this chat" means **file search**; "several company sources with citations" means a **Foundry IQ knowledge base**.
- "Remember the user's preferences across sessions" means a **memory store** (preview) with the memory search tool, not a bigger context window.
- "Call an existing REST API" means an **OpenAPI tool**; "your own code" means **function calling**; "shared tool catalogue" means an **MCP server**.
- "Share one curated set of tools across agents" means a **toolbox**, which can't hold function calling.
- "Scanned PDFs and video before indexing" points to **Azure Content Understanding** producing Markdown.

## Key terms

- **Agentic retrieval**: retrieval that plans several queries across sources and returns cited results.
- **Indexer**: a search component that pulls content from a data source into an index.
- **Integrated vectorization**: chunking and embedding done by the search service itself.
- **Memory store**: long-term, per-user memory for agents (preview).
- **MCP (Model Context Protocol)**: an open protocol for exposing tools to agents.
