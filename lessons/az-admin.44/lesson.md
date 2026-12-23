# Azure Monitor alerts: alert rules, action groups and alert processing rules

A web server's CPU sat at 100 percent for an hour on Saturday night, and the team found out on Monday from angry customers. The next week, after someone set up alerts on everything, every patch night sent 300 emails and people started ignoring them. Good alerting sits between those two failures: the right signal, to the right people, at the right time.

## The parts of an alert rule

| Part | What it holds |
|---|---|
| **Scope** | The resources to watch: one VM, all VMs in a resource group, a workspace |
| **Condition** | The **signal**, the **threshold**, the **aggregation** (average, maximum, count), how often it's checked (**frequency**) and over what period (**lookback**) |
| **Actions** | One or more **action groups** |
| **Details** | **Name**, **severity** from **0 (critical)** to **4 (verbose)**, description |

## Signal types

- **Metric alerts**: near real time, on platform or custom metrics. One rule can watch **many resources** of the same type in a region. Thresholds are **static** (a number you choose) or **dynamic**, where machine learning learns the normal pattern and alerts on unusual values.
- **Log search alerts**: run a **KQL** query on a Log Analytics workspace at a set frequency and alert on the number of rows or a measured value. Use them for things only logs contain, such as failed sign-ins or specific error events.
- **Activity log alerts**: on events in the activity log: **administrative** operations (someone deleted a VM), **Service Health** (Azure incidents, planned maintenance, health advisories) and **Resource Health** (your resource became unavailable).

## Action groups

An **action group** is a reusable list of what to do when an alert fires:

- **Notifications**: email, SMS, Azure mobile app push, voice call, or email to an Azure Resource Manager role (such as all Owners).
- **Actions**: **Azure Function**, **Logic App**, **webhook** (or secure webhook), **ITSM** connection, **Automation runbook**, **Event Hubs**.

Many rules can share one action group, so changing the on-call email is one edit. Notifications have **rate limits**, for example no more than one SMS or voice call every five minutes per number.

## Alert states

- The **monitor condition** is **Fired** or **Resolved**. Metric alerts are **stateful** by default: they fire once and resolve when the condition clears. Activity log alerts are **stateless**: they fire every time the event happens.
- The **user response** is **New**, **Acknowledged** or **Closed**, set by people working the alert.

## Alert processing rules

**Alert processing rules** change what happens to fired alerts without editing every rule:

- **Suppress notifications** in a **scope** (a subscription, resource group or resource), during a **schedule** such as Sunday 01:00-05:00 for patching. The alerts still fire and are recorded; only the actions are skipped.
- **Add action groups** to every alert in a scope, for example send all severity 0 alerts to the on-call team.
- Filter by **severity**, **resource type**, **alert rule**, **monitor service** and more.

## Worked example

The team creates one **action group**, `ag-webops`, that emails the team and calls a **webhook** for their chat tool. A **metric alert** watches **all VMs** in the web resource group for **CPU above 90 percent, average over 15 minutes**, severity 2. A **dynamic threshold** alert on requests catches unusual traffic. A **Service Health** alert warns about Azure incidents in their region. Finally, an **alert processing rule** suppresses notifications for the web resource group every **Sunday 01:00-05:00** while patches install.

## Try it

1. In Azure Monitor, open **Alerts > Action groups** and create one with an email notification to yourself.
2. Open a VM, choose **Alerts > Create alert rule**, pick **Percentage CPU**, set a low static threshold such as 5 percent, and attach your action group.
3. Wait for the email, then open the alert in **Monitor > Alerts** and change its user response to **Acknowledged**.
4. Create an **alert processing rule** that suppresses notifications for that VM for the next hour, and see that the alert still fires but no email arrives.
5. Clean up: delete the rule, the processing rule and the action group.

## Exam tips

- Mute alerts during maintenance without deleting rules: **alert processing rule** with suppression.
- Unknown normal pattern: **dynamic threshold**.
- Alert on Azure incidents: a **Service Health** activity log alert.
- Run code when an alert fires: an action group with a **Function**, **Logic App**, **webhook** or **runbook**.
- Alert on something only logs show: a **log search alert** with KQL.

## Key terms

- **Alert rule**: scope, condition, actions and details.
- **Action group**: reusable notifications and actions.
- **Dynamic threshold**: a threshold learned from history.
- **Alert processing rule**: changes actions for fired alerts in a scope.
- **Stateful alert**: fires once and resolves when the condition clears.
