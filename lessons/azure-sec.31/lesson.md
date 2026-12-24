# Conditional Access for agent identities and risk-based protection for agents

A scheduled agent that normally reads one HR site starts requesting tokens for Microsoft Graph at three in the morning, hundreds of times, for resources it has never touched. Its permissions haven't changed, so nothing stops it. With **Conditional Access for agents**, Microsoft Entra ID can refuse to issue that agent a token, based on who the agent is, what it's asking for, and how risky it looks.

## When Conditional Access runs for agents

Conditional Access is evaluated when **Microsoft Entra ID issues or refreshes an access token**. Every token has a **subject** (who it's for) and an **audience** (the resource). For agents, the subject depends on the access pattern:

| Agent access pattern | Token subject | Policy targets |
|---|---|---|
| On behalf of a signed-in user (delegated) | The user | The **user** (user policies) |
| Autonomous, with its own identity (app-only) | The **agent identity** | Agent identities or blueprints |
| Through its own user account | The **agent's user account** | **Agent users** |

Create separate policies for each subject. A policy for agent identities doesn't cover the agent's user account, and policies scoped to "Users" don't cover agent users.

Limits to know:

- Policies don't apply when a **blueprint** gets a token only to create agent identities.
- Conditional Access protects only Entra-protected resources. An agent that uses an **API key** bypasses it entirely, which is one more reason to move agents to Entra authentication.
- It doesn't apply when security defaults are on.

## Targeting agents

In **Entra ID > Conditional Access > Policies > New policy**, under **Users, agents or workload identities**, set **What does this policy apply to?** to **Agents**. Then include or exclude:

- **All agent identities**;
- **Select individual agent identities** (agent identities or agent blueprint principals, with the object picker; a blueprint covers every agent created from it, including future ones);
- **Select agent identities based on attributes**, using **custom security attributes** such as `AgentApprovalStatus = HR_Approved`;
- **All agent users** or specific agent users.

**Target resources** can be **All resources** or specific apps, which can also be selected by custom security attributes.

## Controls

Agent identities can't do multifactor authentication, so for autonomous agents the grant control is **Block**. Policies for agents' user accounts can also require a **compliant device** or **compliant network** when the agent runs on a managed endpoint. Policies for assistive agents (acting for a user) are in preview.

## Three common policies

1. **Allow only approved agents**: include all agent identities, exclude approved ones (by attribute or by picker), target all resources, grant **Block**.
2. **Block agents from sensitive resources**: include all agent identities, target resources tagged, say, `Department = Finance`, exclude the agents approved for finance, **Block**.
3. **Block risky agents**: include all agent identities, condition **Agent risk (Preview)** set to **High** (and Medium if you choose), **Block**.

Always create them in **Report-only** first, check the results, then switch to **On**.

## Agent risk from ID Protection

**Microsoft Entra ID Protection** watches agent identities for unusual behaviour, such as access to unfamiliar resources, sign-in spikes and failed access attempts. Admins use the **Risky Agents** report (Security Administrator, Security Operator or Security Reader) to:

- **Confirm compromise**, which sets risk to High and triggers risk-based block policies;
- **Confirm safe** or **dismiss** risk;
- **Disable** the agent.

Agent risk is in preview and needs Entra ID P2 during the preview.

## Testing and monitoring

- **Report-only mode** shows what a policy would have done without blocking anything.
- **Sign-in logs** in Entra ID > Monitoring & health > Sign-in logs can be filtered by **Is Agent = Yes** and **Agent type**, and each entry shows which Conditional Access policies applied.

## Licensing

Conditional Access for agents needs **Microsoft 365 E7**, or a **Microsoft Agent 365** licence with at least **Entra ID P1** (or Microsoft 365 E3). Risk-based agent policies also need **Entra ID P2** (or E5). The role to create policies is **Conditional Access Administrator**. Parts of this area are in preview and change often; check the current documentation.

## Worked example

Contoso's security engineer creates the attribute set `AgentAttributes` with `AgentApprovalStatus` and tags reviewed agents `IT_Approved`. Policy **CA-Agents-ApprovedOnly** includes all agent identities, excludes those with `IT_Approved`, targets all resources and blocks; it runs in report-only for a week. The sign-in logs show two unreviewed agents would have been blocked: one is retired, the other reviewed and tagged. The policy goes **On**. A second policy, **CA-Agents-BlockHighRisk**, blocks agents at high risk. When the scheduled HR agent starts its night-time spike, ID Protection raises its risk, the analyst confirms compromise, and the next token request is refused.

## Try it

1. In the Entra admin center, go to **Entra ID > Conditional Access > Policies > New policy**.
2. Name it `Test - block risky agents`; apply it to **Agents > All agent identities**.
3. Target **All resources**; under **Conditions**, set **Agent risk** to **High**; grant **Block**.
4. Set **Enable policy** to **Report-only** and create it.
5. Clean up: delete the policy when you've finished.

## Exam tips

- Conditional Access for agents is evaluated at **token issuance or refresh**.
- Autonomous agents can't satisfy MFA: the control is **Block**; use exclusions or attributes to allow approved agents.
- Blocking risky agents: **Agent risk** condition from **ID Protection**, set to High.
- Test with **report-only** and sign-in logs filtered to agents.

## Key terms

- **Agent risk**: ID Protection's estimate that an agent identity is compromised.
- **Custom security attributes**: admin-defined labels used to target agents and resources at scale.
- **Report-only**: a policy state that logs results without enforcing them.
