# Blast radius of agent identities with Microsoft Defender XDR and Security Exposure Management

A Copilot Studio agent answers travel questions for staff. It looks harmless. But its identity can read every mailbox through a Microsoft Graph permission someone granted during testing, it connects to a SharePoint site full of contracts, and it runs under a service principal that is Contributor on a production Azure subscription. If an attacker steers that agent with a prompt injection, all of that is in reach. That reach is the agent's **blast radius**.

## Blast radius

**Blast radius** is everything an identity could reach if it were compromised: directly, through its own permissions, and indirectly, through chained relationships such as "can authenticate as" another identity, or a role that grants access to a key vault that holds more credentials. It describes potential impact, not damage that has happened.

Microsoft Defender explains agent risk with a simple picture: **exposure** is an unlocked door, **blast radius** is what's inside, and **runtime risk** is someone trying the handle.

## Microsoft Security Exposure Management

**Microsoft Security Exposure Management**, in the Microsoft Defender portal, builds a picture of your environment from Defender, Entra, Defender for Cloud and other signals:

- **Exposure graph**: assets (nodes) such as users, agents, devices, mailboxes, cloud resources and data stores, and relationships (edges) such as "has permissions to" or "can authenticate as".
- **Attack surface map**: a visual way to explore the graph from any asset.
- **Attack paths**: chains an attacker could follow from an entry point to a critical asset.
- **Critical asset management**: classifications that mark assets as critical (for example domain controllers, privileged identities, key vaults), with a criticality level. Paths ending at critical assets rank higher.
- **Blast radius analysis**: start from one node and see what is reachable from it.

## Agents in the inventory

In the Defender portal, **Assets > AI agents** lists agents from Copilot Studio, Microsoft Foundry, Microsoft 365 and supported other platforms (**Cloud agents** tab), and local agents found on devices (**Local agents** tab). For each agent you can see:

- **Dynamic agent risk** (preview), with **Exposure level**, **Blast radius level** and **Runtime level**;
- **Blast radius indicators**, for example **Privileged Business System Access** (write access to key business systems);
- identity and authentication details, tools, MCP servers, attack-surface relationships, owners, recommendations, alerts and incidents.

Agent posture and risk are delivered through **Microsoft Agent 365** licensing; check the current requirements. The `AgentsInfo` table in advanced hunting holds the agent inventory.

## Hunting on the exposure graph

Two advanced hunting tables hold the graph: **`ExposureGraphNodes`** (one row per asset, with `NodeId`, `NodeName`, `NodeLabel`, `Categories`, `NodeProperties`) and **`ExposureGraphEdges`** (one row per relationship, with `SourceNodeId`, `TargetNodeId`, `EdgeLabel`). The KQL `make-graph` operator builds a graph in memory and `graph-match` finds paths.

```kusto
let AgentName = "travel-agent";
ExposureGraphEdges
| make-graph SourceNodeId --> TargetNodeId with ExposureGraphNodes on NodeId
| graph-match (Agent)-[path*1..3]->(Target)
    where Agent.NodeName == AgentName
      and isnotnull(Target.NodeProperties.rawData.criticalityLevel)
    project TargetName = Target.NodeName, TargetType = Target.NodeLabel, Steps = path.EdgeLabel
```

This returns every critical asset the agent can reach in up to three steps, and the relationships along the way. Node names and properties vary by tenant; list them first with `ExposureGraphNodes | summarize by NodeLabel`.

## Fix the biggest paths first

Shrink the blast radius where the paths are widest:

- **Remove permissions** the agent doesn't need, such as tenant-wide Graph permissions; replace them with narrow, scoped ones.
- **Scope connections and tools** to one site, one mailbox or one resource group.
- **Require a sponsor and access reviews** in Microsoft Entra Agent ID so someone keeps confirming the access.
- **Add Conditional Access** for agent identities, such as blocking unapproved or high-risk agents.
- Add **human approval** for impactful tool actions, which also lowers exposure.

Re-run the query or recheck the blast radius level afterwards: the indicators should clear.

## Incidents involving agents

When an agent is involved in an attack, Defender XDR correlates the alerts into an **incident**. The incident graph shows the agent, its identity, the users and resources involved, and how far the attack could spread. From the agent page, **Incidents and alerts** lists them. In the Entra admin center, an admin can disable the agent or confirm it compromised.

## Worked example

Contoso's security engineer sorts **AI agents** by **Blast radius level**. The travel agent shows *High* with the indicator **Privileged Business System Access**. The hunting query above returns three critical targets: all mailboxes (through `Mail.Read` application permission), a contracts SharePoint site, and a production subscription (through a service principal it can authenticate as). The engineer removes the Graph permission, scopes the SharePoint connection to the travel policy site, and removes the subscription role. The agent's sponsor approves the reduced access in an access review, and a Conditional Access policy blocks it if its risk turns high. A day later its blast radius level drops to *Low*.

## Try it

1. In the Microsoft Defender portal, open **Assets > AI agents** and sort by **Blast radius level**.
2. Open one agent and review its blast radius indicators and identities.
3. In **Hunting > Advanced hunting**, run `ExposureGraphEdges | summarize by EdgeLabel` to see the relationship types in your tenant.
4. Adapt the query above with an agent's name.
5. Nothing is created, so nothing needs cleaning up.

## Exam tips

- Blast radius = what's reachable if the identity is compromised, directly or through chained permissions.
- Graph hunting uses **ExposureGraphNodes** and **ExposureGraphEdges** with `make-graph` and `graph-match`.
- Agents and their risk levels are in the Defender portal under **Assets > AI agents**.
- Reduce blast radius by removing and scoping permissions; reduce exposure with Conditional Access, approval and reviews.

## Key terms

- **Exposure graph**: assets and relationships across your environment.
- **Attack path**: a chain from an entry point to a critical asset.
- **Critical asset**: an asset classified as high impact if compromised.
