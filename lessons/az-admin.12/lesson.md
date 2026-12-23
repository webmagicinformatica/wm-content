# Storage firewalls, virtual network rules and private access to storage

A security review finds that a storage account holding payroll exports is reachable from the whole internet. Access still needs a key, a SAS or a role, but one leaked token would be enough. The fix is to add a second lock: even with valid credentials, a request must come from an allowed **network**.

## Public network access

On the storage account's **Networking** page, **Public network access** has three settings:

| Setting | Effect |
|---|---|
| **Enabled from all networks** | Any network can try (credentials still required) |
| **Enabled from selected virtual networks and IP addresses** | Only the networks and IP ranges you list, plus the exceptions |
| **Disabled** | No public endpoint access; only private endpoints |

Network rules apply to **every protocol**, including REST and SMB, and they apply **even when the request has a valid key or SAS**. A blocked request fails with **403 AuthorizationFailure**.

## IP network rules

Allow **public IPv4** addresses or CIDR ranges, such as your office's outbound address `203.0.113.0/24`. Two gotchas:

- Private address ranges (10.x, 172.16.x, 192.168.x) can't be used in IP rules.
- IP rules **don't apply to traffic from Azure resources in the same region** as the account, because that traffic uses private addresses. For VMs and services in Azure, use virtual network rules.

## Virtual network rules

A virtual network rule allows a **subnet**. The subnet needs a **service endpoint** for `Microsoft.Storage` (or `Microsoft.Storage.Global` for accounts in other regions). Traffic from that subnet then reaches the account over the Azure backbone with the subnet's identity.

```bash
az network vnet subnet update -g rg-app --vnet-name vnet-app -n snet-app \
  --service-endpoints Microsoft.Storage
az storage account network-rule add -g rg-data --account-name stpayroll \
  --vnet-name vnet-app --subnet snet-app
az storage account update -g rg-data -n stpayroll --default-action Deny
```

## Exceptions

- **Allow Azure services on the trusted services list**: lets services such as Azure Backup, Azure Monitor or Azure Site Recovery reach the account even when it is locked down.
- **Resource instance rules**: allow one specific resource, such as a particular Azure Synapse workspace or Azure AI Search service, by its resource ID, using its managed identity.
- Read access to storage logs and metrics.

## Private endpoints

A **private endpoint** gives the account a **private IP address** in your virtual network (one per sub-resource, such as `blob` or `file`). With a private DNS zone such as `privatelink.blob.core.windows.net`, the normal account name resolves to that private IP inside the network. Then you can set public network access to **Disabled**, and on-premises users reach the account over VPN or ExpressRoute.

## Testing and troubleshooting

- The **portal is a client too**: when you browse containers in the portal from a blocked IP, you see an authorization error. Add your client IP (the portal offers a checkbox) or browse from an allowed network.
- A 403 with **AuthorizationFailure** after a network change usually means a missing rule, not a missing role.
- Allow a few minutes for rule changes to apply.

## Worked example

The payroll account is set to **selected networks**. The app subnet gets a service endpoint and a virtual network rule. The finance office's public range `203.0.113.0/24` gets an IP rule. **Trusted Azure services** stay allowed, so Azure Backup keeps working. A year later the team adds a private endpoint and sets public access to **Disabled**.

## Try it

1. On a test storage account, choose **Networking > Enabled from selected virtual networks and IP addresses**, tick **Add your client IP address**, and save.
2. In Cloud Shell, which uses a different IP, run `az storage blob list --account-name <name> -c <container> --auth-mode login` and read the **AuthorizationFailure** error.
3. Set public network access back to **Enabled from all networks**.
4. Clean up: delete the test account if you no longer need it.

## Exam tips

- A **virtual network rule** needs a `Microsoft.Storage` **service endpoint** on the subnet.
- IP rules take **public** addresses only and don't cover traffic from the same Azure region.
- "Let Azure Backup reach a locked-down account" points to **Allow trusted Azure services**.
- Network rules apply even to requests with a valid key or SAS.
- Private access from on premises points to a **private endpoint**.

## Key terms

- **Storage firewall**: the account's network rules.
- **IP network rule**: an allowed public IP address or range.
- **Virtual network rule**: an allowed subnet, through a service endpoint.
- **Trusted Azure services**: Microsoft services allowed through the firewall by exception.
- **Resource instance rule**: an exception for one specific Azure resource.
