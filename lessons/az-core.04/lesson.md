# Azure resources, resource groups and subscriptions

A developer creates a test virtual machine on Monday, a storage account on Tuesday and a database on Wednesday. On Friday the project ends. How does the team find every piece it created, delete it all at once and see what it cost? Azure answers with three nested containers: **resources**, **resource groups** and **subscriptions**.

## Resources

A **resource** is any manageable item you create in Azure: a virtual machine, a virtual network, a storage account, a web app, a database, even a public IP address. Every resource has a name, a type, a region and an ID, and every resource belongs to exactly one resource group.

## Resource groups

A **resource group** is a logical container for resources that share a **lifecycle**: you create, manage and delete them together.

- **Every resource is in exactly one resource group.** You can move a resource to another group, but it can't be in two at once.
- **Resource groups can't be nested.** There is no resource group inside a resource group.
- **Deleting a resource group deletes everything in it.** That makes clean-up easy, and makes mistakes expensive, which is why locks exist.
- **Resources can be in different regions** from their group. The group's own region only stores the group's metadata.
- **Access and policies are inherited.** Give someone a role on a resource group, and they get that role on every resource inside it.

Common ways to organise groups: by application (`rg-shop-prod`), by environment (`rg-shop-dev`, `rg-shop-test`) or by lifecycle (everything for one project, deleted together at the end).

## Subscriptions

An **Azure subscription** is a unit of **management, billing and scale**. It is linked to one Microsoft Entra tenant (the directory of users who can sign in) and holds resource groups.

A subscription gives you two kinds of boundary:

| Boundary | What it controls |
|---|---|
| **Billing** | Azure produces a separate bill and invoice for each subscription, so you can see costs per subscription. |
| **Access control** | You can apply access policies and roles at the subscription level; they apply to everything inside. |

Each subscription also has **limits and quotas**, for example how many vCPUs of a VM family you can run in a region. Many are soft limits you can ask to raise.

### Why use more than one subscription

- **Environments:** separate production from development and test, with different access.
- **Organisation:** one subscription per department or team, so each sees and pays its own costs.
- **Billing:** different payment methods or cost centres.
- **Limits:** a very large workload can need more than one subscription's quota.

An account can have many subscriptions, and each subscription trusts one tenant. You can't put one resource group into two subscriptions.

## A worked example

A small company sets up Azure like this:

1. Two subscriptions: **Production** and **Development**. The finance team sees a separate bill for each.
2. In Development, each project gets its own resource group, such as `rg-booking-test`.
3. A developer is given the Contributor role on `rg-booking-test` only, so they can create anything inside it and nothing outside it.
4. When the project ends, the team deletes `rg-booking-test`. Every VM, disk, network and database in it is gone, and the costs stop.

## Try it

1. In the Azure portal, open **Subscriptions** and note your subscription's name and ID.
2. Open **Resource groups**, select **Create**, name it `rg-try-delete`, pick a region and create it.
3. Open the group, look at **Overview**, **Access control (IAM)**, **Tags** and **Locks**.
4. Clean up: select **Delete resource group**, type the name to confirm and delete it.

## Exam tips

- A resource is in **exactly one** resource group; resource groups **can't be nested**.
- Deleting a resource group **deletes all its resources**.
- Resources in a group can be in **different regions**.
- A subscription is a boundary for **billing** and **access control**, and it has limits.
- Use several subscriptions to separate environments, departments or billing.

## Key terms

- **Resource**: a manageable item in Azure, such as a VM or a storage account.
- **Resource group**: a container for resources that share a lifecycle.
- **Subscription**: a unit of billing, access control and scale, linked to one Microsoft Entra tenant.
- **Quota**: a limit on how much of a resource a subscription can use.
