# Routing logs: diagnostic settings, data collection rules and the Azure Monitor Agent

A workspace is only useful if the right data reaches it. Azure doesn't send most logs anywhere by default: the architect decides which sources go to which destinations, and how that happens at scale.

## The sources

- **Activity log:** subscription-level, control-plane events: who created, changed or deleted a resource, and Service Health events. Kept for 90 days by default.
- **Resource logs:** data-plane events inside a resource, such as Key Vault access, SQL audit events or firewall rule hits. **Not collected until you configure them.**
- **Platform metrics:** numeric values collected automatically, such as CPU percentage or request count.
- **Guest OS logs and metrics:** events, syslog and performance counters inside VMs. They need an agent.
- **Application telemetry:** requests, dependencies and exceptions from the code, collected by Application Insights.
- **Microsoft Entra ID logs:** sign-in and audit logs, routed through **Entra diagnostic settings**.

## Diagnostic settings: the routing switch for platform data

A **diagnostic setting** on a resource (or on the subscription for the activity log) sends chosen log categories and metrics to one or more destinations:

| Destination | Use it for |
|---|---|
| **Log Analytics workspace** | Query with KQL, alert, use workbooks and Sentinel |
| **Storage account** | Cheap long-term archive, compliance copies |
| **Azure Event Hubs** | Stream to a third-party SIEM or another tool |
| **Partner solution** | Integrated partner monitoring services |

A resource can have several diagnostic settings, for example one to a workspace and one to Event Hubs.

## At scale: Azure Policy

Nobody should configure diagnostic settings by hand on thousands of resources. Assign the **built-in Azure Policy initiatives** that deploy diagnostic settings for every resource of a type, with **DeployIfNotExists** and a remediation task for existing resources. Assign them at a **management group** so new subscriptions are covered from day one.

## Guest data: the Azure Monitor Agent

The **Azure Monitor Agent (AMA)** collects guest OS data from Azure VMs, virtual machine scale sets and **Azure Arc-enabled servers** on premises or in other clouds. What it collects and where it sends it is defined in **data collection rules (DCRs)**:

- A DCR lists the data sources (Windows events, syslog, performance counters, text logs) and destinations.
- One DCR can be associated with many machines, and one machine with many DCRs.
- **Transformations** in a DCR filter rows and remove or mask columns before data lands, cutting cost and protecting sensitive values.
- Deploy the agent and DCR associations with **Azure Policy** too.

The legacy **Log Analytics agent** (MMA/OMS) **retired in August 2024**. Any design that mentions it should move to AMA.

## Common patterns

- **"Keep logs for seven years cheaply"**: a diagnostic setting to a **storage account** with lifecycle management, or **long-term retention** in the workspace.
- **"Send logs to our third-party SIEM"**: **Event Hubs**.
- **"Collect logs from on-premises servers"**: **Azure Arc** plus the Azure Monitor Agent.
- **"Audit who deleted a resource"**: the **activity log**, sent to a workspace for longer than 90 days.

## Worked example

A bank wants Key Vault and SQL audit events searchable for a year, a copy of all security events in its third-party SIEM, guest logs from 400 VMs in Azure and 200 servers on premises, and nothing missed when new subscriptions appear.

The design: a policy initiative at the root management group deploys **diagnostic settings** to the workspace for Key Vault, SQL and other services, plus a second setting to **Event Hubs** for the SIEM. The subscription **activity log** goes to the workspace. On-premises servers are onboarded to **Azure Arc**. Policy deploys the **Azure Monitor Agent** everywhere and associates a **DCR** that collects security events and syslog, with a transformation dropping noisy event IDs. Entra sign-in logs go to the workspace through Entra diagnostic settings.

## Try it

1. Create a resource group, a workspace and a Key Vault in the same region.
2. On the vault, open **Monitoring**, then **Diagnostic settings**, then **Add diagnostic setting**. Select **audit** logs and send them to the workspace.
3. Read a secret, wait about 10 minutes, then run `AzureDiagnostics | where ResourceProvider == "MICROSOFT.KEYVAULT"` in the workspace (or `AZKVAuditLogs` if you chose resource-specific tables).
4. Clean up: delete the resource group, then purge the vault.

## Exam tips

- Resource logs aren't collected until you create a **diagnostic setting**.
- Third-party SIEM: **Event Hubs**. Cheap archive: **storage account**. Query and alert: **Log Analytics**.
- Guest OS data needs the **Azure Monitor Agent** and a **data collection rule**; on premises, add **Azure Arc**.
- At scale: **Azure Policy** with DeployIfNotExists, assigned at a management group.

## Key terms

- **Activity log:** subscription-level record of control-plane events.
- **Resource log:** data-plane events from inside a resource.
- **Diagnostic setting:** routes a resource's logs and metrics to destinations.
- **Azure Monitor Agent:** the agent that collects guest OS data.
- **Data collection rule:** defines what an agent or pipeline collects, transforms and sends.
