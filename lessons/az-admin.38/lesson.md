# Service endpoints and private endpoints for Azure PaaS services

A storage account holds customer files. Today it accepts connections from anywhere on the internet with the right key. The security team wants it reachable only from the app's subnet, and the finance team on premises needs to read it over the company VPN. Azure offers two features for this, and they behave very differently.

## Service endpoints

A **service endpoint** is switched on per **subnet**, per service, for example **Microsoft.Storage** or **Microsoft.Sql**.

- Traffic from the subnet to that service travels over the **Azure backbone**, and the service sees it coming from the **subnet's identity** (its virtual network and subnet), not a public IP.
- The service **still has its public endpoint**. Its IP address doesn't change.
- You then add a **virtual network rule** on the service (for storage, in **Networking, Firewalls and virtual networks**) allowing that subnet, and set the default to deny.
- Service endpoints are **free**.
- They only work for traffic that starts **inside the subnet**. On-premises clients can't use them.
- Other services support them too, for example **Microsoft.KeyVault**, **Microsoft.AzureCosmosDB** and **Microsoft.ServiceBus**, each enabled separately.

**Service endpoint policies** narrow things further. Without a policy, a subnet with Microsoft.Storage enabled can reach **any** storage account over the backbone, including an attacker's. A policy lists the **specific storage accounts** (or resource groups or subscriptions) the subnet may reach, which helps stop data being copied out. Policies are for **Azure Storage**, and you attach the policy to the **subnet** alongside the service endpoint.

## Private endpoints

A **private endpoint** uses **Azure Private Link**. It's a **network interface with a private IP in your subnet** that connects to **one resource**, and to one **sub-resource** (also called the target sub-resource or group ID), such as **blob**, **file**, **queue** or **dfs** for storage, or **sqlServer** for Azure SQL.

- Clients connect to the private IP, for example 10.30.2.5.
- It works from **peered networks** and from **on premises** over **VPN** or **ExpressRoute**.
- You can then **disable public network access** on the resource, so the internet path is closed entirely.
- It reaches only that one resource, which gives built-in **data exfiltration protection**.

### Approval

If you have rights on the target resource, the connection is **approved automatically**. If the resource belongs to someone else, the connection waits as **Pending** until its owner approves it under **Private endpoint connections**.

### Cost

Private endpoints bill **per hour** for each endpoint and **per GB** of data processed.

## DNS for private endpoints

Apps still use the normal name, such as `contoso.blob.core.windows.net`. When a private endpoint exists, that name has a CNAME to `contoso.privatelink.blob.core.windows.net`. You create a **private DNS zone** named **privatelink.blob.core.windows.net**, **link** it to your virtual network, and let a **DNS zone group** on the endpoint write the **A record** with the private IP. Inside the network the normal name now resolves to 10.x. Outside, it still resolves to the public address.

On premises, DNS servers must forward these queries into Azure, usually to an **Azure DNS Private Resolver** inbound endpoint.

## Choosing

| Need | Choose |
|---|---|
| Access from on premises or peered networks | **Private endpoint** |
| A private IP for the service | **Private endpoint** |
| Strong data exfiltration protection | **Private endpoint** |
| A simple, free subnet-to-service restriction | **Service endpoint** |

## Worked example

The admin creates a private endpoint **pe-blob** in **snet-pe** for the account's **blob** sub-resource. A DNS zone group writes an A record into **privatelink.blob.core.windows.net**, which is linked to the hub network. On-premises DNS forwards to the Private Resolver, so finance now resolves the account to **10.30.2.5** over the VPN. Finally the admin sets **public network access** to **Disabled**.

## Try it

Run `nslookup <account>.blob.core.windows.net` from a VM in the linked network, then from your own computer. Compare the answers.

## Common mistakes

- Creating the private endpoint but no private DNS zone, so the name still resolves to the public IP.
- Expecting a service endpoint to work from on premises.
- Enabling a service endpoint but forgetting the virtual network rule on the service.
- Leaving public access on after the private endpoint works.

## Exam tips

- On-premises access: **private endpoint**.
- Limit a subnet to certain storage accounts: **service endpoint policy**.
- Blob private endpoint zone: **privatelink.blob.core.windows.net**.

## Key terms

- **Azure Private Link**: the technology behind private endpoints.
- **Sub-resource**: the part of a service an endpoint connects to, such as blob.
- **DNS zone group**: keeps the endpoint's A record in the private zone.
