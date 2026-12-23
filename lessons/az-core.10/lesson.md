# Connecting virtual networks: peering and Azure DNS

A company has a shared-services network in Central India with its monitoring and identity servers, and an application network in West Europe. The applications need to reach the shared servers privately, without crossing the internet. Later, customers must reach the application at `www.contoso.com`. Two Azure features solve this: **virtual network peering** and **Azure DNS**.

## Virtual network peering

**Virtual network peering** connects two Azure virtual networks so that resources in them communicate as if they were on one network.

- Traffic between peered networks is **private**: it travels over the **Microsoft backbone network**, never the public internet.
- Connections are **low-latency and high-bandwidth**.
- **No gateway** is needed, and nothing changes for the resources: they just use each other's private IP addresses.

Two kinds of peering:

| Type | Connects |
|---|---|
| **Regional peering** | Virtual networks in the **same** region |
| **Global peering** | Virtual networks in **different** regions |

Things to remember:

- **Address spaces must not overlap.** If both networks use `10.0.0.0/16`, you can't peer them.
- **Peering isn't transitive.** If network A is peered with B, and B with C, A can't reach C through B unless you peer A and C or add routing through a network virtual appliance or gateway. A common design is **hub and spoke**: shared services in a hub, each workload in a spoke peered to the hub.
- A peering is created from **both sides** (the portal can create both links in one step).
- Data transferred over peering is charged; check the pricing page.

## Azure DNS

**DNS** (the Domain Name System) turns names like `www.contoso.com` into IP addresses. **Azure DNS** is a hosting service for DNS domains:

- You create a **DNS zone** for your domain in Azure and manage its **records** (A, AAAA, CNAME, MX, TXT and others) with the same portal, CLI, credentials, billing and support as your other Azure resources.
- Azure DNS runs on Azure's **global network of name servers**, for fast, highly available answers.
- Access is controlled with Azure RBAC, and changes are logged in the activity log.
- **Alias records** can point a name directly at an Azure resource, such as a public IP address, and update if the resource's IP changes.

There are two kinds of zone:

| Zone | Who can resolve it |
|---|---|
| **Public DNS zone** | Anyone on the internet, for public names like `www.contoso.com` |
| **Private DNS zone** | Only virtual networks you link to it, for internal names like `db.internal.contoso.com` |

**Azure DNS doesn't sell domain names.** You buy the domain from a domain registrar (or App Service domains), then point the domain's name servers at Azure DNS.

## A worked example

1. The company peers `vnet-shared` (Central India, `10.10.0.0/16`) with `vnet-app` (West Europe, `10.20.0.0/16`): **global peering**, private traffic over the Microsoft backbone.
2. It creates a **private DNS zone** `internal.contoso.com`, linked to both networks, so apps reach `monitor.internal.contoso.com` by name.
3. It creates a **public DNS zone** `contoso.com` in Azure DNS, adds an alias record `www` pointing at the app's public IP, and updates the name servers at its domain registrar.

## Try it

1. In Azure Cloud Shell, create two small virtual networks with different address spaces and peer them (the networking lab walks through this).
2. Or in the portal, open a virtual network, select **Peerings > Add**, and read the options without saving.
3. Delete anything you created.

## Exam tips

- **Peering** connects VNets privately over the Microsoft backbone, in the same region (regional) or across regions (global).
- Peered address spaces **can't overlap**, and peering **isn't transitive**.
- **Azure DNS** hosts DNS zones and records in Azure; it **doesn't register domain names**.
- **Private DNS zones** resolve names only inside linked virtual networks.

## Key terms

- **Peering**: a private link between two virtual networks.
- **Global peering**: peering between virtual networks in different regions.
- **DNS zone**: the records for one domain.
- **Alias record**: a DNS record that points at an Azure resource and follows its changes.
