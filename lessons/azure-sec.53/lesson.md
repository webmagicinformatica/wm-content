# Content hub solutions and Microsoft data connectors for Azure resources

A new Microsoft Sentinel workspace is empty. It has no data, no detections and no dashboards. You could write every connector setting and analytics rule by hand, but most of what you need already exists as packaged content. The **content hub** is where you find it, and the **Microsoft data connectors** are how Azure and Microsoft 365 data starts flowing in.

## The content hub

In the Defender portal, go to **Microsoft Sentinel > Content management > Content hub** (in the Azure portal, until it retires on 31 March 2027: **Content management > Content hub**).

A **solution** is a package for one product or domain. It can include:

- **Data connectors**: how the data gets in.
- **Analytics rule templates**: detections you can turn into active rules.
- **Workbooks**: dashboards.
- **Hunting queries**: KQL queries for proactive searches.
- **Playbooks**: Logic Apps templates for response.
- **Parsers**: KQL functions that normalize data, added as workspace functions.

There is also **standalone content**: single items, such as one workbook or one rule template, not tied to a solution. Content comes with a **support model** shown in its details pane: Microsoft, a partner, or the community.

### Install, update and delete

- You need **Microsoft Sentinel Contributor** on the resource group to install, update or delete content.
- To use any item in a solution, you install the **whole solution**. Some solutions offer **Install with dependencies**, for example to bring in the AMA-based CEF or syslog connectors they rely on.
- In list view you can install or update several items at once. Solutions show **Update** when a newer **version** exists; standalone content updates automatically.
- Updating a solution never overwrites active rules or custom content you already created from it.

### From template to active rule

Installing a solution adds rule **templates**, not running detections. Open the solution, select **Manage**, choose an analytics rule template, then **Open > Create rule**. Review the query, schedule, entity mapping and incident settings, then save. The **Created content** column shows how many active rules came from each template.

## Microsoft data connectors

Open a connector from the solution's **Manage** page or from **Data connectors**. Common Microsoft connectors:

| Connector | What it brings in | How |
|---|---|---|
| **Microsoft Defender XDR** | Incidents and alerts, and optionally raw advanced hunting events (device, email, identity, cloud app tables) | Tenant-level connector; connected to the primary workspace |
| **Microsoft Entra ID** | Sign-in logs (several types), audit logs, provisioning and other logs | Diagnostic settings in Entra ID; sign-in logs need Microsoft Entra ID P1 or P2 |
| **Azure Activity** | Subscription management operations | An **Azure Policy** assignment that configures diagnostic settings on every subscription in the scope |
| **Microsoft Defender for Cloud** | Security alerts | Subscription-based (legacy) or tenant-based (preview) connector |
| **Microsoft 365** | Exchange, SharePoint and Teams activity into `OfficeActivity` | Tenant-level connector |
| **Azure Key Vault**, **Azure Storage**, **Azure SQL** and others | Resource diagnostic logs | Azure Policy assignments that deploy diagnostic settings at scale |

After you onboard to the Defender portal, the Defender XDR and Defender product connectors don't appear on the Defender portal's **Data connectors** page, because their incidents and alerts already flow through the unified platform.

Policy-based connectors are the pattern to remember: a **DeployIfNotExists** policy creates diagnostic settings on existing resources (through a **remediation task**) and on every new one, so you don't miss resources created next month.

## Checking connector health

- The connector page shows **status** (Connected or Disconnected), **Last log received** and a **data received** graph.
- Turn on **health monitoring** (Settings > Auditing and health monitoring) to record connector health events in the `SentinelHealth` table, and build alerts on failures.
- A quick check: `AzureActivity | take 10` or `SigninLogs | summarize count() by bin(TimeGenerated, 1h)`.

## Worked example

Contoso wants detections for Azure control-plane abuse and Key Vault misuse.

1. In the content hub they install the **Azure Activity** and **Azure Key Vault** solutions.
2. On the Azure Activity connector they launch the **Azure Policy** assignment at their root management group, with a remediation task for existing subscriptions.
3. On the Key Vault connector they assign the diagnostic settings policy for key vaults, also with remediation.
4. They open **Manage** on the Azure Activity solution and create an active rule from a template that detects suspicious resource creation.
5. Two hours later the connector shows **Connected** and the data received graph is rising. They enable health monitoring so a broken connector raises an alert.

## Try it

1. In a test Sentinel workspace, open the content hub and install the **Azure Activity** solution.
2. Open the connector page and assign the policy to your test subscription with a remediation task.
3. After data arrives, run `AzureActivity | take 10`.
4. Create one analytics rule from a template in the solution, then disable it.
5. Clean up: delete the rule, remove the policy assignment and diagnostic setting, and uninstall the solution.

## Exam tips

- Install content with **Microsoft Sentinel Contributor**; a solution bundles connectors, rule templates, workbooks, hunting queries, playbooks and parsers.
- Templates are not active: you **create a rule from the template**.
- **Azure Activity** and resource diagnostics connect at scale through **Azure Policy** with remediation.
- The **Defender XDR** connector brings incidents, alerts and optionally raw events.

## Key terms

- **Solution**: a content hub package for one product or domain.
- **Analytics rule template**: a detection you turn into an active rule.
- **SentinelHealth**: the table that records connector health events.
