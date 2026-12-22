# The Google Cloud agent stack: from Gemini Enterprise to the Agent Development Kit

Three requests reach your team in the same week:

- One team wants a helper that answers staff questions from company policies.
- Another wants a refund conversation that follows strict, regulated steps.
- A third wants an agent that calls its own internal ticket system.

Google Cloud has a product for each request, and the names blur together quickly. Several products were also renamed recently. This lesson gives you one map that places every agent product on a layer. With the map, you can decide which layer a request belongs to before you pick a product.

## The four layers

Think of the agent products as four layers.

| Layer | What it is for | Products |
|---|---|---|
| Low-code | Building agents in a console or on a canvas, without writing code | Gemini Enterprise, Workflow Builder, CX Agent Studio |
| Code | Building agents as programs, with full control | Agent Development Kit (ADK), Agents CLI, Antigravity |
| Platform | The models, hosting and search services that agents run on | Agent Platform with Gemini models, Model Garden, Agent Runtime, Agent Search, RAG Engine, Vector Search |
| Governance | Who each agent is, what it may reach and what it may say | Agent Identity, Agent Registry, Skill Registry, Agent Gateway, Model Armor |

The low-code and code layers sit side by side at the top. Both rest on the platform layer. The governance layer wraps around all of them.

## The low-code layer

- **Gemini Enterprise** is where employees use agents that work over company data.
- **Workflow Builder** (formerly Agent Designer) lives inside Gemini Enterprise. A business user places steps, tools, data sources and triggers on a canvas to build a multi-step agent workflow.
- **CX Agent Studio** (Customer Experience Agent Studio) is for customer conversations that must follow set steps. You design them as a state machine: **pages** are the states, **transition routes** move between pages, and **event handlers** deal with events such as a no-match, where the agent did not understand the customer.

Gemini Enterprise is a paid edition. Check the current editions and trial options on the official pricing page.

## The code layer

- **Agent Development Kit (ADK)** is an open-source framework for building agents in code, in Python and other languages. You define the model, the instructions and the tools yourself.
- **Agents CLI** in Agent Platform lets you create, run, deploy and manage agents from the terminal.
- **Antigravity** is an agent-first development environment, with a CLI, an SDK and an app. In Antigravity, coding agents help you build and change code.

These commands and tools change quickly. Check the current documentation and each tool's `--help` before you rely on a flag.

## The platform layer

- **Agent Platform** serves the **Gemini** models. Its API is still named `aiplatform.googleapis.com`, from the Vertex AI name it grew out of.
- **Model Garden** is the catalogue where you find Gemini and other models, including open models.
- **Agent Runtime** (formerly Agent Engine) is managed hosting for agents, with sessions, memory and scaling built in.
- **Agent Search** (formerly Vertex AI Search) connects agents to enterprise data. It grounds answers with citations and respects each user's own permissions.
- **RAG Engine** manages retrieval-augmented generation (RAG) pipelines. In RAG, the agent fetches relevant passages before it answers.
- **Vector Search** finds the nearest matches across very large sets of embeddings. Embeddings are lists of numbers that capture the meaning of a piece of text.

## The governance layer

- **Agent Identity** gives each agent its own identity. You grant it only the IAM roles its tools need.
- **Agent Registry** is a catalogue of agents, tools and MCP (Model Context Protocol) servers in an organisation.
- **Skill Registry** lets teams share skills across agents.
- **Agent Gateway** sits between agents and the tools, models and other agents they call. It lets you see and control that traffic.
- **Model Armor** screens prompts and responses for prompt injection, sensitive data and harmful content.

## How to choose a layer

Ask three questions about each request.

1. **Who builds it?** If a business user builds it, start in the low-code layer. If a developer builds it, the code layer is open to you.
2. **How much control do you need?** Low-code tools give you a fast start within what the product offers. Code gives you control over every step, tool and test.
3. **Where does it run?** Low-code agents run inside the product. A code agent runs where you deploy it, such as Agent Runtime, Cloud Run or Google Kubernetes Engine (GKE).

Whichever layer you choose, the platform and governance layers still apply. A low-code agent still uses Gemini models. A code agent still needs its own identity and screening.

## Worked example: routing three requests

| Request | Who builds | Control needed | Layer and product |
|---|---|---|---|
| Staff helper that answers from company policies | Business user | Low | Low-code: Gemini Enterprise, built with Workflow Builder, grounded through Agent Search |
| Refund conversation with fixed, regulated steps | Business or CX team | Each step must be predictable | Low-code: CX Agent Studio, with pages, routes and event handlers |
| Ticket agent with custom logic against an internal system | Developer | High | Code: ADK, deployed to Agent Runtime, with its own Agent Identity and Model Armor screening |

The third request touches all four layers. ADK is the code layer. Gemini and Agent Runtime are the platform layer. Agent Identity and Model Armor are the governance layer.

## Try it

This exercise only looks around. It creates nothing and costs nothing.

1. Open the Google Cloud console in a project you own. In the search bar at the top, search for **Agent Platform**, **Agent Search** and **Model Armor**. For each result, write down which layer it belongs to. Product pages may offer to enable an API. You don't need to enable anything for this exercise.
2. Open Cloud Shell and check whether the Agent Platform API is enabled in your project:

```bash
gcloud services list --enabled --filter="name:aiplatform.googleapis.com"
```

   If the API is enabled, you see one row with `aiplatform.googleapis.com` and its title. If it is not, the output says `Listed 0 items.`
3. Write down three agent requests from your own work. For each one, answer the three questions (who builds it, how much control, where it runs), then name a layer and a product.
4. Clean up: nothing was created, so there is nothing to clean up.

Console menus and product names change. If a search returns nothing, check the current documentation for the product's location.

## Exam tips

- Expect the current names in questions: Agent Runtime (formerly Agent Engine), Agent Search (formerly Vertex AI Search) and Workflow Builder (formerly Agent Designer).
- When a scenario says business users must build the agent without code, look first at Gemini Enterprise and Workflow Builder.
- When a customer journey must follow fixed, regulated steps, a state-based design in CX Agent Studio usually fits best.
- When the scenario needs custom logic, custom tools or full testing control, the answer usually moves to ADK in the code layer.
- Read for the deciding requirement: who builds it, how much control is needed, and where it runs.

## Key terms

- **Low-code layer**: tools for building agents in a console or on a canvas without code.
- **Code layer**: tools for building agents as programs, such as ADK.
- **Platform layer**: the models, hosting and search services that agents run on.
- **Governance layer**: identity, catalogues, traffic control and screening for agents.
- **Grounding**: basing an answer on retrieved sources, with citations.
- **RAG (retrieval-augmented generation)**: fetching relevant passages before the model answers.
- **Embedding**: a list of numbers that captures the meaning of a piece of text.
