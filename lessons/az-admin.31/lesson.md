# App Service backup and networking: VNet integration, access restrictions and private endpoints

A company runs its internal orders app on **Azure App Service**. Security asks three questions: if someone deletes data by mistake, can you get the app back? Can only the office reach it? And how does the app talk to a database that has no public address? Backups answer the first question; the networking features answer the other two.

## Backups

| | **Automatic backups** | **Custom backups** |
|---|---|---|
| Tiers | Basic and higher | Basic and higher |
| Schedule | Every hour, not configurable | Manual, or a schedule you set |
| Retention | 30 days | You choose |
| Storage | Managed by App Service; no storage account needed | A storage account container you own |
| Linked database | Not included | Being retired: new backup configurations can't include a linked database; use the database's own backups |

You can **restore** a backup to the same app, to a slot, or to another app, for example to test the restore without touching production. Backups have **size limits** on app and database content; check the current documentation before you rely on them for a large app.

## Inbound: access restrictions

**Access restrictions** are an ordered list of allow or deny rules for traffic **to** the app. Each rule matches one of:

- an **IP address range**, such as the office range `203.0.113.0/24`;
- a **service tag**, such as `AzureFrontDoor.Backend`, so only your front door can reach the app;
- a **virtual network subnet**, which needs a **service endpoint** for `Microsoft.Web` on that subnet.

Rules run in **priority** order, lowest number first, and the first match wins. Once you add an allow rule, everything else is denied. The **scm** site (the Kudu site used for deployment) has its own rules, or you can tell it to use the main site's rules.

## Inbound, privately: private endpoints

A **private endpoint** gives the app a **private IP address** in a subnet of your virtual network. Clients in that network, or connected to it by VPN or peering, reach the app privately. You can then **disable public access**, so the app has no public entry at all. Private name resolution uses a private DNS zone such as `privatelink.azurewebsites.net`.

## Outbound: virtual network integration

**Regional virtual network integration** lets the app make outbound calls **into or through** a virtual network, for example to a database with a private endpoint or to a VM. It uses a dedicated, delegated subnet. With **Route All** turned on, all outbound traffic goes through the virtual network, so network security groups, route tables and a NAT gateway apply to it.

VNet integration **does not make the app private**: inbound traffic still arrives on the public endpoint unless you add access restrictions or a private endpoint.

Two more options: **Hybrid Connections** let an app reach one host and port on-premises through a relay, and an **App Service Environment** (Isolated v2) runs your apps entirely inside your own virtual network.

## Choosing

| Need | Use |
|---|---|
| Allow only certain IPs or services in | Access restrictions |
| Private inbound, no public entry | Private endpoint |
| Private outbound to resources in a VNet | VNet integration |
| Full isolation | App Service Environment |

## Worked example

The orders app runs on a Standard plan. Automatic backups already run every hour. You add a nightly custom backup to a storage account; the database uses its own backups. For inbound traffic, you add an access restriction that allows `203.0.113.0/24` at priority 100; all other public traffic is denied, and the scm site uses the same rules. For outbound traffic, you integrate the app with the `snet-integration` subnet, so it reaches the database through its private endpoint in another subnet. Later, to remove public access completely, you add a private endpoint for the app itself.

## Try it

A Standard plan bills by the hour while it exists, so finish with the clean-up step.

1. Create a plan and app:
   ```bash
   az group create --name rg-az104-labs --location eastus
   az appservice plan create --resource-group rg-az104-labs --name plan-web --sku S1 --is-linux
   az webapp create --resource-group rg-az104-labs --plan plan-web \
     --name <unique-app-name> --runtime "NODE:22-lts"
   ```
2. Allow only one IP range:
   ```bash
   az webapp config access-restriction add --resource-group rg-az104-labs \
     --name <unique-app-name> --rule-name office --action Allow \
     --ip-address 203.0.113.0/24 --priority 100
   ```
3. Create a network and integrate the app:
   ```bash
   az network vnet create --resource-group rg-az104-labs --name vnet-app \
     --address-prefix 10.20.0.0/16 --subnet-name snet-integration --subnet-prefixes 10.20.1.0/24
   az webapp vnet-integration add --resource-group rg-az104-labs \
     --name <unique-app-name> --vnet vnet-app --subnet snet-integration
   ```
4. Check the rules: `az webapp config access-restriction show --resource-group rg-az104-labs --name <unique-app-name>`.
5. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`.

## Exam tips

- Automatic backups run every hour and are kept for 30 days; custom backups need a storage account.
- Access restrictions run in priority order; the scm site can have its own rules.
- A VNet subnet rule in access restrictions needs a service endpoint.
- Private endpoint for private inbound; VNet integration for private outbound.
- VNet integration does not stop public inbound traffic.

## Key terms

- **Custom backup**: a backup to your storage account, with your schedule and retention.
- **Access restriction**: an allow or deny rule for inbound traffic.
- **scm site**: the Kudu site used for deployment and tools.
- **Private endpoint**: a private IP address for the app in your virtual network.
- **VNet integration**: outbound access from the app into a virtual network.
