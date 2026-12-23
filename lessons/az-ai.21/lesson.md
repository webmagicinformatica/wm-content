# Private networking for Foundry: private endpoints, network isolation and agents in a virtual network

A bank's security team reviews a new AI assistant and asks one question first: can anyone on the internet reach the model endpoint? By default the answer is yes. The endpoint is protected by identity, but it is still reachable from any network. For many organisations that isn't enough. They want the Foundry resource, the search index, the storage and the secrets reachable only from inside their own virtual network.

## Public network access

Every Foundry resource has a **public network access** setting with three choices:

| Setting | Who can reach the endpoint |
|---|---|
| **Enabled** | Any network, still subject to authentication |
| **Selected networks and IPs** | Only listed virtual networks and IP address ranges |
| **Disabled** | Only private endpoints |

The same idea applies to the other services in the solution: Foundry IQ (Azure AI Search), Azure Storage, Azure Cosmos DB and Azure Key Vault each have their own setting.

## Private endpoints and private DNS

A **private endpoint** is a network interface in your **virtual network** (VNet) with a private IP address that connects to one Azure service. Traffic from your app to the service then stays on the Microsoft network and never crosses the public internet.

A private endpoint only works if names resolve to that private IP. That is the job of **private DNS zones**, linked to your VNet. When your app looks up the Foundry resource's normal host name, private DNS returns the private address instead of the public one. Each service has its own zone, for example `privatelink.cognitiveservices.azure.com`, `privatelink.openai.azure.com` and `privatelink.services.ai.azure.com` for Foundry, `privatelink.search.windows.net` for the search service and `privatelink.blob.core.windows.net` for blob storage. Check the current documentation for the full list your setup needs.

A typical isolated design:

- an **app subnet** where your application runs;
- a **private endpoint subnet** with endpoints to Microsoft Foundry, Foundry IQ, Azure Storage, Azure Cosmos DB and Azure Key Vault;
- **private DNS zones** linked to the VNet;
- **public network access disabled** on every service.

With the Azure CLI, a private endpoint for a Foundry resource looks like this:

```bash
az network private-endpoint create \
  --name pe-foundry \
  --resource-group rg-network \
  --vnet-name vnet-app \
  --subnet snet-private-endpoints \
  --private-connection-resource-id <foundry-resource-id> \
  --group-id account \
  --connection-name foundry-connection
```

## Agents in a virtual network

Agents add a twist: the Agent Service itself runs code that calls models, reads files and searches indexes. To keep that traffic private:

- use the **standard agent setup**, which uses your own Azure Storage, Foundry IQ and Azure Cosmos DB instead of Microsoft-managed resources;
- give the agent service a **delegated subnet** in your VNet, so agent traffic is injected into your network and reaches those resources through private endpoints;
- for **hosted agents**, which run your own container code, bring your own virtual network.

Basic setup uses Microsoft-managed storage, so it is not the choice for full network isolation. Check the current documentation for the exact subnet requirements and supported regions.

## Outbound control

Isolation is about what can leave, too. Limit where agents and tools can reach. Some tools are public by nature: **web search** sends queries to a public search service, and an MCP server or OpenAPI tool on the internet is reached over the internet. If data must not leave your network, don't give the agent those tools, or route them through approved, private endpoints.

## Services reaching each other

When public access is off, services also need a private way to reach each other. For example, a search indexer must read documents from a locked-down storage account, and Foundry must query the search index. Options include **trusted service access**, where a service is allowed through the firewall because it is a trusted Microsoft service using its **managed identity**, and shared private links from the search service to the storage account. Pair either with the right data roles, such as Storage Blob Data Reader for the search service's identity.

## Network isolation does not replace identity

A private endpoint controls **where** a call can come from. It says nothing about **who** is calling. Anything inside the VNet could still call the endpoint if keys were allowed. So combine private networking with **keyless access**: Microsoft Entra ID tokens, managed identities, least-privilege roles and key authentication disabled.

## A worked example

A support app must be private end to end:

1. The app runs in a VNet-integrated Azure Container Apps environment in the app subnet.
2. Private endpoints connect to Microsoft Foundry, Foundry IQ, Azure Storage, Azure Cosmos DB and Azure Key Vault, each with its private DNS zone.
3. The agent uses the standard setup with a delegated subnet.
4. Public network access is disabled on every service, and web search is not among the agent's tools.
5. The app's managed identity has Foundry User; keys are disabled.

## Try it

1. In the Azure portal, open a Foundry resource and choose **Networking**. Look at the public network access options and the **Private endpoint connections** tab. Don't change a resource you rely on.
2. Open a search service's **Networking** page and find the options for public access and trusted services.
3. On any machine in a VNet with a private endpoint, run `nslookup` on the service's host name and confirm it returns a private address.
4. Nothing was created, so there is nothing to clean up. If you created a test private endpoint, delete it and its DNS zone.

## Exam tips

- "No traffic over the public internet" points to **private endpoints** with **public network access disabled**.
- A private endpoint needs **private DNS** so names resolve to the private IP.
- "Agent data and traffic private" points to the **standard agent setup** with a delegated subnet, not basic setup.
- Web search and public tools leave your network; remove them for strict isolation.
- Network isolation complements identity; it doesn't replace keyless RBAC.

## Key terms

- **Private endpoint**: a private IP address in your VNet that connects to one Azure service.
- **Private DNS zone**: a DNS zone that resolves a service's name to its private endpoint.
- **Public network access**: the setting that allows all networks, selected networks or none.
- **Delegated subnet**: a subnet handed to an Azure service to place its resources in your VNet.
- **Trusted service access**: a firewall exception for trusted Microsoft services using managed identities.
