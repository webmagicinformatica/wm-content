# Amazon Bedrock AgentCore in depth: Runtime, Memory, Gateway, Identity, Policy and Observability

An agent that works on a laptop is the easy part. Then the production questions arrive. Where does it run, and how are two users' sessions kept apart? How does it remember a customer's preferences next week? How does it call the company's APIs, and with whose credentials? Who stops it from issuing a refund it should not issue, and how do you see what it did? **Amazon Bedrock AgentCore** answers each of these with a separate managed service. You can use them together or one at a time, with agents built in any framework.

## The services at a glance

| Service | Production problem it solves |
|---|---|
| **AgentCore Runtime** | Hosting agents securely at scale |
| **AgentCore Memory** | Remembering within and across sessions |
| **AgentCore Gateway** | Giving agents tools from existing APIs and functions |
| **AgentCore Identity** | Knowing who the user is, and acting for them on other services |
| **AgentCore Code Interpreter** and **AgentCore Browser** | Running code and using websites in a sandbox |
| **AgentCore Policy** | Allowing or denying tool calls by rule |
| **AgentCore Observability** | Traces and metrics for every step |
| **AgentCore Evaluations** | Measuring the quality of a live agent |

## Runtime: where the agent runs

AgentCore Runtime is serverless hosting for agents built with any framework, such as Strands Agents, LangGraph or CrewAI, and any model. Each user session runs in its own **isolated microVM**, so one session cannot see another's memory or files. Sessions can be **long-running**, up to hours, which suits agents that work through large tasks. Runtime can also host **MCP servers** and agents that talk over the **A2A** (agent-to-agent) protocol. You pay for what sessions use rather than for idle servers; check the current pricing page.

## Memory: short-term and long-term

- **Short-term memory** stores the events of a conversation (messages and tool results) so the agent can continue a session.
- **Long-term memory** uses **strategies** that extract lasting knowledge from those events in the background:
  - **semantic**: facts, such as "the customer's company has 40 employees";
  - **user preferences**, such as "prefers answers in Hindi" or "always ships to the office";
  - **summaries** of past sessions.

At the start of a new session, the agent retrieves what is relevant instead of re-reading every old conversation. Keep memory per user, and do not store secrets in it.

## Gateway: tools as MCP

AgentCore Gateway turns existing **APIs, OpenAPI specifications and AWS Lambda functions** into tools that agents reach through one **MCP** endpoint. You do not rewrite services as MCP servers. When an agent has hundreds of tools, **semantic tool search** lets it find the few that match the task, instead of loading every definition into the prompt.

## Identity: inbound and outbound

- **Inbound**: who may call the agent. AgentCore Identity validates tokens from identity providers such as Amazon Cognito, Okta or Microsoft Entra ID.
- **Outbound**: how the agent calls other services **on behalf of the user**. It holds OAuth tokens and API keys in a secure credential vault, so secrets never appear in prompts or code. An agent that reads a user's calendar uses that user's consent, not a shared admin key.

## Code Interpreter and Browser

**AgentCore Code Interpreter** runs code that the agent writes in an isolated sandbox, for calculations and data analysis. **AgentCore Browser** gives the agent a managed, isolated browser for websites that have no API. Both keep untrusted actions away from your own systems.

## Policy and Evaluations

**AgentCore Policy** applies rules written in **Cedar**, an open policy language, to tool calls that pass through the Gateway. A rule such as "refunds above 500 are denied" is enforced outside the model, so a prompt injection cannot talk its way past it. You can also draft policies in natural language and review the generated Cedar.

**AgentCore Evaluations** scores a live agent's traces with built-in evaluators (for example, whether it chose the right tool or completed the task) and your own custom evaluators, so you notice when quality drops.

## Observability

AgentCore Observability emits **OpenTelemetry** traces, metrics and logs for each session and step: model calls, tool calls, latency, token use and errors. They appear in **Amazon CloudWatch**, including its generative AI observability dashboards. Agents hosted elsewhere can send OpenTelemetry data too.

## Worked example: hosting a Strands agent on Runtime

```python
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent

app = BedrockAgentCoreApp()
agent = Agent(system_prompt="You are a helpful support assistant.")


@app.entrypoint
def invoke(payload):
    result = agent(payload.get("prompt", "Hello"))
    return {"result": str(result)}


if __name__ == "__main__":
    app.run()
```

The `BedrockAgentCoreApp` wrapper gives the agent the HTTP entry point that Runtime expects. With the `bedrock-agentcore` and `strands-agents` packages installed, the AgentCore starter toolkit can package and deploy it (`agentcore configure --entrypoint agent.py`, then `agentcore launch`) and test it (`agentcore invoke '{"prompt": "Hello"}'`). Command names can change, so check the current AgentCore documentation before you deploy.

## Try it

1. Open the **Amazon Bedrock AgentCore** console in a supported Region, such as US East (N. Virginia).
2. Browse the pages for Runtime, Memory, Gateway, Identity and Observability, and read what each one asks you to configure.
3. In a Memory resource's creation page, read the long-term strategies offered, then cancel without creating anything.
4. Clean up: nothing was created. If you deploy the worked example, delete the agent runtime and its container image afterwards.

## Exam tips

- "Host agents from any framework with session isolation and long-running sessions" points to **AgentCore Runtime**.
- "Remember user preferences across sessions" points to **AgentCore Memory** long-term strategies.
- "Expose existing APIs or Lambda functions as MCP tools" points to **AgentCore Gateway**.
- "Act on a user's behalf with OAuth, without secrets in code" points to **AgentCore Identity**; "deterministic limits on tool calls" points to **AgentCore Policy**.
- "Trace each agent step in CloudWatch" points to **AgentCore Observability**.

## Key terms

- **Session isolation**: each session runs in its own microVM.
- **Memory strategy**: a rule that extracts long-term knowledge from conversation events.
- **Semantic tool search**: finding relevant tools by meaning.
- **Cedar**: an open policy language for allow and deny rules.
- **OpenTelemetry**: an open standard for traces, metrics and logs.
