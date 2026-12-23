# Microsoft Agent Framework: multi-agent workflows and hosted agents

A team builds a research assistant from three agents. A **triage** agent decides what a request needs, a **researcher** gathers facts, and a **writer** turns them into a clear answer. They need the agents to run in a known order, to hand over to each other, to pause for a person now and then, and to survive a restart halfway through a long job. Then they need it running in Azure, not on a laptop. **Microsoft Agent Framework** covers the first part, and **hosted agents** in Microsoft Foundry cover the second.

## What Microsoft Agent Framework is

Microsoft Agent Framework is Microsoft's **open-source SDK** for building agents and multi-agent workflows in **Python and .NET**. It is the successor to the agent features of Semantic Kernel and to AutoGen, combining their ideas in one framework.

It also replaces Foundry's **visual workflows**, which retired on **1 December 2026**. Multi-agent orchestration is now built in code (or declarative YAML) with Agent Framework, in Azure Logic Apps when it is a visual business process, or with agent-to-agent calls.

## Agents in code

An agent in the framework is a **chat client** (which model, where), **instructions** and **tools**. Then you **run** it, or **stream** its output.

```python
from agent_framework import Agent, tool
from agent_framework.foundry import FoundryChatClient
from azure.identity import AzureCliCredential

@tool(approval_mode="never_require")
def search_notes(topic: str) -> str:
    """Search the team's research notes for a topic."""
    return f"Notes about {topic}: ..."

researcher = Agent(
    client=FoundryChatClient(credential=AzureCliCredential()),
    name="researcher",
    instructions="Find facts for the request. List each fact with its source.",
    tools=[search_notes],
)
result = await researcher.run("What changed in our travel policy this year?")
print(result.text)
```

`pip install agent-framework-foundry` brings the core framework and `FoundryChatClient`, which calls a model deployed in your Foundry project. It reads the project endpoint and model deployment from the `FOUNDRY_PROJECT_ENDPOINT` and `FOUNDRY_MODEL` environment variables. Any Python function decorated with `@tool` becomes a tool. Setting `approval_mode="always_require"` makes the framework stop and ask your code for approval before it runs the function. The framework moves quickly, so check the current package names in the documentation.

## Workflows: executors and edges

A **workflow** is a graph:

- **Executors** are the steps: an agent, or a plain function such as a validator.
- **Edges** connect them and decide what runs next, including conditional edges that route on a result.

Built-in **orchestration patterns** cover the common shapes:

| Pattern | Shape |
|---|---|
| **Sequential** | Each agent works in turn on the previous one's output |
| **Concurrent** | Several agents work at once; results are combined |
| **Handoff** | An agent passes the conversation to a specialist |
| **Group chat** | Agents take turns in a shared conversation, coordinated by a manager |
| **Magentic** | A planner agent builds a plan and assigns tasks to others, adjusting as it goes |

Two features make workflows suitable for real work:

- **Checkpoints** save the workflow's state, so a long run can resume after a crash or a restart.
- **Human-in-the-loop requests** pause the workflow and send a request to your app (for example "approve this refund?"); the workflow continues when the response arrives.

Teams that prefer configuration can describe workflows in **declarative YAML** instead of code.

## A worked example

The research assistant becomes a workflow: **triage** classifies the request; simple questions **hand off** straight to the **writer**; others go **sequentially** to the **researcher** and then the writer. A checkpoint is saved after the researcher, because research is the slow, expensive step.

## Hosting: Foundry hosted agents

When the workflow works locally, you deploy it as a **hosted agent**. You package your code as a **container image** or a **source .zip**, and Foundry Agent Service runs it for you with:

- a **managed endpoint** that apps call like any other agent;
- **autoscaling**;
- its own **Microsoft Entra identity**, which you grant roles to, the same way as any other identity;
- **tracing** and monitoring in the project.

Hosted agents aren't limited to Agent Framework: LangGraph, the OpenAI Agents SDK, the Claude Agent SDK and custom code can be hosted too. A **prompt agent**, by contrast, is only a definition (model, instructions and tools) with no code of yours.

## Agent-to-agent (A2A)

Not every collaboration needs a formal workflow. With **A2A**, an agent exposes an endpoint that another agent can call, even when they belong to different teams or run on different platforms. Use A2A for loose collaboration between independent agents, and a workflow when you own the whole process and need ordering, checkpoints and approvals.

## Try it

1. In a Python virtual environment, install `agent-framework-foundry` and `azure-identity`, and sign in with `az login`.
2. Set `FOUNDRY_PROJECT_ENDPOINT` and `FOUNDRY_MODEL` to your project endpoint and a chat deployment.
3. Run the researcher example with a question of your own.
4. Change the tool to `approval_mode="always_require"` and see the run stop with an approval request.
5. Nothing is created in Azure when agents run locally; remove the virtual environment when you're done.

## Exam tips

- "Orchestrate several agents in code, with checkpoints and approvals" points to **Microsoft Agent Framework** workflows.
- Foundry **visual workflows are retired**: choose Agent Framework, Azure Logic Apps or A2A instead.
- "Run your own agent code in Foundry with a managed endpoint and its own identity" points to a **hosted agent**.
- "A planner assigns tasks to other agents" is the **magentic** pattern; "pass to a specialist" is **handoff**.
- "Resume a long workflow after a failure" points to **checkpoints**.

## Key terms

- **Executor**: a step in a workflow, either an agent or a function.
- **Edge**: a connection that decides which executor runs next.
- **Checkpoint**: saved workflow state used to resume a run.
- **Hosted agent**: your agent code, packaged and run by Foundry Agent Service.
- **A2A**: the agent-to-agent protocol for calling another agent's endpoint.
