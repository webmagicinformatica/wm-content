# Automation rules and playbooks in Microsoft Sentinel

It is 2 a.m. An incident arrives: a user signed in from two countries ten minutes apart, then created an inbox rule forwarding mail outside the company. Your on-call analyst wakes up 40 minutes later. By then the mailbox has leaked. With **automation rules** and **playbooks**, Microsoft Sentinel can assign the incident, disable the account and tell the team within a minute, before anyone opens a laptop.

## Automation rules

An automation rule has three parts.

**Triggers**
- **When incident is created**.
- **When incident is updated**: status, owner or severity changed, alerts, comments, tags or tactics added.
- **When alert is created**: for alerts from Scheduled or NRT analytics rules, useful when a rule doesn't create incidents.

**Conditions**: incident properties (severity, title, tags, analytics rule name, entities), and for the update trigger, **state changes** ("changed to", "changed from") and **Updated by** (user, playbook, automation rule and others).

**Actions**, run in the order listed:
- **Assign owner**.
- **Change status** (with a closing reason and comment when closing).
- **Change severity**.
- **Add tags**.
- **Add task**: a checklist item analysts see on the incident.
- **Run playbook**.

Two more settings matter:

- **Order**: rules run one after another by order number, never in parallel; later rules see changes made by earlier ones. Create-trigger rules run before update-trigger rules.
- **Expiration**: the rule turns itself off on a date, ideal for suppressing noise during a planned penetration test.

Manage rules on the **Automation** page in the Defender portal (Microsoft Sentinel > Configuration > Automation), from the analytics rule wizard's **Automated response** tab, or from an incident.

## Playbooks

A **playbook** is an **Azure Logic Apps** workflow (Consumption or Standard) that starts with a **Microsoft Sentinel trigger**: **incident**, **alert** or **entity**. Most playbooks should use the **incident** trigger, because the incident holds all alerts and entities. Only incident-trigger playbooks can be run from incident-trigger automation rules, and the same for alerts.

Playbook templates come from **content hub** solutions. Common examples:

- **Enrich**: look up IP addresses or file hashes in threat intelligence and add a comment.
- **Contain an identity**: disable the user in **Microsoft Entra ID** and revoke sessions.
- **Contain a device**: isolate it with **Microsoft Defender for Endpoint**.
- **Notify**: post an adaptive card to a **Microsoft Teams** channel.

## Permissions, the part people miss

Three separate permissions are involved:

1. **Sentinel must be allowed to run the playbook.** Sentinel uses its own service account (the Azure Security Insights app). Grant it **Microsoft Sentinel Automation Contributor** on the **playbook's resource group**, through **Manage playbook permissions** (you need **Owner** on that resource group). Until then, the playbook appears greyed out in the automation rule.
2. **The playbook must be allowed to act.** Give the Logic App a **managed identity**, then grant it **Microsoft Sentinel Responder** on the workspace's resource group (to update incidents and add comments) and the rights its actions need, such as permission to disable users in Entra ID or to isolate machines in Defender for Endpoint.
3. **People**: **Logic App Contributor** to create and edit playbooks; **Microsoft Sentinel Playbook Operator** to run them manually.

## Running playbooks manually and monitoring them

You can run an incident-trigger playbook on demand from an incident (**Run playbook**). In the Defender portal, running a playbook manually on an alert or an entity isn't currently supported; use the Azure portal while it's available, or an automation rule. Monitor runs in the Logic App's **Run history**, and turn on Sentinel health monitoring for automation rules and playbooks to log failures in the `SentinelHealth` table.

## Automation in the Defender portal

After onboarding to the Defender portal, all incidents (Sentinel and Defender XDR) are created by the Defender XDR engine, so incident-trigger automation rules can act on both. Defender XDR's own **automated investigation and response (AIR)** runs alongside, investigating and remediating endpoints and mailboxes. Expect a short delay: an automation rule can take several minutes to run after an incident is created in the Defender portal. Don't use incident titles as conditions; use the analytics rule name and tags.

## Worked example

Contoso automates its "impossible travel plus forwarding rule" detection.

1. Automation rule **AR-01**, trigger **When incident is created**, condition **Analytic rule name contains "Mail forwarding after anomalous sign-in"**, order 1.
2. Actions: assign to the identity team lead, set severity **High**, add tag `bec-suspected`, add task "Confirm with the user by phone", run playbook **pb-contain-user**.
3. **pb-contain-user** (incident trigger) uses its managed identity to disable the account in Entra ID, revoke sessions, add an incident comment and post a Teams card.
4. Sentinel's service account has **Automation Contributor** on `rg-playbooks`; the playbook identity has **Microsoft Sentinel Responder** on `rg-sentinel` and a role that can disable users.
5. A separate rule with an **expiration date** closes incidents tagged from next week's penetration test.

## Try it

1. Create an automation rule that adds the tag `lab` and a task to any new incident with Low severity.
2. Deploy a notification playbook template from the content hub, grant Sentinel permissions on its resource group, and attach it to the rule.
3. Generate a test incident and check the tag, task and the playbook's run history.
4. Clean up: delete the rule, the playbook and its API connections.

## Exam tips

- **Automation rules** triage (owner, status, severity, tags, tasks) and call playbooks; **playbooks** are **Logic Apps** for complex actions.
- For a rule to run a playbook, Sentinel's service account needs **Microsoft Sentinel Automation Contributor** on the **playbook's resource group**.
- The playbook's **managed identity** needs **Microsoft Sentinel Responder** to update incidents.
- Use an **expiration date** to suppress noise from planned activities; rules run in **order**.

## Key terms

- **Automation rule**: trigger, conditions and ordered actions for incidents or alerts.
- **Playbook**: a Logic Apps workflow with a Sentinel trigger.
- **Incident task**: a checklist item added to an incident.
