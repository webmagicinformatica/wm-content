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

1. Create a resource group and a network: `az group create -n rg-pe-lab -l <region>`, then `az network vnet create -g rg-pe-lab -n vnet-lab --address-prefixes 10.30.0.0/16 --subnet-name snet-pe --subnet-prefixes 10.30.2.0/24`.
2. Create a storage account: `az storage account create -g rg-pe-lab -n <account> --sku Standard_LRS`.
3. Create the endpoint: `az network private-endpoint create -g rg-pe-lab -n pe-blob --vnet-name vnet-lab --subnet snet-pe --private-connection-resource-id $(az storage account show -g rg-pe-lab -n <account> --query id -o tsv) --group-id blob --connection-name pe-blob-conn`.
4. Add DNS: `az network private-dns zone create -g rg-pe-lab -n privatelink.blob.core.windows.net`, `az network private-dns link vnet create -g rg-pe-lab -z privatelink.blob.core.windows.net -n link-lab -v vnet-lab -e false`, and `az network private-endpoint dns-zone-group create -g rg-pe-lab --endpoint-name pe-blob -n default --private-dns-zone privatelink.blob.core.windows.net --zone-name blob`.
5. Create a test VM with no public IP: `az vm create -g rg-pe-lab -n vm-lab --image Ubuntu2204 --vnet-name vnet-lab --subnet snet-pe --admin-username azureuser --generate-ssh-keys --public-ip-address "" --nsg-rule NONE`.
6. Resolve the name inside the network, `az vm run-command invoke -g rg-pe-lab -n vm-lab --command-id RunShellScript --scripts "getent hosts <account>.blob.core.windows.net"`, then run `nslookup <account>.blob.core.windows.net` on your own computer. Compare the private and public answers.
7. Clean up: `az group delete -n rg-pe-lab --yes`.

## Exam tips

- On-premises access: **private endpoint**. Service endpoints only help traffic that starts inside the subnet.
- A private endpoint needs its private DNS zone, **privatelink.blob.core.windows.net** for blob, linked to the virtual network; without it the name still resolves to the public IP.
- A service endpoint also needs a **virtual network rule** on the service. To limit a subnet to certain storage accounts, add a **service endpoint policy**.
- Once the private endpoint works, **disable public network access** on the resource.

## Key terms

- **Azure Private Link**: the technology behind private endpoints.
- **Sub-resource**: the part of a service an endpoint connects to, such as blob.
- **DNS zone group**: keeps the endpoint's A record in the private zone.
