# Designing a logging solution: Log Analytics workspaces, table plans and retention

Every Azure workload produces logs. The architect decides where they land, who can read them, how long they stay and what they cost. In Azure Monitor, the answer to "where" is almost always a **Log Analytics workspace**.

## How many workspaces?

Azure Monitor Logs stores data in Log Analytics workspaces. Microsoft's guidance is to **start with as few workspaces as possible**, ideally one, and add another only for a clear reason:

- **Data sovereignty:** data must stay in a specific region or country.
- **Billing:** a business unit must pay for its own logs and can't be split by other means.
- **Separate operations:** two teams that must never see each other's data, such as separate tenants or subsidiaries.
- **Regional latency or egress:** very high volumes in distant regions.

Fewer workspaces means simpler queries, one place for alerts, and better commitment-tier discounts.

## Who can read what

- **Workspace-context access:** someone with a role on the workspace can query all the data in it they are allowed to see.
- **Resource-context access:** someone with read access to a resource sees that resource's logs, without any role on the workspace. Application teams can investigate their own resources in a shared workspace.
- **Azure RBAC on the workspace:** Log Analytics Reader and Log Analytics Contributor.
- **Table-level RBAC:** grant or deny access to particular tables, such as a security table only the SOC can read.

The workspace's **access control mode** should allow both workspace and resource permissions.

## Table plans

Each table in a workspace has a plan:

| Plan | Cost | Queries | Use it for |
|---|---|---|---|
| **Analytics** | Highest ingestion price | Full KQL, alerts, dashboards; interactive retention up to **two years** | Data you query and alert on every day |
| **Basic** | Cheaper ingestion | 30-day query window, limited KQL, pay per query | High-volume logs for troubleshooting |
| **Auxiliary** | Lowest cost | Slower, limited queries | Verbose, audit and compliance logs you rarely touch |

## Retention

- **Interactive retention** is set per table: the period in which data can be queried normally (up to two years on Analytics tables).
- **Long-term retention** keeps data after that, at low cost, for a **total of up to 12 years**.
- To use old data, run a **search job** (results go into a new table) or **restore** a time range for full queries.

## Cost levers

- **Commitment tiers:** a discount for committing to a daily ingestion volume, from 100 GB per day.
- **Daily cap:** stops ingestion after a limit. Use it with care: you can lose security or operational data.
- **Data collection rules (DCRs):** filter and **transform** data before it lands, so you don't pay for columns or rows you never use.
- **Choose the plan:** move high-volume, low-value logs to Basic or Auxiliary.

## Microsoft Sentinel

**Microsoft Sentinel** runs on a Log Analytics workspace. Plan the security workspace with it in mind: many organisations keep security data in a dedicated Sentinel workspace and operational data in another, or combine them when the same team owns both.

## Worked example

A retailer operates in the EU and India. Indian data must stay in India; the SOC needs firewall logs; application teams should see only their own resources; auditors want sign-in logs for seven years.

The design: **two workspaces**, one per geography, because of residency. The access control mode allows **resource-context access** so app teams see only their resources. The SOC gets **table-level** access to security tables, and Sentinel is enabled on both. Firewall flow logs go to the **Basic** plan; sign-in logs stay in **Analytics** for 90 days, then **long-term retention** to seven years. A DCR drops verbose debug columns before ingestion.

## Try it

1. Create a resource group and workspace: `az monitor log-analytics workspace create -g rg-az305-logs -n law-az305 -l westeurope`.
2. In the portal, open the workspace, then **Tables**. Select a table, choose **Manage table**, and look at the plan and retention settings.
3. Open **Usage and estimated costs** and look at the commitment tiers.
4. Clean up: `az group delete -n rg-az305-logs --yes`.

## Exam tips

- Default answer: **as few workspaces as possible**; split only for sovereignty, billing or strict separation.
- "App teams see only their own resources' logs" means **resource-context access**.
- "Keep logs for years at the lowest cost" means **long-term retention** (up to 12 years) or the Auxiliary plan.
- "Reduce ingestion cost" means DCR filtering and transformations, Basic or Auxiliary plans, or commitment tiers.

## Key terms

- **Log Analytics workspace:** the store for Azure Monitor Logs.
- **Table plan:** Analytics, Basic or Auxiliary, setting a table's cost and query features.
- **Interactive retention:** the period when data can be queried normally.
- **Long-term retention:** low-cost retention after that, up to 12 years in total.
- **Resource-context access:** reading logs through permissions on the resource itself.
