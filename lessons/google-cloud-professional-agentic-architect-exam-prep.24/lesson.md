# Running multi-agent systems on Google Cloud: Agent Runtime, Agent Registry and agent policies

On your laptop, a coordinator and its specialist agents often run in one process. Then real use begins, and three requests arrive. The billing team wants to ship a fix to their agent without touching the others. Security asks which agent is allowed to issue refunds. Someone on call asks why one customer request was slow.

Each of those questions maps to a piece of Google Cloud. This page shows how the pieces fit, using a support desk with three agents as the example.

## What this is and why it matters

A multi-agent system is a set of agents that delegate work to each other. A coordinator routes requests, and specialists do focused jobs. Once these agents run in production, you need answers to five questions:

| Question | Google Cloud piece | What it gives you |
|---|---|---|
| Where does each agent run? | Agent Runtime (formerly Agent Engine) | Managed hosting, sessions, Memory Bank and scaling |
| How do agents find each other? | Agent Registry | A catalogue of agents, tools and MCP servers |
| Who is calling? | Agent Identity | An identity per agent, with its own IAM roles |
| Who may call whom? | Agent policies (with IAM) | Rules on which agent may call which |
| What actually happened? | Cloud Trace, Cloud Logging, Cloud Audit Logs | One view of a request across every agent |

If you skip these, you get a system that works in a demo but is hard to change, hard to secure and hard to debug.

## Agent Runtime: managed hosting

Agent Runtime is a managed service for hosting agents. You deploy an agent, and Google Cloud runs the servers behind it. It provides:

- **Managed hosting and endpoints.** Each deployed agent is its own resource with its own endpoint.
- **Managed sessions.** Each conversation gets a session that holds its events and state, so you don't run a session database yourself.
- **Memory Bank.** Long-term memory for facts that should outlast one conversation.
- **Scaling.** Each agent scales with its own traffic.

Agent Runtime is not the only option. Cloud Run and GKE can also host agents, and the choice between them is covered when we look at choosing a runtime for agents. Console paths and deployment commands for Agent Runtime change as the product evolves, so check the current documentation.

## Registering agents so others can discover them

When an agent is deployed, register it in **Agent Registry**. The entry describes what the agent does and how to reach it, for example through its agent card when it speaks the Agent2Agent (A2A) protocol. Registry entries can also carry versions and the policies attached to the agent.

The benefit is discovery. A coordinator looks up the billing agent in the registry instead of keeping a hard-coded address copied into its code. Teams have one catalogue to search, rather than copies of agents scattered across projects.

## One identity per agent, and policies on who may call whom

Give every agent its own **Agent Identity**, and grant each identity only the roles its tools need. When the coordinator calls the billing agent, it calls as its own identity, not as a shared service account.

An **agent policy** then answers one question for each call: may this caller reach that agent? If yes, the call goes through. If not, it is denied, and the denial is logged. The exact policy settings and where they are enforced are still evolving, so check the current Agent Registry and Agent Identity documentation.

Why not just tell an agent, in its instruction, never to call another agent? Because a clever prompt, including a prompt injection hidden in a ticket, can override an instruction. A policy check happens outside the model, so the model cannot talk its way past it.

## Observing one request end to end

One customer request might pass through three agents and a dozen model and tool calls. To see it as one story:

- Send OpenTelemetry traces from your agents to **Cloud Trace**, so the spans from every agent join into a single trace. Each model call and each tool call is a span, so you can see which agent and which step took the time.
- Use **Cloud Logging** for structured logs and **Cloud Audit Logs** for actions taken on Google Cloud resources. Each entry records the identity that acted. Separate identities make these logs readable, because you can tell agents apart.

For a service account identity, this command lists its recent audit log entries:

```bash
gcloud logging read 'protoPayload.authenticationInfo.principalEmail="billing-agent@my-project.iam.gserviceaccount.com"' --limit=10 --freshness=1d
```

## Keeping each agent independently deployable

Compare two designs:

| All agents in one deployment | Each agent deployed on its own |
|---|---|
| One change redeploys everything | Teams ship on their own schedule |
| One identity for all agents | An identity per agent |
| Callers depend on internals | Callers depend on a stable contract |

The contract is what callers rely on: the agent card and the inputs the agent accepts. Keep it stable. When it must change, publish a new version in the registry and let callers move across when they are ready.

## Worked example: a support desk with three specialists

A support desk has a coordinator, a billing agent and a technical agent. Each is deployed separately on Agent Runtime, each has its own identity, and each is registered in Agent Registry.

- The policy lets the coordinator call the billing agent and the technical agent. That is the normal path for a customer request.
- The technical agent may not call the billing agent directly. If a prompt injection tricks it into trying, the call is refused and the denial is logged.
- Only the billing agent's identity holds the role that reaches the refund tool. A hijacked technical agent cannot issue refunds, because its identity has no access.
- When a refund request is slow, one trace in Cloud Trace shows the coordinator span, the billing agent span and the refund tool span.

## Try it

Creating service accounts is free. This exercise plans identities for the support desk.

1. Open Cloud Shell in your lab project.
2. Create one identity per agent:

```bash
for sa in coordinator-agent billing-agent technical-agent; do
  gcloud iam service-accounts create "${sa}" --display-name="${sa}"
done
```

3. List them. You should see three email addresses ending in `iam.gserviceaccount.com`:

```bash
gcloud iam service-accounts list --format="value(email)"
```

4. On paper, write a call table: for each agent, which agents it may call and which tools its identity needs. Check that no agent other than billing can reach a refund tool.
5. Clean up by deleting the three service accounts:

```bash
PROJECT_ID=$(gcloud config get-value project)
for sa in coordinator-agent billing-agent technical-agent; do
  gcloud iam service-accounts delete "${sa}@${PROJECT_ID}.iam.gserviceaccount.com" --quiet
done
```

## Exam tips

- When a scenario says one agent must never call another, look for per-agent identities plus a policy, not an instruction in the prompt.
- Agent Runtime was formerly Agent Engine. Expect both names, and remember it manages hosting, sessions, Memory Bank and scaling.
- If teams need to find and reuse agents across projects, the answer points to Agent Registry, not shared code copies or hard-coded addresses.
- For a slow multi-agent request, the answer is an end-to-end trace in Cloud Trace, not reading each agent's logs one by one.
- Prefer designs where each agent deploys, scales and versions independently behind a stable contract.

## Key terms

- **Agent Runtime**: managed hosting for agents on Google Cloud, formerly Agent Engine.
- **Agent Registry**: a catalogue of agents, tools and MCP servers that others can discover.
- **Agent Identity**: an identity for one agent, granted its own IAM roles.
- **Agent policy**: a rule that decides which agent may call which.
- **Trace and span**: a trace is one request end to end; a span is one step inside it, such as a model or tool call.
- **Contract**: what callers rely on, such as the agent card and accepted inputs.
