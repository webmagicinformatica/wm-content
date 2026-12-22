# Agentic protocols: MCP for tools and Agent2Agent for agents

Your support-desk agent can already look up tickets and search help articles. Then the billing team builds its own agent, and your agent needs to pass it a refund question. Should billing become one more tool your agent calls, or a separate agent it talks to?

Two open protocols answer that question:

- The **Model Context Protocol (MCP)** connects an agent to tools and data.
- The **Agent2Agent protocol (A2A)** connects an agent to other agents.

When you orchestrate multi-agent systems, you need to know which one a design needs and how the two fit together.

## Two protocols, two jobs

Think of a worker.

- **MCP is the worker picking up a tool from a toolbox.** The tool does one defined thing with defined inputs, and the worker stays in charge.
- **A2A is the worker handing a whole job to a colleague.** The colleague decides how to do it. It may take a while, and it may come back with questions.

| | MCP | A2A |
|---|---|---|
| Connects | An agent to tools and resources | An agent to another agent |
| The other side | A server with defined tools | A remote agent that reasons |
| Discovery | Ask the server for its tool list | Read the remote agent's agent card |
| Unit of work | One tool call and its result | A task that moves through states |
| How long | Usually a single request | Can run for minutes or hours |
| What you see | Each tool's name and input schema | Only the card; internals stay hidden |

## MCP: an agent and its tools

In MCP, the agent talks to an **MCP server** through an MCP client. The server offers capabilities. The main ones are **tools**, which the agent can call, and **resources**, which it can read, such as files or records.

1. The agent asks the server which tools it has. Each tool comes with a name, a description and a schema for its inputs.
2. The model picks a tool, for example `get_ticket`, and the agent calls it with arguments.
3. The server does the work against the real system behind it, such as your ticket database.
4. The result comes back to the agent, and the model decides what to do next.

A server can run locally on the same machine, or remotely over HTTP. Either way, the agent stays in control. The server only does what it is asked.

## A2A: agents delegating to agents

In A2A, the calling agent is the **client** and the other agent is the **remote agent**. Requests travel over HTTP, so the remote agent can run anywhere: in another team's project, in another cloud, or in a partner's system.

### Agent cards

Before the client delegates, it needs to know what the remote agent can do. It reads the **agent card**, a small JSON document that the remote agent publishes, commonly at a well-known path on its server. The card gives the agent's:

- name and description
- address
- skills
- capabilities, for example whether it supports streaming
- authentication requirements: how callers must authenticate

Field names and the exact path follow the A2A specification. Check the current version of the specification before you build a card.

### Tasks, messages and artifacts

- A **task** is the unit of work. Each task has an id and moves through states such as working, input required, completed or failed.
- **Messages** are the turns between the two agents. If the remote agent needs more detail, it sets the task to input required and asks for that detail in a message.
- **Artifacts** are the outputs a task produces, such as a report, a file or structured data.

The remote agent works on the task with its own model, tools and memory, and the client never sees them. This is deliberate. Each agent stays **opaque**, which means its internals are hidden. The team that owns it can change how it works inside without breaking the agents that call it.

### Long-running work

Some tasks take minutes or hours, for example when a person must approve something. The client has three ways to follow a task:

- **Streaming**: receive updates as they happen.
- **Push notifications**: give the remote agent a callback address, and it sends a notification there when the task changes.
- **Polling**: check the task's state later, using its id.

## Using both together

The two protocols work together. A common design exposes an agent over A2A and gives it MCP tools inside:

1. A coordinator agent sends the support-desk agent a task over A2A.
2. The support-desk agent calls a ticket MCP server and a knowledge base MCP server.
3. When it is done, it returns an artifact to the coordinator.

The coordinator never sees the MCP tools. It only sees a capable colleague.

A simple rule for choosing:

- Use **MCP** when you need a capability with fixed inputs.
- Use **A2A** when you need another agent's judgement.

## Trust between agents

Delegation means trust, so treat every A2A call like any other service call:

- **Authenticate every call.** The agent card says which schemes the remote agent accepts, such as OAuth 2.0 or OpenID Connect.
- **Keep credentials in HTTP headers.** Never put them inside messages, where a model could read or repeat them.
- **Give each calling agent its own identity.** On Google Cloud, this lets the remote agent know exactly who is asking and apply least privilege.
- **Log each call.** Record which agent asked, which task and skill, the final state and the time. Keep personal data out of those logs.
- **Treat replies as untrusted input.** A remote agent's output can carry a prompt injection, just as a web page can.

## Worked example: an agent card for the support desk

Here is a simplified agent card for the support-desk agent. The address uses `example.com`. A real card would also declare its security schemes.

```json
{
  "name": "support-desk-agent",
  "description": "Answers questions about support tickets.",
  "url": "https://support-agent.example.com/a2a",
  "version": "1.0.0",
  "capabilities": {
    "streaming": true,
    "pushNotifications": false
  },
  "defaultInputModes": ["text/plain"],
  "defaultOutputModes": ["text/plain"],
  "skills": [
    {
      "id": "ticket-status",
      "name": "Ticket status",
      "description": "Looks up the status of a support ticket by its id.",
      "tags": ["support", "tickets"]
    }
  ]
}
```

A coordinator that reads this card learns three things: the agent answers ticket-status questions, it accepts and returns plain text, and it can stream updates.

The coordinator then sends a task. The support-desk agent fetches the ticket through its MCP server and returns the answer as an artifact.

## Try it

1. Open Cloud Shell in your lab project, or any terminal with Python 3.
2. Create a file named `agent-card.json` and paste in the card from the worked example. In Cloud Shell, you can run `nano agent-card.json`, paste the card, then press Ctrl+O, Enter and Ctrl+X to save and exit.
3. Check that the file is valid JSON:

```bash
python3 -m json.tool agent-card.json
```

If the JSON is valid, the card is printed back with neat indentation. If there is a typo, you see an error with a line number instead.

4. Add a second skill with the id `draft-reply` that drafts a reply to a ticket, then run the check again.
5. For each skill, decide whether another agent should call it over A2A, or whether it is simple enough to be an MCP tool.
6. Clean up: `rm agent-card.json`.

## Exam tips

- **Fixed inputs point to MCP.** Calling a function, querying a database or reading a file with fixed inputs means MCP.
- **Another team's agent points to A2A.** Delegating to an agent that another team owns means A2A.
- **Discovery means the agent card.** "Find out what another agent can do" means reading its agent card.
- **Long work fits an A2A task.** Work that takes hours or needs follow-up questions fits an A2A task, followed by streaming, push notifications or polling.
- **The protocols combine.** An agent exposed over A2A can use MCP tools inside. For trust, look for authenticated calls, per-agent identity and logging, not shared keys inside messages.

## Key terms

- **MCP (Model Context Protocol)**: an open protocol that connects an agent to tools and resources on a server.
- **MCP server**: a program that offers tools and resources to agents, locally or over HTTP.
- **A2A (Agent2Agent protocol)**: an open protocol that lets one agent discover another and delegate tasks to it.
- **Agent card**: a JSON document that describes a remote agent's skills, address, capabilities and authentication.
- **Task**: the unit of work in A2A, with an id and states such as working or completed.
- **Artifact**: an output that an A2A task produces.
- **Opaque agent**: an agent whose model, tools and memory are hidden from the agents that call it.
