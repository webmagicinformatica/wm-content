# Designing management groups, subscriptions and resource groups

A retailer has one subscription with 2,000 resources: production, test, three subsidiaries and a data science sandbox all mixed together. Every new policy breaks someone, the bill can't be split, and a quota limit stops a launch. The fix isn't a new tool. It's a better structure of management groups, subscriptions and resource groups.

## The four levels

| Level | What it is for |
|---|---|
| **Management group** | Applying governance (Azure Policy, Azure RBAC) to many subscriptions at once |
| **Subscription** | A unit of billing, scale (limits and quotas) and access |
| **Resource group** | A container for resources that share a lifecycle |
| **Resource** | The thing you deploy: a VM, a database, a storage account |

## Management groups

- Every Microsoft Entra tenant has one **tenant root group**. You can build a hierarchy of management groups below it, up to **six levels deep** (not counting the root and the subscription level).
- Each management group and each subscription has **exactly one parent**.
- **Azure Policy assignments and Azure role assignments inherit downwards**: assign "Allowed locations" at a management group and every subscription and resource below it is bound by it.
- Organise by **governance need**, not by the org chart. Departments get renamed and merged; the difference between regulated and unregulated workloads, or internal and internet-facing ones, lasts. A hierarchy that mirrors the landing zone design (Platform, Landing zones with Corp and Online, Sandbox, Decommissioned) keeps it shallow and stable.

## Subscriptions

A subscription is:

- **a billing boundary:** costs are reported and invoiced per subscription;
- **a scale boundary:** many limits and quotas apply per subscription and region, such as vCPU quotas;
- **an access boundary:** a natural place to give a team broad rights without touching others.

Create another subscription when a boundary demands it: separate production from non-production, give a subsidiary its own billing, isolate a workload with different compliance rules, or stay under a limit. Subscriptions are cheap to create; untangling a crowded one is expensive.

## Resource groups

- A resource group holds resources that are **deployed, updated and deleted together**: the web app, its plan and its Application Insights resource, for example.
- Every resource is in **exactly one** resource group. A resource group can hold resources in **different regions**.
- The resource group's **location** stores its metadata. If a regulation requires metadata to stay in a geography, choose the resource group location accordingly.
- Role assignments and policies can be applied at resource group scope for finer delegation.

## Design patterns that come up

- **A subscription per environment:** `sub-shop-prod`, `sub-shop-test`, so a test deployment can't hit production limits or access.
- **A management group per subsidiary or regulation:** for a subsidiary with its own compliance rules, put its subscriptions under a management group with those policies.
- **A sandbox management group:** relaxed policies and budgets for experiments, with no connection to the corporate network.
- **Resource groups by lifecycle:** shared networking in one group, each application in its own.

## Worked example

The retailer splits its single subscription. Under the intermediate root it creates **Platform** (connectivity and management subscriptions) and **Landing zones** with **Corp** and **Online**. The web shop gets `sub-shop-prod` under Online and `sub-shop-test` under a non-production branch. A German subsidiary, with stricter data rules, gets its own management group with an "Allowed locations: Germany West Central" policy (Germany North is a restricted-access region, so it's left out). Data science moves to **Sandbox**. Inside `sub-shop-prod`, resources are grouped by lifecycle: `rg-shop-web`, `rg-shop-data`, `rg-shop-monitoring`. Each team is Contributor on its own subscriptions only.

## Try it

1. In the Azure portal, open **Management groups** and look at the tenant root group.
2. Draw a hierarchy for an organisation you know with no more than three levels below the root.
3. Decide which subscriptions you would create, and why each one is a separate boundary.
4. For one subscription, list its resource groups by lifecycle.

## Exam tips

- Policies and RBAC assigned at a management group inherit to all subscriptions below it.
- Six levels of management groups below the root is the limit; each child has one parent.
- Separate subscriptions for billing, quota or access boundaries; separate resource groups for lifecycle.
- A resource group's location matters only for its metadata, not for where its resources run.

## Key terms

- **Tenant root group:** the top management group of a Microsoft Entra tenant.
- **Management group:** a container for subscriptions used to apply governance at scale.
- **Subscription:** a unit of billing, scale and access.
- **Resource group:** a container for resources that share a lifecycle.
