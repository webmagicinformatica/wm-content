# Lab: Host a DNS zone in Azure DNS and compare public and private endpoints

## Goal

See what Azure DNS does: create a public DNS zone, add records, and ask Azure's name servers for them from Cloud Shell. Then look at how a private endpoint gives a service a private IP address in your virtual network, and why it needs private DNS.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash).
- **Time:** about 20 minutes.
- **Cost:** a public DNS zone costs about 50 US cents a month, plus a tiny charge per million queries. The charge is calculated daily, so deleting the zone the same day costs about 2 US cents. Nothing else in this lab is billed.

## Before you start

You need `rg-az900-labs`. You don't need to own a domain: the zone works on Azure's name servers even though nobody on the internet is sent there. Watch the lessons on virtual networking and Azure DNS in this section.

## Create the zone and records

1. In the portal search bar, type `DNS zones`, select **DNS zones**, then **+ Create**.
2. Enter:
   - **Resource group:** `rg-az900-labs`
   - **Name:** a made-up domain such as `az900-<your initials><digits>.com` (use something nobody owns)
3. Select **Review + create**, then **Create**, then **Go to resource**.
4. On **Overview**, note the four **Name servers** (for example `ns1-03.azure-dns.com.`). To make the zone live on the internet, you'd enter these at your domain registrar.
5. Select **+ Record set** (or **DNS management > Recordsets > + Add**) and add:
   - **Name:** `www`, **Type:** **A**, **TTL:** `1` hour, **IP address:** `203.0.113.10`
6. Add a second record set:
   - **Name:** `shop`, **Type:** **CNAME**, **Alias:** `www.<your zone>`

The address `203.0.113.10` is reserved for documentation, so it points nowhere real.

## Query Azure's name servers

7. Open **Cloud Shell** (Bash) and run, replacing the zone and the name server with yours:

   ```bash
   ZONE=az900-ab1234.com
   NS=ns1-03.azure-dns.com
   nslookup www.$ZONE $NS
   nslookup shop.$ZONE $NS
   nslookup www.$ZONE
   ```

   Expected: the first two commands return `203.0.113.10` (the second through the `shop` alias). The last one, which asks the normal internet resolvers, fails with `NXDOMAIN` or `can't find`: the domain isn't delegated to Azure, so the internet doesn't know your zone.

## Public and private endpoints

8. In the portal, open any storage account (or start creating one; you don't need to finish) and look at its **Networking** settings. Read the two options:
   - **Public endpoint:** the service's address on the internet (for example `<account>.blob.core.windows.net`), which you can restrict with a firewall to chosen networks or IP addresses.
   - **Private endpoint:** a network interface with a private IP address from your virtual network's subnet. Traffic from your network stays on Microsoft's network, and you can turn public access off completely.
9. Read why DNS matters: with a private endpoint, an Azure **private DNS zone** (such as `privatelink.blob.core.windows.net`) answers the same service name with the private IP, but only inside your linked virtual networks. Everyone else still gets the public answer.

## Check your work

- `nslookup` against your zone's name server returns `203.0.113.10` for `www` and `shop`.
- You can explain why the same query fails through the normal resolvers.
- You can say what a private endpoint gives you that a public endpoint with a firewall doesn't.

## Clean up

10. Open the DNS zone's **Overview**, select **Delete zone** and confirm. Keep `rg-az900-labs`.

## Troubleshooting

- **`nslookup` against the name server times out:** check you used one of your zone's four name servers, without the trailing dot.
- **The zone name is rejected:** use only letters, digits, hyphens and dots, such as `az900-ab1234.com`.
- **`nslookup` isn't found:** use `dig @$NS www.$ZONE +short` instead.
