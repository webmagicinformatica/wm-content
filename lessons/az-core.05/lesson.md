# Management groups and the Azure resource hierarchy

A company has twelve Azure subscriptions: production and development for six departments. The security team wants one rule everywhere: resources may only be created in two European regions. Setting that rule twelve times, and remembering to set it on every new subscription, is slow and easy to get wrong. **Management groups** let you set it once.

## What a management group is

A **management group** is a container above subscriptions. You put subscriptions into management groups, and apply governance to the group:

- **Azure Policy** assignments, such as allowed regions or required tags.
- **Azure role-based access control (RBAC)** role assignments, such as giving the security team Reader on everything.

Whatever you apply to a management group is **inherited** by every subscription, resource group and resource below it. Subscriptions you add later inherit it too.

## The hierarchy

Azure organises everything in four levels:

| Level | What it holds |
|---|---|
| **Management groups** | Other management groups and subscriptions |
| **Subscriptions** | Resource groups (and billing and limits) |
| **Resource groups** | Resources |
| **Resources** | The things you use: VMs, networks, storage and so on |

Settings flow **down** the tree. A policy at the top reaches every resource at the bottom; a role at a resource group reaches only that group's resources.

## Facts about management groups

- Each directory (Microsoft Entra tenant) has one top-level **tenant root group**. Every management group and subscription sits under it, directly or indirectly.
- Management groups can be **nested**, up to **six levels** deep, not counting the root level or the subscription level.
- Each management group and each subscription has **one parent**. A subscription can't be in two management groups.
- A directory can hold up to **10,000** management groups.
- Moving a subscription to another management group changes which policies and roles it inherits.

## Management groups versus resource groups

Both are containers, so they are easy to mix up:

| | Management group | Resource group |
|---|---|---|
| Holds | Subscriptions and other management groups | Resources |
| Purpose | Governance across many subscriptions | Managing resources that share a lifecycle |
| Nesting | Up to six levels | Not allowed |
| Deleting it | Only when empty; nothing inside is deleted | Deletes every resource inside |

## A typical layout

A common design separates environments and business areas:

- **Tenant root group**
  - **Production** management group: subscriptions for each department's live systems.
  - **Non-production** management group: development and test subscriptions.
  - **Sandbox** management group: subscriptions for experiments, with strict cost limits.

The company in the opening example assigns the **Allowed locations** policy to the tenant root group (or to a top-level company management group). All twelve subscriptions, and every new one, follow it automatically.

## A worked example

1. The cloud team creates management groups **Corp**, **Production** and **Non-production**, with Production and Non-production inside Corp.
2. It moves the six production subscriptions into Production and the six others into Non-production.
3. It assigns **Allowed locations: West Europe, North Europe** to Corp.
4. It gives the security team the **Reader** role on Corp.
5. A new department subscription is added to Non-production. It immediately inherits the location policy and the security team's access, with nothing configured on the subscription itself.

## Try it

1. In the Azure portal, search for **Management groups**. If prompted, select **Start using management groups**.
2. Open the **Tenant Root Group** and find your subscription underneath it.
3. Notice the breadcrumb: tenant root group, then subscription. Nothing was created, so there is nothing to clean up.

## Exam tips

- Management groups sit **above subscriptions** and are used to apply **Azure Policy** and **RBAC** to many subscriptions at once.
- The order is **management groups > subscriptions > resource groups > resources**.
- Settings are **inherited** downward.
- Up to **six levels** of nesting below the root; each item has **one parent**.

## Key terms

- **Management group**: a container for subscriptions (and other management groups) used for governance.
- **Tenant root group**: the top-level management group of a directory.
- **Inheritance**: policies and role assignments flowing from a parent scope to everything below it.
- **Scope**: the level where a policy or role is assigned: management group, subscription, resource group or resource.
