# Microsoft Sentinel workspaces in the Defender portal: onboarding, workspace design, roles and the data lake

Your security team works in two places. Analysts chase endpoint and email incidents in the Microsoft Defender portal, then switch to the Azure portal to look at firewall and sign-in data in Microsoft Sentinel. The same attack appears as two unrelated incidents. Bringing **Microsoft Sentinel** into the **Microsoft Defender portal** puts SIEM and XDR in one queue, and that is now where Sentinel lives.

## What Microsoft Sentinel is

**Microsoft Sentinel** is a cloud-native **SIEM** (security information and event management: collect, detect, investigate) and **SOAR** (security orchestration, automation and response: automation rules and playbooks). It is enabled on top of an **Azure Monitor Log Analytics workspace**, which stores the data.

Sentinel's home is the **Defender portal**. The **Azure portal** experience is supported only **until 31 March 2027**; after that, Sentinel is available only in the Defender portal. New customers who onboard with Owner or User Access Administrator permissions on the subscription are onboarded to the Defender portal automatically.

## Onboarding

1. **Create or pick a Log Analytics workspace** in a region that meets your data residency needs.
2. **Add Microsoft Sentinel** to the workspace.
3. **Connect the workspace to the Defender portal.** The first workspace connected becomes the **primary workspace**; you can connect others as secondary workspaces.

After onboarding:

- Incidents from Sentinel analytics rules and from Defender XDR products are correlated by the Defender XDR engine into **unified incidents**. In multi-workspace setups, only the primary workspace's alerts are correlated with Defender XDR data.
- The **Microsoft Defender XDR connector** connects to the primary workspace only.
- You hunt across Sentinel and Defender XDR tables in **Advanced hunting**.

## Workspace design

Start with **one workspace** when you can: one place for queries, rules and correlation. Use **more than one** when you must, for example:

- **Data residency**: data must stay in a specific region.
- **Billing**: separate business units pay separately.
- **Access**: a team must not see other teams' data and resource-context or table-level RBAC isn't enough.
- **Multiple tenants**: each tenant needs its own workspace; the Defender multitenant portal and Azure Lighthouse help manage them.

## Roles

Assign Sentinel roles on the **resource group** that holds the workspace.

| Role | What it allows |
|---|---|
| **Microsoft Sentinel Reader** | View data, incidents, workbooks and recommendations |
| **Microsoft Sentinel Responder** | Reader, plus manage incidents (assign, change status) |
| **Microsoft Sentinel Contributor** | Responder, plus create and edit rules and other content, and install solutions from the content hub |
| **Microsoft Sentinel Playbook Operator** | List, view and manually run playbooks |
| **Microsoft Sentinel Automation Contributor** | Lets Microsoft Sentinel add playbooks to automation rules; not for user accounts |
| **Logic App Contributor** | Create and edit playbooks |

Narrower access:

- **Resource-context RBAC**: users see only log data from the Azure resources they can access.
- **Table-level RBAC**: allow or deny specific tables.
- **Defender XDR unified RBAC**: manages permissions in the Defender portal, including custom roles for the data lake.

Role assignments add up: someone with Reader and Contributor gets Contributor's rights.

## The Microsoft Sentinel data lake

The **Microsoft Sentinel data lake** is a low-cost tier for long-term, high-volume data. It requires the workspace to be onboarded to the Defender portal. You query it with **KQL**, schedule **KQL jobs** that write results to tables (for example, a daily summary into the analytics tier), and run **notebooks** for advanced analysis. Reading across the lake uses Microsoft Entra roles such as Security Reader; managing jobs needs Security Operator or Security Administrator.

## Pricing

- **Analytics tier**: **pay-as-you-go** per GB, or **commitment tiers** (starting at 100 GB per day) for a discount.
- **Data lake tier**: charged for ingestion, processing, storage and queries.
- **Free data sources** include **Azure Activity** logs, **Office 365 audit logs** (SharePoint, Exchange admin and Teams activity) and **security alerts** from Defender products.
- New workspaces get a free trial; check the current pricing page for amounts.

## Worked example

Contoso has operations in the EU and the US and one Microsoft Entra tenant.

1. EU data must stay in the EU, so they create `law-sec-weu` in West Europe and `law-sec-eus` in East US, and add Microsoft Sentinel to both.
2. They connect `law-sec-weu` as the **primary workspace** in the Defender portal, and `law-sec-eus` as secondary.
3. Analysts get **Microsoft Sentinel Responder** and **Playbook Operator**; engineers get **Microsoft Sentinel Contributor** and **Logic App Contributor**; an auditor gets **Reader**.
4. A web team gets resource-context access, so they see only logs from their own App Service apps.
5. High-volume firewall logs are kept in the **data lake tier** for a year, with a daily KQL job summarizing blocked connections into the analytics tier.

## Try it

1. Create a Log Analytics workspace in a test resource group, then add Microsoft Sentinel (check the free trial terms).
2. In the Defender portal, connect it to the Defender portal and confirm it shows as the primary workspace.
3. Assign yourself **Microsoft Sentinel Reader** on a second test account and compare what it can do.
4. Clean up: remove Microsoft Sentinel and delete the workspace and resource group.

## Exam tips

- Sentinel runs on a **Log Analytics workspace**; the Defender portal is its home, and the Azure portal is supported until **31 March 2027**.
- **Responder** manages incidents; **Contributor** creates content and installs solutions; **Playbook Operator** runs playbooks; **Automation Contributor** is for the Sentinel service, not users.
- Use **one workspace** unless residency, billing, access or tenant boundaries require more.
- The **primary workspace** is the one correlated with Defender XDR data.

## Key terms

- **SIEM / SOAR**: collect and detect / automate and respond.
- **Primary workspace**: the workspace whose alerts are correlated with Defender XDR.
- **Data lake tier**: low-cost long-term storage queried with KQL jobs and notebooks.
