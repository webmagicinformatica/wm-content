# Multi-agent workflows in ADK: sequential, parallel, loop and graph

A support ticket arrives. You need to know how urgent it is and which product area it is about. Then you need a reply that uses both answers. You could write one large agent that does everything. But small agents with one job each are easier to test, cheaper to run and easier to fix.

The Agent Development Kit (ADK) gives you **workflow agents** to connect small agents in a pattern you choose.

## What a workflow agent is

A workflow agent does not answer questions itself. It runs other agents, called its **sub-agents**, in a set pattern. ADK has three built-in workflow agents:

| Workflow agent | What it does | Use it when |
|---|---|---|
| `SequentialAgent` | Runs sub-agents one after another | Steps must happen in a fixed order |
| `ParallelAgent` | Runs sub-agents at the same time | Steps are independent of each other |
| `LoopAgent` | Runs sub-agents again and again until stopped | Output must be refined until it is good enough |

Workflow agents are **deterministic**. The order comes from your code, not from a model deciding what to do next. When you want the model to choose which agent takes over, you use LLM-driven delegation instead, which is covered with handoffs and coordinator agents.

## Passing results through shared state

All agents in one conversation share **session state**, a shared notepad for that conversation.

- Give an `LlmAgent` an `output_key`, for example `output_key="urgency"`. ADK saves the agent's final reply into session state under that key.
- Refer to the key in a later agent's instruction with curly braces, for example `Urgency: {urgency}`. ADK fills in the saved value before the model sees the instruction.

This is how a pipeline hands results from one step to the next.

## Sequential: a pipeline

A `SequentialAgent` passes the same conversation through each sub-agent in turn. Each step finishes before the next one starts. A classifier runs first and writes its answer to state, then a drafter reads that answer and writes the reply.

## Parallel: fan out and fan in

Urgency and product area do not depend on each other, so there is no reason to wait for one before starting the other.

- A `ParallelAgent` **fans out**: it starts all its sub-agents at once, and each runs in its own branch.
- The branches share the same session state, but they cannot see each other's results while they run. Give each sub-agent its **own output key**, or one may overwrite the other.
- Events from the branches can arrive in any order.
- To **fan in**, put the `ParallelAgent` inside a `SequentialAgent` and add a later step that reads all the keys.

## Loop: refine until good

Some tasks need refining. A writer drafts a reply, a critic checks it against your rules, and the writer tries again with the feedback. A `LoopAgent` repeats its sub-agents in order. Every round costs more model calls, so decide how it stops. There are two stopping conditions:

1. **`max_iterations`**: a hard limit on the number of rounds.
2. **Early exit**: a sub-agent calls a small tool that sets `tool_context.actions.escalate = True`, and the loop ends as soon as the draft passes.

Always set both. With two sub-agents and a limit of three rounds, the worst case is six agent turns, and you can budget for that. Without `max_iterations`, a critic that is never satisfied keeps the loop running.

## Graph workflows: branching and joining

Real tasks often branch and join, like a graph. You have two main options:

- **Nest workflow agents.** A `SequentialAgent` that contains a `ParallelAgent` is already a fan-out and fan-in.
- **Write a custom agent** by extending `BaseAgent`, and pick the next sub-agent in code from values in state. This suits conditional branches, for example "only escalate high-urgency billing tickets".

Newer ADK releases also add graph-style workflow definitions. Check the current ADK documentation for their status and syntax before you rely on them.

## Worked example: a triage pipeline

This `agent.py` runs two classifiers in parallel, then a drafter. Replace the model name with a current Gemini model from Model Garden.

```python
from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent

MODEL = "gemini-3.8-flash"  # replace with a current Gemini model name

urgency = LlmAgent(
    name="urgency",
    model=MODEL,
    instruction="Classify the ticket's urgency as low, medium or high. Reply with one word.",
    output_key="urgency",
)

area = LlmAgent(
    name="area",
    model=MODEL,
    instruction="Name the ticket's product area: billing, login or shipping. Reply with one word.",
    output_key="area",
)

drafter = LlmAgent(
    name="drafter",
    model=MODEL,
    instruction="Draft a short, polite reply to the ticket. Urgency: {urgency}. Area: {area}.",
)

classify = ParallelAgent(name="classify", sub_agents=[urgency, area])
root_agent = SequentialAgent(name="triage", sub_agents=[classify, drafter])
```

`root_agent` is the agent ADK starts with. The two classifiers write different keys, and the drafter reads both.

A refine loop looks like this:

```python
from google.adk.agents import LlmAgent, LoopAgent
from google.adk.tools.tool_context import ToolContext

MODEL = "gemini-3.8-flash"  # replace with a current Gemini model name

def exit_loop(tool_context: ToolContext) -> dict:
    """Call this only when the draft meets every rule."""
    tool_context.actions.escalate = True
    return {}

writer = LlmAgent(
    name="writer",
    model=MODEL,
    instruction="Write a short reply to the ticket. If the critic gave feedback, improve your last draft.",
    output_key="draft",
)

critic = LlmAgent(
    name="critic",
    model=MODEL,
    instruction="Check this draft: {draft}. Rules: under 80 words, polite, no promises of refunds. If every rule is met, call exit_loop. Otherwise list what to fix.",
    tools=[exit_loop],
)

root_agent = LoopAgent(name="refine", sub_agents=[writer, critic], max_iterations=3)
```

## Try it

This uses your lab project with the Vertex AI API enabled. The only cost is a few small model calls.

1. Open Cloud Shell and run `gcloud config set project YOUR_PROJECT_ID`.
2. Create an environment and install ADK:
   ```bash
   python3 -m venv .venv && source .venv/bin/activate && pip install google-adk
   ```
3. Create a folder named `triage`. Inside it, add `__init__.py` containing `from . import agent`, and `agent.py` containing the triage pipeline above.
4. In the same folder, add a `.env` file. `global` is the location where current Gemini Flash models are offered; if you see `NOT_FOUND`, check the model page for the locations it supports:
   ```bash
   GOOGLE_GENAI_USE_VERTEXAI=TRUE
   GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
   GOOGLE_CLOUD_LOCATION=global
   ```
5. From the folder that contains `triage`, run `adk web --port 8000` and open **Web preview > Change port** (port `8000`, then **Change and Preview**). Select `triage` and paste a ticket such as "I was charged twice this month."
6. Check the events: `urgency` and `area` run first, then `drafter`. The state view shows both keys.
7. Clean up: stop `adk web` with Ctrl+C, run `deactivate`, then delete the folder with `rm -rf triage` (keep it if you plan to build on it).

## Exam tips

- Workflow agents are deterministic. If a scenario says the model should decide which specialist handles a request, that is LLM-driven delegation, not a workflow agent.
- Independent steps and a need to cut waiting time point to `ParallelAgent`, with a separate output key per sub-agent.
- "Refine until good" points to `LoopAgent` with both `max_iterations` and an early exit through `escalate`.
- Data moves between agents through session state: `output_key` writes, `{key}` in an instruction reads.
- Branch and join: nest workflow agents, or use a custom agent that chooses the next step from state.

## Key terms

- **Workflow agent**: an ADK agent that runs sub-agents in a fixed pattern without a model choosing the order.
- **Sub-agent**: an agent run by a parent agent.
- **Session state**: key-value data shared by all agents in one conversation.
- **Output key**: the state key where an `LlmAgent` saves its final reply.
- **Fan-out and fan-in**: splitting work into parallel branches, then combining their results.
- **Escalate**: an action a tool sets to end a loop early.
