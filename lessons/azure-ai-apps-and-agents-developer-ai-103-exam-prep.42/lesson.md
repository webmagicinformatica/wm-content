# Domain 2 review: generative AI apps and agents

Domain 2, "Implement generative AI and agentic solutions", is the largest part of AI-103 at 30 to 35 percent, so expect roughly 15 to 18 of its questions in each 50-question practice exam (an estimate worked out from the weight, not an official count). Many include Python code: a client, a call, a tool definition. This review maps the domain into three branches, apps, agents and operations, then works through five scenarios and their clue words.

## Branch 1: building apps

- **One client, many models**: `AIProjectClient(...).get_openai_client()` gives an OpenAI client; `responses.create(model=<deployment>, instructions=..., input=...)` works for every chat deployment. Switching models means changing the **deployment name**.
- **Conversation state**: `previous_response_id` chains turns; a **conversation** object keeps history on the server.
- **RAG**: embed, retrieve with **hybrid** search (keyword plus vector, merged with Reciprocal Rank Fusion), optionally re-rank with the semantic ranker, and ground the prompt with "answer only from the sources, cite them, say you don't know".
- **Structured outputs** with a strict JSON schema when code must parse the answer; **function calling** when the model must ask your code to act.
- **Chains and routers**: prompt chaining with checks between steps; routing cheap requests to a cheap model; the **model router** as one deployment that picks a model per prompt.
- **Evaluations**: groundedness and relevance for RAG, quality evaluators, and risk and safety evaluators, run before release and continuously after.

## Branch 2: building agents

- **Design**: role, goal, instructions, conversation state, and tool schemas with clear names and descriptions. Vague tool descriptions are the usual reason an agent calls the wrong tool.
- **Prompt agents in code**: `project.agents.create_version(agent_name=..., definition=PromptAgentDefinition(model=..., instructions=..., tools=[...]))`. Each change is a new **version**; run it with `get_openai_client(agent_name=...)`, a conversation and `responses.create`.
- **Tools**: **function** (your code runs it), **OpenAPI** (an existing REST API, keys in a project connection), **code interpreter** (calculations and charts), **file search** (uploaded files), **web search** (public web; not when data must stay inside your boundary), **MCP** (with `allowed_tools` and `require_approval`), and **Foundry IQ** knowledge.
- **Memory stores** (preview): long-term memory per user across sessions, through the memory search tool.
- The Assistants API with threads and runs is **retired**; it is not a valid answer for new work.

## Branch 3: multi-agent and operations

- **Microsoft Agent Framework**: agents and workflows in Python or .NET. Patterns: **sequential**, **concurrent**, **handoff**, **group chat** and **magentic** (a planner assigns tasks). **Checkpoints** let a workflow resume; **human-in-the-loop** approvals (`approval_mode="always_require"`) pause before sensitive tools. Deploy as a **hosted agent**; connect agents across platforms with **A2A**. Foundry's visual workflows are retired.
- **Tuning**: prompt engineering first; **reasoning effort** and **verbosity** for reasoning models; temperature and top_p only where the model supports them.
- **Reflection**: draft, critique, revise, with a round limit; the evaluator-optimizer pattern.
- **Tracing**: OpenTelemetry into Application Insights connected to the project shows each model call, tool call, token count and latency.
- **Hybrid engines**: the model handles language and judgement; deterministic **rules** check anything that must always hold.

## Five worked scenarios

| Scenario | Clue words | Answer |
|---|---|---|
| A support bot's answers include facts that aren't in the policy documents | "facts not in the documents" | **Grounding instructions** with hybrid retrieval, measured with a **groundedness** evaluator |
| Order data must come back from the model as fields your code can always parse | "always parse", "fields" | **Structured outputs** with a strict JSON schema |
| An agent must call the company's existing inventory REST API, which has an OpenAPI spec and an API key | "existing REST API", "spec" | **OpenAPI tool**, with the key in a **project connection** |
| A triage agent passes customers to a refund specialist, and a person must approve each refund | "passes to", "approve each" | **Handoff** pattern in Agent Framework with **human-in-the-loop** approval |
| Engineers need to see which tool an agent called, with what arguments and how long it took | "which tool", "how long" | **Tracing** with OpenTelemetry in **Application Insights** |

## Try it

1. Take the domain 2 questions of a practice exam without notes.
2. For every miss, name the branch, the clue word and the right tool or pattern.
3. Re-run one lab script that matches the miss, such as the RAG app or the agent with tools, and find the line that answers the question.
4. Nothing to clean up.

## Exam tips

- "Threads and runs" are the **retired Assistants API**; current code uses **responses** and **conversations**.
- "Your code must run the action" is a **function tool**; "existing REST API" is **OpenAPI**; "calculate from a CSV" is **code interpreter**.
- "Remember preferences across sessions" is a **memory store**, not a longer conversation.
- "Specialist takes over" is **handoff**; "run checks at the same time" is **concurrent**; "planner assigns tasks" is **magentic**.
- A 400 after adding `temperature` usually means a **reasoning model**: use reasoning effort.

## Key terms

- **Prompt agent**: an agent defined by model, instructions and tools, stored as versions.
- **Function tool**: a tool your own code executes when the model asks.
- **Handoff**: passing a conversation from one agent to another.
- **Groundedness**: how well an answer is supported by the supplied sources.
- **Hosted agent**: your own agent code deployed and run by Foundry Agent Service.
