# Azure Service Health: Azure status, service health and resource health

At 9 in the morning, the support desk lights up: the company's web app is slow, and some users can't sign in. Is it a bug in the latest release? A misconfigured network rule? Or is Azure itself having trouble in the region? The first question in any incident is **whose problem is this?** **Azure Service Health** answers it.

## Service Health has three parts

**Azure Service Health** gives you a view of Azure's health at three levels, from the whole world down to a single resource:

| Part | Scope | Answers |
|---|---|---|
| **Azure status** | **All** of Azure, every region | Is there a **widespread** outage? |
| **Service Health** | The **services and regions you use** | Is anything affecting **my** subscriptions? |
| **Resource Health** | **One** of your resources | Is **this VM** (or database, or app) healthy? |

## Azure status

**Azure status** is a **public web page** that shows **service outages affecting many customers** across all Azure regions. Anyone can view it, with no sign-in. It's the broadest view, but it isn't personalised: it doesn't know which services you use, and smaller incidents that affect only some customers may appear only in Service Health.

## Service Health

**Service Health** (in the Azure portal) is a **personalised** view of the **Azure services and regions you use**. It shows four kinds of events:

- **Service issues**: problems in Azure services affecting you right now.
- **Planned maintenance**: upcoming maintenance that might affect your resources.
- **Health advisories**: changes you need to know about, such as features being retired or a service you use needing action.
- **Security advisories**: security-related notifications that affect your resources.

Each event includes a summary, updates, the affected regions and services, and after resolution, often a **root-cause analysis**.

### Service Health alerts

You can create **Service Health alerts** so you don't have to keep checking. They use **action groups** to notify people by **email**, **SMS**, **push notification** or **voice**, or to call a **webhook** or automation. You choose which services, regions and event types to watch.

## Resource Health

**Resource Health** shows the health of **individual resources**, such as one virtual machine, a database or an app service. It reports a status such as **Available**, **Unavailable**, **Degraded** or **Unknown**, keeps a **history** of past health events, and explains whether a problem was caused by an Azure platform event or something else, such as a user-initiated restart.

## Whose problem is it?

1. Check **Service Health**: is there an active service issue in your region?
2. Check **Resource Health** for the affected resources.
3. If Azure reports no issue and the resource is **Available**, the cause is probably in your **app** or **configuration**, so look at **Azure Monitor** metrics and logs.

## A worked example

1. The support desk reports a slow app at 9:00.
2. The engineer opens **Service Health** and sees a **service issue** for a storage service in their region.
3. **Resource Health** for the app's storage account shows **Degraded**, caused by a platform event.
4. The team tells users it's an Azure incident, follows the updates, and the issue resolves at 10:15.
5. Afterwards, they create a **Service Health alert** for that region and download the root-cause analysis.

## Try it

1. In the Azure portal, search for **Service Health**.
2. Look at **Service issues**, **Planned maintenance** and **Health advisories** for your subscription.
3. Open any resource and select **Resource health** in its menu.

## Exam tips

- **Azure status** = global, public, all customers.
- **Service Health** = personalised to **your** services and regions; supports **alerts**.
- **Resource Health** = one **resource's** health and history.

## Key terms

- **Service issue**: an Azure problem affecting your services now.
- **Health advisory**: a notice that may need action from you.
- **Root-cause analysis (RCA)**: Microsoft's explanation of why an incident happened.
