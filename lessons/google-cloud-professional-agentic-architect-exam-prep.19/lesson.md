# Agent Registry and Skill Registry: discovering and reusing capabilities

Three teams in your company each build a tool that looks up an order. One team fixes a bug in theirs. The other two copies keep the bug, and nobody outside those teams knows the copies exist. When the security team asks which agents can read customer data, there is no list to check.

Agent Registry and Skill Registry solve this problem. They give your organisation one place to find agent capabilities, and one place to control them.

## What they are and why they matter

**Agent Registry** is a catalogue of agentic capabilities for your whole organisation: agents, tools and MCP servers. Think of it as one shared list that every team can search.

**Skill Registry** is a catalogue of skills that teams share across agents.

Both registries do two jobs:

- **Discovery**: a team looking for a capability finds the existing one instead of building or copying it.
- **Governance**: because every capability is listed once, you can attach policies to it, audit who uses it, and change or retire it in one place.

These products are new and still changing. Check the current Google Cloud documentation for console paths, commands and the exact fields an entry holds.

## What goes into Agent Registry

- **Agents**: for example, an ADK (Agent Development Kit) agent your team deployed to Agent Runtime or Cloud Run.
- **Tools**: capabilities an agent calls, such as a help-centre search tool.
- **MCP servers**: servers that expose tools to agents through the Model Context Protocol (MCP).

A useful entry tells a reader four things:

- what the capability does
- who owns it
- which version is current
- how to connect to it

## Prebuilt and custom capabilities

Entries come in two kinds.

| | Prebuilt | Custom |
|---|---|---|
| Who provides it | Google Cloud | Your teams |
| Examples | Google Cloud MCP servers for managed services | Your own agents, a Cloud Run API in front of a system of record, a remote MCP server for a SaaS tool |
| Who maintains it | Maintained for you | Your team owns the fixes |

### Versions

With custom capabilities, publish each release as a new version. Consumers can then pin a version, test the next one, and move when they are ready, instead of breaking on every change. Mark old versions as deprecated before you retire them, so consumers have time to move.

## Skill Registry: sharing skills across agents

A **skill** is a package of instructions, and often scripts, that an agent loads when a task needs it. Summarising a support ticket in your house style is a good example.

Because the agent loads a skill only when it is relevant, the agent's main instruction stays short.

Skill Registry is where teams share skills across agents. You publish a skill once, and other agents, including coding agents, can find and use it. When the skill improves, everyone who uses it gets the improvement, instead of each team patching its own copy. Agents CLI is one of the tools you use to configure skills for an agent.

## Policies on registered capabilities

A catalogue alone only helps people find things. Governance comes from the policies you attach to registered capabilities. Typical questions a policy answers:

- Who may publish a capability?
- Which agents may use a given tool or MCP server?
- Which models is an agent allowed to call?

The registry works together with other controls:

| Control | Its job |
|---|---|
| Agent Identity | Says who the agent is, so IAM can grant it roles |
| Agent Gateway | Enforces and monitors traffic between agents, tools and models |
| Model Armor | Screens prompts and responses |
| Cloud Audit Logs | Record what each identity did |

A listing in the registry does not replace permissions. The agent still calls a tool with its own identity, and IAM still checks that access. The exact policy options change as these products evolve, so check the current documentation before you design around one.

## Why discovery plus governance beats scattered copies

| Scattered copies | Registered capability |
|---|---|
| A fix reaches only the copy that was fixed | One source, so a fix reaches every user |
| No list of who uses what | One inventory for security teams to audit |
| Hard to retire or revoke | Retire or restrict in one place |
| Each team re-invents the tool | Teams find and reuse what exists |

## Worked example

The support team built a help-centre search tool for its support-desk agent. They publish version two of it to Agent Registry, with an owner, a description and a policy. The policy allows agents in the customer service folder to use it.

Later, the billing team builds a new agent. Before writing any code, they search the registry and find the help search tool. The entry tells them the owner, the version and the policy.

The billing agent calls the tool with its own identity, so access is still checked by IAM and every call shows up in the audit logs. It also loads the ticket summary skill from Skill Registry, so both agents write summaries the same way.

Result: one tool, one skill, two agents, one place to fix or restrict them.

## Try it

1. Open the Google Cloud console in your lab project.
2. In the search bar at the top, type `Agent Registry`. If the product is available to your project, open it and browse the catalogue. Note which entries are prebuilt and which are custom. Do not register anything.
3. If it is not available, open the Agent Registry overview page in the current Google Cloud documentation and read which kinds of capability it lists.
4. On paper, write registry entries for your support-desk agent: the agent itself, the `get_ticket_status` tool and the help-centre retrieval tool. For each, write the owner, the version, a one-line description and which agents may use it.
5. Write one skill your agents could share through Skill Registry, such as a ticket summary skill.
6. Clean up: nothing was created, so there is nothing to delete.

## Exam tips

- When a scenario describes duplicate tools across teams, or teams that cannot find what exists, think **Agent Registry**.
- When the need is sharing packaged instructions across many agents, think **Skill Registry**.
- A registry is a governance surface: inventory plus policies. It pairs with Agent Identity (who), Agent Gateway (traffic) and Model Armor (content).
- A registry listing is not a permission. Access still depends on the agent's identity and its IAM roles.
- For custom capabilities, expect answers that publish versions and let consumers pin them.

## Key terms

- **Agent Registry**: an organisation-wide catalogue of agents, tools and MCP servers.
- **Skill Registry**: a catalogue for sharing skills across agents.
- **Skill**: a package of instructions, and often scripts, an agent loads when relevant.
- **Prebuilt capability**: provided and maintained by Google Cloud.
- **Custom capability**: built and maintained by your teams.
- **Policy**: a rule attached to a registered capability, such as who may publish or use it.
