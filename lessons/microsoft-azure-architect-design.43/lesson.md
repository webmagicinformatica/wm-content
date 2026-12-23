# API integration: Azure API Management tiers, policies and gateways

A bank has forty APIs: some on Azure App Service, some in Azure Kubernetes Service, and a few still on mainframe-backed servers in its own datacentre. Partners want one address, one way to get a key, documentation, and fair limits so one partner can't flood the rest. Building that into every API would take years. **Azure API Management** puts it in front of all of them.

## The three parts

- **Gateway:** receives every API call, applies policies and forwards the call to the back end.
- **Management plane:** where you define APIs, products, policies and users (portal, ARM, Bicep or Terraform).
- **Developer portal:** a customisable website where API consumers read documentation, try calls and get subscription keys.

APIs are grouped into **products** (for example "Partner Basic" and "Partner Premium"); consumers **subscribe** to a product and receive keys.

## Policies

Policies are XML statements that run at the gateway on the inbound request, the back-end call, the outbound response and on errors. Common ones:

- **Authentication:** `validate-jwt` to check Microsoft Entra ID or other OAuth tokens; `authentication-managed-identity` so the gateway calls the back end with its managed identity.
- **Protection:** `rate-limit-by-key` and `quota-by-key` per subscription or caller; IP filtering.
- **Performance:** response caching, with the built-in cache or an external Redis cache.
- **Transformation:** rewrite URLs, change headers, convert formats, mock responses while the back end is built.
- **Resilience:** `retry`, and load balancing across back-end pools with circuit breakers.

## Tiers

| Tier | Notes |
|---|---|
| **Consumption** | Serverless, pay per call, scales automatically; fewer features |
| **Developer** | Full features for non-production; no SLA |
| **Basic, Standard** | Production with fixed units |
| **Premium** | Multi-region deployment, availability zones, VNet injection, self-hosted gateways, highest scale |
| **Basic v2, Standard v2, Premium v2** | The newer v2 tiers: faster deployment and scaling, VNet integration; Premium v2 for full network isolation |

Check the current documentation for which features each tier supports, as the v2 tiers gain features over time.

## Gateways beyond Azure

The **self-hosted gateway** is a container you run in your own Kubernetes clusters, on-premises or in another cloud, managed from the same API Management instance. Calls to on-premises APIs stay local while policies, keys and analytics stay central. **Workspaces** let separate teams manage their own APIs inside one shared instance.

## Fronting and networking

For internet-facing APIs, put **Azure Application Gateway** or **Azure Front Door** with a Web Application Firewall in front of API Management, and reach back ends through private endpoints or VNet integration.

## The AI gateway

API Management has gateway policies for AI model APIs such as Azure OpenAI in Microsoft Foundry: token-based rate limits, load balancing across model deployments, semantic caching and logging of token use. It is a common way to share models safely across many apps.

## Worked example

The bank:

1. One **API Management Premium** instance (needed for multi-region and VNet injection) in two regions behind **Azure Front Door** with WAF.
2. Products "Partner Basic" (100 calls per minute) and "Partner Premium" (higher limits) using `rate-limit-by-key` and `quota-by-key`. The numbers are the bank's choice.
3. `validate-jwt` checks partner tokens from Microsoft Entra ID; the gateway calls back ends with its **managed identity**.
4. A **self-hosted gateway** in the bank's datacentre Kubernetes cluster serves the on-premises APIs.
5. Partners use the **developer portal** for documentation and keys.

## Try it

1. In Cloud Shell: `az group create -n rg-az305-apim -l <region>`, then `az apim create -n <unique> -g rg-az305-apim --publisher-name Contoso --publisher-email admin@example.com --sku-name Consumption`.
2. In the portal, open the instance, add an API from **HTTP** pointing to `https://example.com`, and add a `rate-limit` policy on the inbound section.
3. Test it in the **Test** tab.
4. Clean up: `az group delete -n rg-az305-apim --yes`.

## Exam tips

- "One entry point for many back-end APIs, with keys, throttling and documentation" points to API Management.
- "Manage APIs that run on-premises or in another cloud from Azure" points to the self-hosted gateway.
- "Multi-region, zones and full VNet isolation" points to Premium (or Premium v2 for isolation).
- "Lowest cost, pay per call, spiky usage" points to Consumption.

## Key terms

- **Product:** a bundle of APIs with its own terms and limits that consumers subscribe to.
- **Policy:** a gateway rule applied to requests and responses.
- **Developer portal:** the self-service website for API consumers.
- **Self-hosted gateway:** an API Management gateway container you run outside Azure.
- **Workspace:** an area of an instance managed by one team.
