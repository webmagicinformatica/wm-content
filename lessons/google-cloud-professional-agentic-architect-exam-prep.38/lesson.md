# Governance at scale: Agent Registry, policies and audit

Your company started with one support agent. A year later, five teams run dozens of agents, and nobody can say which ones can read customer data. Each agent calls tools, reads data and talks to models. A forgotten agent is not just clutter. It is a live risk with real access.

Governance answers three questions for every agent: what exists, what it is allowed to do, and what it actually did. This page shows how Agent Registry, policies, identity propagation and Cloud Audit Logs answer those questions together, and how they fit into one lifecycle.

## Why governance matters when agents multiply

One agent is easy to watch. Governance becomes a problem when agents spread across teams, projects and environments. At that point you need:

- **One view** of every agent, tool and model in use
- **Shared rules** that are enforced for all agents, not just written down
- **A record** of what each agent did, and on whose behalf

## Inventory: Agent Registry

Agent Registry is a catalogue of the agents, tools and MCP (Model Context Protocol) servers in your organisation. For each entry, record at least:

- the **owner** (a team that can answer questions about it)
- the **version**
- the **model** it uses
- the **identity** it runs as (its Agent Identity or service account)
- the tools and data it can reach

Policies can be attached to registered capabilities. That is what turns a list into a control point, instead of copies scattered across projects. Console paths and fields for Agent Registry are new and may change, so check the current documentation.

## Policy enforcement

Decide two things and enforce them centrally:

1. **Who may publish.** Only approved teams should be able to register an agent or a tool that others can call. IAM (Identity and Access Management) roles on the registry control this; check the current documentation for the role names.
2. **Which tools and models are allowed.** Teams choose freely from an approved set. An unapproved SaaS (software as a service) tool or model is refused.

Enforce rules in more than one place:

- **IAM** controls who can do what.
- **Agent Gateway** checks which destinations each agent may reach, and logs the traffic.
- **Model Armor** templates can be required on every agent that takes user input, so screening is a standard, not an option.

An instruction in a prompt is not a policy. A model can ignore it, and a prompt injection can override it. A policy at the gateway is checked on every call.

## Secure data access and identity propagation

Policies decide what an agent may do. **Identity propagation** decides whose permissions it uses when it touches data. Follow one request:

1. A signed-in user asks the support agent about their own order.
2. The agent calls a tool through Agent Gateway. The user's identity travels with the call, alongside the agent's own identity.
3. The gateway checks policy: is this agent allowed to call this tool, for this user?
4. The tool reads the data with the user's own permissions, so the agent can never return records the user could not see.

Without this, an agent with broad access becomes a **confused deputy**: it fetches data for anyone who asks, using permissions that were meant for itself. Agent Registry records which identity each agent uses, and Agent Gateway carries and checks identity on the traffic.

## Audit: Cloud Audit Logs and reviews

Cloud Audit Logs record who did what in your project:

- **Admin Activity** logs (for example, role changes) are always written. You cannot turn them off.
- **Data Access** logs are off by default for most services, so turn on the ones you need. They can add logging cost, so check the current pricing page before you enable them widely.

A regular review of audit entries, per agent, is where you spot access that nobody approved.

## The governance lifecycle

| Stage | Question | Google Cloud control |
|---|---|---|
| Register | What is it, who owns it, what identity does it use? | Agent Registry entry |
| Review | Does it behave well and safely? | Evaluation results, security checks, Model Armor template |
| Approve | May others call it? | Publish policy and IAM |
| Monitor | What is it doing now? | Agent Gateway, Cloud Logging, Cloud Trace, Cloud Audit Logs |
| Retire | Is anything left holding access? | Remove the registry entry, revoke roles, delete the deployment |

Approval is a policy decision, not a chat message. Retiring is the stage teams skip most often: a removed agent whose identity still holds roles is an open door.

## Worked example: reviewing the support-desk agent

Suppose the support-desk agent runs as the service account `support-agent@agent-lab-ab.iam.gserviceaccount.com`. To review what it did in the last seven days:

```bash
gcloud config set project agent-lab-ab

gcloud logging read \
  'logName:"cloudaudit.googleapis.com" AND protoPayload.authenticationInfo.principalEmail="support-agent@agent-lab-ab.iam.gserviceaccount.com"' \
  --freshness=7d --limit=10 \
  --format='table(timestamp, protoPayload.methodName)'
```

The output is a table with the time and the method called for each action. If the agent runs as an Agent Identity principal instead, check the documentation for the principal format that appears in the logs, and use that in the filter.

## Try it

1. In your lab project, open **Logging > Logs Explorer** in the console.
2. Paste only the filter (the part inside the single quotes) into the query box, replacing the email with your agent's service account, or with your own account if you have no agent identity yet. Set the time range to the last 7 days and click **Run query**. The `--freshness`, `--limit` and `--format` flags belong to `gcloud logging read`, not to Logs Explorer.
3. Open one entry and find `protoPayload.methodName` and `protoPayload.authenticationInfo`.
4. Open **IAM & Admin > Audit Logs** and see which Data Access logs are enabled. Do not enable new ones for this exercise, because they can add logging cost.
5. Write a short inventory entry for the support-desk agent: owner, identity, model, tools, data, Model Armor template and lifecycle stage.
6. Nothing was created in the project, so there is nothing to clean up.

## Exam tips

- When a scenario asks how to stop agents using an unapproved tool or model, choose a central policy (registry, gateway, IAM) over a prompt instruction.
- When an agent must only return data the user may see, look for identity propagation: the tool acts with the user's permissions.
- Admin Activity audit logs are always on; Data Access logs usually need to be enabled.
- Retiring an agent means revoking its identity's access too, not just deleting the deployment.
- "Discover and reuse across teams with controls" points to Agent Registry, not copies in each project.

## Key terms

- **Agent Registry**: a catalogue of agents, tools and MCP servers, with policies attached.
- **Agent Gateway**: a control point for traffic between agents, tools and models.
- **Identity propagation**: passing the user's identity from agent to tool so data access uses the user's permissions.
- **Confused deputy**: an agent that misuses its own broad access on behalf of someone who should not have it.
- **Cloud Audit Logs**: Google Cloud's record of administrative actions and data access.
