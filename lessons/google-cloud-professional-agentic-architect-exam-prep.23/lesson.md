# Handoffs and delegation: coordinator agents and sub-agents

A customer writes: "I was charged twice, and now I can't log in." One agent that holds every rule and every tool for billing, login problems and complaints has a long instruction and a big tool list. It has to guess which part to handle first, and it often picks the wrong tool. A **coordinator** with **specialist sub-agents** splits that work. Each specialist owns one job, and the coordinator decides who handles each request.

## What a coordinator does

A coordinator is an agent whose main job is routing. It reads the request, works out what the customer needs and hands the work to the right specialist. It does not try to answer billing or technical questions itself.

Each specialist is a sub-agent with its own instruction and its own small set of tools. A typical support desk has three:

- **Billing**: invoices, charges, refunds and payment methods.
- **Technical**: login errors, outages, bugs and setup problems.
- **Escalation**: complaints and anything the others could not resolve, handed to a person.

## How LLM-driven delegation works in ADK

In the Agent Development Kit (ADK), you list specialists in the coordinator's `sub_agents`. ADK then lets the coordinator's model transfer the conversation to one of them. The model sees the **name** and **description** of every sub-agent and chooses one the way it chooses a tool. In the events of a turn, the choice shows up as a call to `transfer_to_agent`.

This is called **LLM-driven delegation**: the language model makes the routing decision at run time. That means the description is not documentation for people. It is the routing rule. If two descriptions overlap, the model will send some requests to the wrong specialist.

## Agents as tools vs transferring control

There are two ways to hand work to another agent.

| | Agent as a tool (`AgentTool`) | Transfer of control (`sub_agents`) |
|---|---|---|
| Who stays in charge | The coordinator | The specialist takes over |
| What comes back | A result, like any tool call | Nothing: the specialist replies to the user |
| Good for | One-off subtasks (summarise, classify, look up) | A conversation that belongs to one specialist |

Use an agent tool when the coordinator needs a piece of work done and must keep talking to the user itself. Use a transfer when the rest of the conversation belongs to the specialist.

## What context travels with a handoff

- **Travels with a transfer:** the session. The specialist works in the same session, so it can see the conversation so far and the shared session state. The customer does not have to repeat themselves.
- **Best written to state:** facts a specialist will need, such as an order number or account id. Save them under clear keys rather than leaving them buried in the chat.
- **Does not travel:** the coordinator's instruction and tools. The billing agent follows its own instruction and can only call its own tools.
- **With an agent tool:** the called agent works from the request the coordinator passes in, not the full conversation. Write that request so it contains everything the agent needs.
- **Never put in state:** secrets, tokens or keys.

Check the current ADK documentation for the exact rules on history and state in each mode.

## Avoiding ping-pong and runaway loops

Ping-pong is when agents keep handing a task back and forth, each sure the other should answer. It wastes model calls and the customer waits. To prevent it:

- **Give each specialist a distinct scope** in its description, with no overlap.
- **Limit who can transfer to whom.** In ADK, `disallow_transfer_to_peers=True` stops a specialist from passing work sideways; it can only finish or return to its parent. `disallow_transfer_to_parent` also exists.
- **Return out-of-scope requests once.** Tell each specialist, in its instruction, to send off-topic requests back to the coordinator rather than guessing at another specialist.
- **Cap model calls per run.** ADK's run configuration has a `max_llm_calls` setting; check the current documentation for its default.
- **Give the system an exit.** When nothing fits, the escalation agent hands the case to a person instead of looping.

## Worked example: a support-desk coordinator

```python
from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool

MODEL = "gemini-2.5-flash"  # check the current Gemini model names

billing = LlmAgent(
    name="billing",
    model=MODEL,
    description="Handles invoices, charges, refunds and payment methods.",
    instruction="Resolve billing questions. If the request is not about billing, transfer back to the coordinator.",
    disallow_transfer_to_peers=True,
)

technical = LlmAgent(
    name="technical",
    model=MODEL,
    description="Handles login errors, outages, bugs and setup problems.",
    instruction="Troubleshoot technical problems. If the request is not technical, transfer back to the coordinator.",
    disallow_transfer_to_peers=True,
)

escalation = LlmAgent(
    name="escalation",
    model=MODEL,
    description="Handles complaints and cases the other specialists could not resolve.",
    instruction="Summarise the case for a human agent and tell the customer what happens next.",
    disallow_transfer_to_peers=True,
)

summariser = LlmAgent(
    name="summariser",
    model=MODEL,
    description="Summarises a support message in three bullet points.",
    instruction="Summarise the text you are given in three bullet points.",
)

root_agent = LlmAgent(
    name="coordinator",
    model=MODEL,
    description="Front desk for customer support.",
    instruction=(
        "You are the support front desk. Work out what the customer needs and "
        "transfer to billing, technical or escalation. Use the summariser tool "
        "when a message is long. Do not answer billing or technical questions yourself."
    ),
    sub_agents=[billing, technical, escalation],
    tools=[AgentTool(agent=summariser)],
)
```

Three requests show the routing. A refund for a double charge matches the billing description. A login error after a password reset goes to technical. An angry message about a formal complaint goes to escalation, which writes a summary for a person. The summariser is never a destination: the coordinator calls it, gets the summary back and keeps going.

## Try it

1. In Cloud Shell, go to the folder that holds your ADK agent from earlier labs, with your virtual environment active.
2. Create a folder `support_coordinator`. Copy your existing `.env` file into it (it sets `GOOGLE_GENAI_USE_VERTEXAI`, `GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION`).
3. In that folder, create `__init__.py` containing `from . import agent`, and `agent.py` containing the code above.
4. From the parent folder, run `adk web`, open the web preview on port 8000 and select `support_coordinator`.
5. Send three messages: a refund request, a login error and a complaint. In the events panel, find each `transfer_to_agent` call and the agent that answered.
6. While the billing agent is active, ask a login question. Check that it returns to the coordinator rather than going straight to technical.
7. Clean up: stop `adk web` with Ctrl+C. Nothing was created in the project; the only cost was a few small model calls.

## Exam tips

- If a scenario says requests go to the wrong specialist, look first at overlapping or vague sub-agent descriptions.
- If the coordinator must keep the conversation after a subtask, the answer is an agent used as a tool, not a transfer.
- Agents passing a task back and forth points to transfer limits, distinct scopes and a cap on model calls.
- A specialist does not inherit the coordinator's tools or instruction; shared context comes from the session and its state.
- An escalation path to a human is the safe exit when no specialist fits.

## Key terms

- **Coordinator agent**: an agent whose job is to route requests to specialists.
- **Sub-agent**: an agent listed under another agent; in ADK, a possible transfer target.
- **LLM-driven delegation**: the model chooses the target agent from names and descriptions.
- **Transfer of control**: the specialist takes over the conversation.
- **Agent tool (`AgentTool`)**: an agent wrapped as a tool that returns a result to the caller.
- **Ping-pong**: agents handing the same task back and forth without resolving it.
