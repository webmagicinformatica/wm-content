# Private endpoints and Private Link service in depth: DNS, network policies and approval

You add a private endpoint for a storage account, test from a VM, and the traffic still goes to the public IP address. Or it works from Azure but fails from the office. Almost every private endpoint problem is a DNS problem, a network policy surprise or a pending approval. This walkthrough covers all three, and then turns the model around so that you can publish your own service privately.

## What a private endpoint is

A **private endpoint** is a network interface with a **private IP address** from your subnet, connected to **one sub-resource** of one resource: the `blob` sub-resource of a storage account, a key vault's `vault`, or an Azure SQL logical server's `sqlServer`. Traffic from your network to that IP address stays on the Microsoft backbone.

Because it maps to one resource instance, not a whole service, a private endpoint also gives **data exfiltration protection**: a compromised VM can reach `stcontosodata` through it, but not an attacker's storage account.

## DNS: the part that breaks

Clients keep using the **public name**, for example `stcontosodata.blob.core.windows.net`. When a private endpoint exists, Azure's public DNS returns a CNAME to `stcontosodata.privatelink.blob.core.windows.net`. What happens next depends on your DNS:

- Inside Azure, a **private DNS zone** named `privatelink.blob.core.windows.net` holds an A record pointing to the private IP address.
- A **virtual network link** connects that zone to each virtual network that should resolve it.
- A **DNS zone group** on the private endpoint creates and updates the A record for you, and removes it when the endpoint is deleted.
- From **on-premises**, forward queries for the public zone (`blob.core.windows.net`) to an **Azure DNS Private Resolver** inbound endpoint in a linked virtual network.

The public name must keep working because TLS certificates, connection strings and SDKs all use it. Don't point clients at the `privatelink` name directly, and don't create a private zone for `blob.core.windows.net` itself, or you break every other storage account.

Test with `nslookup stcontosodata.blob.core.windows.net` from the VM: you should see the CNAME and a private address.

## Network policies for private endpoints

By default, **network policies are disabled** for private endpoints in a subnet: NSG rules and user-defined routes (UDRs) don't apply to the private endpoint's traffic. To change that, set the subnet's `privateEndpointNetworkPolicies` to `NetworkSecurityGroupEnabled`, `RouteTableEnabled` or `Enabled` (both). The Azure CLI only switches both on or off:

```bash
az network vnet subnet update -g rg-net --vnet-name vnet-spoke -n snet-pe \
  --disable-private-endpoint-network-policies false
```

Each private endpoint adds a **/32 route**. To force its traffic through a firewall, your UDR needs a prefix at least as specific as the virtual network's address space; a `0.0.0.0/0` route doesn't override it.

## Turning off the public side

A private endpoint adds a private path but doesn't close the public one. After it works, set **Public network access** to **Disabled** on the resource (storage, Key Vault, SQL and others), so the only way in is private.

## Approval

- **Automatic**: if the person creating the endpoint has rights to approve connections on the target resource (typically in the same tenant), the connection is approved straight away.
- **Manual**: otherwise, the request waits for the resource owner under **Networking > Private endpoint connections**.
- **Connection states**: **Pending**, **Approved**, **Rejected**, **Disconnected**. Only approved connections carry traffic.

## Private Link service: publishing your own service

Turn it around: you run an API that customers or other business units should reach privately.

1. Put the service behind a **Standard Load Balancer** (Basic isn't supported).
2. Create a **Private Link service** on the load balancer's frontend IP configuration, with a **NAT IP** subnet. Consumer traffic arrives from these NAT addresses, so **overlapping address spaces** between you and consumers don't matter. Enable **TCP Proxy v2** if you need the consumer's original source address.
3. Set **Visibility**: role-based access control only, restricted to listed subscriptions, or anyone with the **alias**.
4. Set **Auto-approval** for trusted subscriptions; others need manual approval.
5. Share the **alias**. Consumers create **their own private endpoints** to it in their virtual networks.

Check the current documentation for newer options, such as Private Link service Direct Connect, which is in preview.

## Service endpoints versus private endpoints

| | Service endpoint | Private endpoint |
|---|---|---|
| Destination IP address | Public | Private, in your subnet |
| Reachable from on-premises | No | Yes, over VPN or ExpressRoute |
| Scope | Whole service, per subnet | One resource instance |
| Exfiltration control | **Service endpoint policies** (storage) | Built in |

**Service endpoint policies** limit a subnet's service endpoint traffic to named storage accounts, which closes the exfiltration gap that service endpoints otherwise leave.

## Worked example

Contoso connects `vnet-app` to `stcontosodata`:

```bash
az network private-endpoint create -g rg-net -n pe-stcontosodata \
  --vnet-name vnet-app --subnet snet-pe --group-id blob \
  --private-connection-resource-id <storage-account-id> --connection-name pe-conn

az network private-dns zone create -g rg-net -n privatelink.blob.core.windows.net
az network private-dns link vnet create -g rg-net -n link-vnet-app \
  --zone-name privatelink.blob.core.windows.net --virtual-network vnet-app --registration-enabled false
az network private-endpoint dns-zone-group create -g rg-net --endpoint-name pe-stcontosodata \
  -n default --private-dns-zone privatelink.blob.core.windows.net --zone-name blob

az storage account update -g rg-data -n stcontosodata --public-network-access Disabled
```

The office resolves the name through a conditional forwarder to the Private Resolver, and everything uses the normal storage URL.

## Try it

1. Create a storage account and a VM in a test virtual network.
2. Add a private endpoint for `blob` with **Integrate with private DNS zone** selected.
3. From the VM, run `nslookup <account>.blob.core.windows.net` and check for the `privatelink` CNAME and a private address.
4. Disable public network access and confirm your own computer can no longer list containers.
5. Clean up: delete the resource group.

## Exam tips

- A private endpoint maps to **one sub-resource** (`blob`, `vault`, `sqlServer`); separate endpoints for `blob` and `file`.
- DNS: `privatelink` zone, virtual network link, DNS zone group; on-premises uses **Azure DNS Private Resolver**.
- NSGs and UDRs apply to private endpoints only when the subnet's network policies are enabled.
- Private Link service needs a **Standard Load Balancer**; visibility controls who can see it, auto-approval who gets in without review.

## Key terms

- **Private endpoint**: a NIC with a private IP address for one resource's sub-resource.
- **DNS zone group**: links a private endpoint to private DNS zones and manages its records.
- **Private Link service**: your own service exposed to consumers' private endpoints.
- **Alias**: the shareable, globally unique name of a Private Link service.
