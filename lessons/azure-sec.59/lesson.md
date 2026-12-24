# Security Copilot plugins, Microsoft agents and Security Store agents

Your SOC gets 300 user-reported phishing emails a week, and most of them are harmless. Your identity team never has time to check which users fall outside your Conditional Access policies. **Microsoft Security Copilot** can help with both, but only through what it is connected to. **Plugins** decide what data and tools it can reach; **agents** run whole tasks on a trigger; and the **Microsoft Security Store** is where you find more of both.

## Plugins

A **plugin** gives Security Copilot access to a service's data or actions.

- **Microsoft plugins** (preinstalled): Microsoft Defender XDR, Microsoft Sentinel, Microsoft Entra, Microsoft Intune, Microsoft Purview, Microsoft Defender External Attack Surface Management, Azure Firewall, Azure Web Application Firewall, Microsoft Threat Intelligence and others. Some need **Set up** per user, such as choosing the Sentinel workspace.
- **Non-Microsoft plugins**: from partners such as ServiceNow or other security vendors.
- **Custom plugins** you build:
  - **API**: an OpenAPI specification for a REST API.
  - **GPT**: a prompt with instructions for the language model.
  - **KQL**: a saved KQL query against Defender XDR, Sentinel or Azure Data Explorer.
  - **MCP**: tools from a Model Context Protocol server, used by custom agents.

**Who may add them**: in owner settings, a **Copilot owner** decides whether contributors can add custom plugins for themselves and whether anyone other than owners can publish them for the whole tenant. Preinstalled plugins can be made available or restricted by owners.

Every plugin still works **on behalf of the user**: a plugin returns only what the signed-in user (or the agent's identity) can access.

## Promptbooks and the source manager

- A **promptbook** is a saved sequence of prompts, such as "Incident investigation" or "Vulnerability impact assessment", that you run with one input.
- The **Sources** button (source manager) in a session lets you turn plugins **on or off** for your prompts, so Copilot uses the sources you trust for that task.

## Microsoft agents

An **agent** runs a task on a **trigger** (a schedule, an event such as a new alert, or on demand), uses plugins, keeps a record of its activity and learns from your **feedback**. Examples:

| Product | Agent | What it does |
|---|---|---|
| Microsoft Defender | **Phishing Triage Agent** | Classifies user-reported phishing as a true or false positive, with its reasoning; extended in preview as the Security Alert Triage Agent |
| Microsoft Entra | **Conditional Access Optimization Agent** | Finds users and apps not covered by policies and suggests fixes |
| Microsoft Intune | **Vulnerability Remediation Agent** | Prioritizes vulnerabilities and suggests remediation steps |
| Microsoft Purview | **Triage Agent** in Insider Risk Management, **Alert Triage Agent** in DLP (preview) | Sort alerts by risk so analysts start with the important ones |

### Setting up an agent

1. **Find it** in Security Copilot under **Agents**, or in the product portal.
2. **Choose an identity**: a new **agent identity** created with **Microsoft Entra Agent ID** (for Microsoft-built agents), or an existing **user account**, whose permissions the agent then inherits. Some agents run as the admin who turned them on, and that authorization must be renewed.
3. **Grant permissions**: only what the agent needs, for example Security Reader plus read access to the relevant data.
4. **Set the trigger** and any options, then review its results and give **feedback** (for example, "this verdict was wrong because..."). Agents use **SCUs** from your capacity.

Setting up an agent usually needs an admin role, such as **Security Administrator** for Defender agents.

## Microsoft Security Store

The **Microsoft Security Store** is a catalogue of **partner agents** and **SaaS security solutions**, reachable from Security Copilot and from the Defender portal (**Content management > Security Store**). You buy partner offers through your **Azure subscription**, with Azure Marketplace billing; you need **Contributor** or **Owner** on that subscription. After purchase, the agent appears under **Agents > Ready for setup**.

## Governance

- Prefer **agent identities** over personal accounts, so access is scoped and easy to review.
- Apply **least privilege**: grant each agent only the roles its task needs.
- **Review activity**: each agent's run history, plus Security Copilot records in Microsoft Purview Audit.
- **Turn off or remove** agents you no longer use; they consume SCUs.
- Control **custom plugins** through owner settings.

## Worked example

Contoso turns on two Microsoft agents.

1. **Phishing Triage Agent** in Defender: set up by a Security Administrator with a new agent identity, granted the permissions the agent lists. It runs on every user-reported email. After two weeks, analysts' feedback reduces its false negatives.
2. **Conditional Access Optimization Agent** in Entra: runs daily and finds 40 new users missing from the MFA policy; an admin reviews and applies its suggestion.
3. A partner agent from the Security Store enriches incidents with the partner's threat data; the Azure subscription owner approves the purchase.
4. Owners allow contributors to add personal KQL plugins but not to publish to the tenant. Each month they review agent run history and SCU use, and turn off an agent nobody reads.

## Try it

1. In Security Copilot, open a session and select **Sources** to see which plugins are on.
2. Open **Agents** and read the setup requirements of one Microsoft agent (identity, permissions, trigger).
3. Optional: create a personal KQL plugin with one simple query and run it.
4. Clean up: delete the custom plugin and leave any agent you didn't need turned off.

## Exam tips

- **Plugins** give Copilot reach; they act with the **user's** (or agent's) permissions.
- Custom plugin types: **API**, **GPT**, **KQL** (and MCP tools); **owners** control who can add or publish them.
- Agents need an **identity** (Entra Agent ID or a user account), **permissions**, a **trigger**, and feedback; they consume **SCUs**.
- Partner agents come from the **Microsoft Security Store**, bought through an Azure subscription.

## Key terms

- **Promptbook**: a saved sequence of prompts.
- **Agent identity**: an Entra Agent ID used by an agent instead of a person's account.
- **Microsoft Security Store**: the catalogue of partner agents and security SaaS.
