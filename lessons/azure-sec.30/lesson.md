# Microsoft Entra Agent ID: agent identities, blueprints, sponsors and managing access

An auditor asks a simple question: "Which AI agents can read your finance SharePoint site, and who is responsible for each one?" Your tenant has agents built in Copilot Studio by business users, agents in Microsoft Foundry built by developers, and a few that run on schedules. Some use a shared app registration with a client secret. Nobody can answer quickly. **Microsoft Entra Agent ID** gives every agent its own identity, so it can be known, owned, governed and audited.

## Why agents need their own identities

An agent decides and acts by itself, using tools. It may act **autonomously** with its own permissions, or **on behalf of a user** with delegated permissions. Either way you need to:

- tell agent activity apart from people and ordinary apps in the logs;
- give each agent right-sized access, and keep it away from the most critical roles;
- manage agents that are created and deleted far more often than normal apps.

App registrations and managed identities weren't designed for that pace or for a human sponsor model, so Entra has a separate identity type.

## The building blocks

| Object | What it is |
|---|---|
| **Agent identity** | A distinct identity type in Entra ID (a special kind of service principal) that an agent uses to get tokens. It doesn't use passwords or MFA. |
| **Agent identity blueprint** | The parent template from which agent identities are created. It holds the credentials and configuration, and disabling it blocks all its agents. |
| **Agent's user account** (agent user) | An optional user account paired one-to-one with an agent identity, for agents that must look like a user: a mailbox, Teams chat, group membership. |

Compare with the identities you already know:

| | App registration | Managed identity | Agent identity |
|---|---|---|---|
| Built for | Long-lived apps | Azure resources | AI agents, many and short-lived |
| Created by | Developers | Azure | Agent platforms, from a blueprint |
| Human accountable | Owners | None | Owners **and a sponsor** |
| Logs | Service principal sign-ins | Managed identity sign-ins | Marked as agent sign-ins |

## Where agent identities come from

You rarely create them by hand. Platforms create them:

- **Copilot Studio** creates an agent identity for each new agent and records its maker as the sponsor.
- **Microsoft Foundry** creates a default blueprint and agent identity for a project when the first agent is created; publishing an agent gives it a dedicated identity.
- Microsoft agents such as the Conditional Access optimization agent get one too, and third-party agents can be connected.

To see them, open the **Microsoft Entra admin center** > **Entra ID** > **Agents** > **Agent identities** (and **Agent blueprints**). The wider agent inventory, including agents without an Entra identity, is converging into the **Microsoft Agent 365** registry.

## Owners and sponsors

- **Owners** handle technical administration.
- A **sponsor** is the human accountable for the agent's purpose and lifecycle decisions. Every agent should have one.
- If a sponsor leaves, sponsorship passes to their manager automatically, and **Lifecycle Workflows** can email managers and cosponsors when sponsors move or leave.

## Managing access

Treat agent access like any privileged access:

- **Permissions and consent**: grant only the Microsoft Graph permissions, Azure roles or app roles the task needs. Blueprints can pass inheritable delegated permissions to their agents; start with an enumerated list, not all scopes.
- **Access packages** in entitlement management can grant agents group memberships, API permissions and Entra roles, with expiry. The agent, its sponsor or an admin can request them, and sponsors are told before assignments expire.
- **Access reviews** let sponsors confirm the agent still needs its access.
- **Disable** an agent identity to stop it getting tokens at once. Disabling a blueprint blocks every agent made from it. Conditional Access can block agents tenant-wide.

Roles: **Agent ID Administrator** (or Cloud Application Administrator) manages agent identities; **Agent ID Developer** creates blueprints; owners can manage their own agents.

## Logs

- **Sign-in logs** (Entra ID > Monitoring & health > Sign-in logs) can be filtered by **Agent type** (agent identity, agent ID user, blueprint) and **Is Agent**.
- **Audit logs** record agent events under the base type, for example "Create service principal" for a new agent identity.

## Licensing

Agent ID itself is available to all Microsoft Entra customers. Extending security features such as Conditional Access, ID Protection and governance to agents needs **Microsoft Agent 365** licensing (included in Microsoft 365 E7, or an add-on) together with the matching Entra licence. Check the current requirements.

## Worked example

Contoso's finance team built an invoice agent in Copilot Studio. In **Agent identities**, the security engineer filters for agents with no sponsor and finds it, sponsored by a maker who has since changed teams; sponsorship moved to her manager. The agent holds a Microsoft Graph permission to read all sites. The engineer creates an access package that grants read access to one finance site group, valid for 90 days, assigns it with the sponsor's approval, removes the broad permission, and schedules a quarterly access review. Sign-in logs filtered to **Is Agent = Yes** confirm the agent now touches only that site.

## Try it

1. Sign in to the Microsoft Entra admin center with a role that can read agents.
2. Go to **Entra ID > Agents > Agent identities** and add the **Owners and Sponsors** column.
3. Open one agent and review its permissions and sign-in logs.
4. In **Sign-in logs**, filter **Is Agent** to **Yes**.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- Agent identity = the agent's own identity; blueprint = the template and parent; agent user = a paired user account when the agent must act like a user.
- Every agent should have a **sponsor**: the human accountable for it.
- To stop one agent now: **disable** its agent identity; to stop a whole family: disable the **blueprint**.
- Time-limited access for agents: **access packages** and **access reviews** in entitlement management.

## Key terms

- **Sponsor**: the person accountable for an agent's purpose and lifecycle.
- **Inheritable permissions**: delegated permissions a blueprint passes to its agents.
- **Agent 365**: Microsoft's control plane and licence for managing agents.
