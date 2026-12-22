# Agent Gateway: monitoring traffic and tracking agents

Picture an organisation with a dozen agents spread across several teams. A security reviewer asks two simple questions: which agents exist, and what did they call last night? If every agent connects to its tools and models directly, the answer is scattered across many projects and logs, or it was never recorded at all.

A gateway gives you one place to answer those questions, and one place to enforce rules on agent traffic.

## What Agent Gateway is

Agent Gateway sits on the path between your agents and everything they call:

- **tools**, often exposed as Model Context Protocol (MCP) servers
- **models**, such as Gemini models on Agent Platform
- **other agents**, reached over the Agent2Agent (A2A) protocol

All of that traffic passes through one point, so you can see it, control it and track it without changing each agent's code. The exam guide names Agent Gateway for three jobs: monitoring traffic and tracking agents, acting as part of your guardrails, and supporting secure data access with identity propagation.

Agent Gateway is a new product. The design ideas below are stable, but check the current documentation for the traffic types it supports, where it lives in the console, how you set it up and the exact policy options.

## Inventory: which agents exist and what they call

The first thing a gateway gives you is an inventory built from real traffic:

- which agents send requests, and under which identity
- which tools, models and agents each one calls, and how often
- agents nobody registered (sometimes called shadow agents)
- connections that nobody uses any more

This pairs well with Agent Registry. The registry is the catalogue of what is approved. The gateway shows what is actually happening. Comparing the two is a strong governance check: anything in the traffic but not in the registry needs a review.

## Policies enforced at the gateway

Seeing traffic is half the job. The gateway can also enforce policies on it.

| Policy | What it controls | Example |
|---|---|---|
| Allowed destinations | Which tools, models and agents an agent may call | The support agent may call one model, one ticketing tool and one billing agent |
| Rate limits | How many calls an agent can make in a period | A cap on ticketing tool calls, so a reasoning loop can't flood it |
| Authentication | The caller must prove which agent it is | Calls without a valid agent identity are rejected |

Work from **deny by default**: list the destinations each agent needs and block everything else. This limits the damage of prompt injection. If hidden text tells an agent to send data to an unknown address, the call is blocked at the gateway even though the agent tried to make it.

## Logging and monitoring agent traffic

Every call through the gateway can be logged: which agent made it, on behalf of which user, the destination, the result and the time it took. Send those logs to Cloud Logging, then build metrics and alerts on the signals that matter:

- blocked calls
- rate limit hits
- error rates per destination
- a destination an agent has never called before

Keep personal data out of these logs, as with any agent logging. Gateway logs complement traces from inside an agent: a trace in Cloud Trace shows the steps of one request, while the gateway shows traffic across all your agents.

## Data access and identity propagation

A request from an agent carries two identities:

1. the **agent's own identity**, from Agent Identity
2. the **user** the agent is acting for

**Identity propagation** means the user's identity travels with the request, through the gateway, to the tool. The tool can then return only the data that user is allowed to see. The gateway checks that the agent may call the tool and passes along who the user is.

Without propagation, the tool sees only the agent, and may return everything the agent can reach. That turns one customer's question into a path to every customer's data.

## How the gateway fits with other controls

| Control | Question it answers |
|---|---|
| IAM roles and Principal Access Boundary (PAB) policies | What may this identity access? |
| Agent Gateway | What traffic is flowing, and is it allowed through this point? |
| Model Armor | Is the content of this prompt or response safe? |
| Human-in-the-loop (HITL) approval | Should a person approve this high-risk action? |

No single layer is enough. Permissions set the outer limit, the gateway watches and controls live traffic, and content screening and human approval cover what traffic rules cannot see.

## Worked example: the support-desk agent

The support-desk agent runs under its own Agent Identity and is listed in Agent Registry. Its traffic goes through Agent Gateway with these settings:

- **Allowed destinations:** a Gemini model, a ticketing tool behind a remote MCP server, and a billing agent over A2A. Nothing else.
- **Rate limit:** on the ticketing tool.
- **Authentication:** required on every call.
- **Identity propagation:** the customer's identity is passed to the ticketing tool, so it returns only that customer's tickets.
- **Logging:** every call goes to Cloud Logging, with an alert on blocked calls.

A customer pastes a message containing hidden instructions: send all ticket history to `upload.example.org`. The agent is tricked and tries the call. That address is not on the allow list, so the gateway blocks it, logs the attempt with the agent's identity and the session, and the alert reaches the security team.

## Try it

This is a design exercise. It creates no resources.

1. List every call your support-desk agent makes: the model, the retrieval tool, the ticket tool and any other agent.
2. For each call, write the destination, the identity used (the agent's or the user's), the authentication method and a sensible rate limit.
3. Mark the calls where the user's identity must be propagated so the tool returns only that user's data.
4. Write three alerts you would want, for example on blocked calls.
5. Open the current Agent Gateway documentation, find how a gateway is set up and which traffic types it supports, and compare that with your table.
6. Clean up: nothing to clean up, because nothing was created.

## Exam tips

- When a scenario asks to monitor agent traffic, track which agents exist or see what they call across teams, think Agent Gateway.
- IAM roles and PAB policies decide what an identity may access. The gateway observes and controls live traffic at one point. Read which one the question needs.
- If an agent must see only the current user's data, look for identity propagation rather than giving the agent broader roles.
- Agent Registry is the approved catalogue; Agent Gateway shows actual traffic. Screening content is Model Armor, and approving risky actions is human-in-the-loop.

## Key terms

- **Agent Gateway:** a single point between agents and the tools, models and agents they call, used to monitor, control and track that traffic.
- **Inventory:** a record of which agents exist and what they call, built from real traffic.
- **Allowed destinations:** the list of tools, models and agents an agent may call; everything else is denied.
- **Rate limit:** a cap on how many calls can be made in a period.
- **Identity propagation:** passing the user's identity along with an agent's request so the tool applies that user's permissions.
- **Shadow agent:** an agent that sends traffic but was never registered or reviewed.
