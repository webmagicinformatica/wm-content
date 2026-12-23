# Public and private endpoints: reaching Azure services privately with Azure Private Link

An insurance company keeps customer documents in an Azure storage account and runs its claims app on virtual machines in a virtual network. By default, the storage account has an address on the internet, protected by keys and sign-in. The security team asks: can we make sure the storage is reachable **only** from our own network, and not from the internet at all? The answer is a **private endpoint**.

## Public endpoints

Most Azure platform services, such as Azure Storage, Azure SQL Database and Azure Key Vault, have a **public endpoint**: a public address on the internet, for example `https://<account>.blob.core.windows.net`.

- Anyone on the internet can send a request to it, but only authorised callers get in: requests need a key, a token or a signed-in identity.
- You can narrow access with the service's **firewall**, for example allowing only certain public IP addresses or virtual networks.
- Traffic from your app to the service leaves your virtual network and reaches the service's public address.

Public endpoints are simple and fine for many workloads. Some organisations, however, must keep sensitive data off any address the internet can reach.

## Private endpoints

A **private endpoint** is a **network interface with a private IP address from your virtual network** that connects you privately to a service, using **Azure Private Link**.

- The service appears **inside your virtual network**, at an address like `10.0.3.10`.
- Traffic between your virtual network and the service travels over the **Microsoft backbone network**, never the public internet.
- You can then **disable public network access** on the service, so the internet can't reach it at all.
- On-premises networks connected by VPN or ExpressRoute can reach the private endpoint too.
- A private endpoint connects to **one specific resource** (this storage account), not to the whole service, which helps prevent data being copied to someone else's account.

## Private DNS

Apps still call the service by its normal name, such as `<account>.blob.core.windows.net`. A **private DNS zone** (for example `privatelink.blob.core.windows.net`), linked to your virtual network, makes that name resolve to the **private IP address** inside your network. The app's code doesn't change.

## Service endpoints

You may also meet **virtual network service endpoints**, an older option. A service endpoint lets a subnet reach a service over the Azure backbone and lets the service's firewall trust that subnet, but the **service keeps its public address**. A private endpoint is stronger: the service gets a private address in your network, and public access can be turned off.

| | Public endpoint | Service endpoint | Private endpoint |
|---|---|---|---|
| Service address | Public | Public | Private IP in your VNet |
| Path | Internet | Azure backbone | Azure backbone |
| Public access can be disabled | No | Partly (firewall) | Yes |

## A worked example

1. The insurance company creates a **private endpoint** for its storage account's blob service in the `data` subnet of its virtual network. The endpoint gets `10.0.3.10`.
2. Azure creates a record in the private DNS zone `privatelink.blob.core.windows.net`, linked to the network.
3. The claims app keeps using the account's normal name; it now resolves to `10.0.3.10`.
4. The team sets **Public network access: Disabled** on the storage account. A request from the internet now fails, while the app keeps working.

## Exam tips

- A **public endpoint** is a service's internet address; access still needs authentication.
- A **private endpoint** gives a service a **private IP in your virtual network**, through **Azure Private Link**.
- With a private endpoint, traffic stays on the **Microsoft backbone**, and you can **disable public access**.
- "Access the database only from our virtual network, with no exposure to the internet" points to a **private endpoint**.

## Key terms

- **Public endpoint**: an internet-reachable address for a service.
- **Private endpoint**: a network interface with a private IP that connects to one Azure resource.
- **Azure Private Link**: the technology behind private endpoints.
- **Service endpoint**: an older way to let a subnet reach a service over the backbone while the service stays public.
