# The Azure portal: finding, creating and organising resources

On your first day with Azure, you'll almost certainly start in the same place: the **Azure portal**. It's where you click to create a virtual machine, check what a storage account costs, see who has access to a resource group and look at a chart of CPU use. Knowing your way around it makes everything else in Azure easier.

## What the Azure portal is

The **Azure portal** is a **web-based console** for building, managing and monitoring everything in Azure, from a single web app to a complex deployment. You open it in a browser, sign in with your Microsoft Entra ID account, and work without installing anything.

## Finding your way around

- **Search bar** at the top: type the name of a service, resource, resource group or documentation topic and jump straight to it. It's the fastest way to get anywhere.
- **Portal menu** and **Home**: links to recently used resources and favourite services. You can mark services as **favourites**.
- **All resources** and **Resource groups**: lists you can filter by subscription, type, location and tag.
- **Directory and subscription filter**: switch between tenants and choose which subscriptions you see.

## A resource's page

Every resource has a page (often called a **blade**) with the same layout:

| Section | What you find |
|---|---|
| **Overview** | Status, essentials (resource group, region, subscription) and key metrics |
| **Activity log** | Who changed what, and when |
| **Access control (IAM)** | Role assignments for the resource |
| **Tags** | The resource's name-value tags |
| **Settings** | Configuration specific to the service |
| **Monitoring** | Metrics, alerts, logs and diagnostic settings |

Because the layout is the same for every service, once you've learned one, you can find your way around the rest.

## Dashboards

You can build **customisable dashboards** and **pin** tiles to them: a VM's CPU chart, a list of resources, a cost view or a link to documentation. Dashboards can be **shared** with your team, so everyone sees the same operations view.

## Resilience

The portal is **updated continuously** without downtime, and it runs in many Azure datacenters, so it stays available even if one location has trouble.

## Beyond the browser

- The **Azure mobile app** lets you check resources, get alerts, view Service Health and even restart a VM from your phone.
- **Azure Copilot** (formerly Microsoft Copilot in Azure) lets you ask questions in plain language inside the portal, such as "what are my most expensive resources?" or "why is this VM slow?", and get guided answers.

## When to use the portal

The portal is great for **learning**, **exploring** and **one-off tasks**. For **repeatable** work, such as creating the same environment ten times, use **scripts** (Azure CLI, Azure PowerShell) or **templates** (ARM, Bicep). Both approaches call the same Azure Resource Manager service underneath.

## A worked example

1. You search for **Storage accounts** in the top bar and select **Create**.
2. After deployment, you open the account and check the **Overview**.
3. You add a **tag** and check **Access control (IAM)**.
4. You pin its **capacity metric** to a shared **dashboard**.
5. You later check it from the **Azure mobile app** while travelling.

## Try it

1. Sign in to the Azure portal and use the **search bar** to find **Resource groups**.
2. Open one and look at its **Overview**, **Activity log** and **Access control (IAM)**.
3. Create a new **dashboard** and pin one tile. Delete it when you're done.

## Exam tips

- The **Azure portal** is a **web-based**, **graphical** console; nothing to install.
- It's best for **one-off** tasks and **learning**; scripts and templates for **repeatable** work.
- The **Azure mobile app** monitors and manages resources on the go.

## Key terms

- **Blade**: a page in the portal for a resource or service.
- **Dashboard**: a customisable page of pinned tiles.
