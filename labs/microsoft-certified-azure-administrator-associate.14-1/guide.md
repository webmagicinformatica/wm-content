# Lab: NSG rules with application security groups, and a private endpoint for storage

**Goal:** write network security group rules that target application security groups instead of IP addresses, read the default rules and their priorities, then give a storage account a private endpoint with private DNS and turn off its public access.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 30 minutes. NSGs, ASGs and virtual networks are free; a private endpoint and a private DNS zone bill by the hour and month (a few cents for this lab). Delete them the same day.

**Before you start:**

- You need `rg-az104-labs` in East US (or your usual region).
- Choose a unique storage account name (run `echo` on each and note the value; if Cloud Shell reconnects, set it again to that same value, not a new random one):

```bash
NAME=stpe$RANDOM$RANDOM
```

## 1. Create the network

```bash
az network vnet create -g rg-az104-labs -n vnet-sec -l eastus \
  --address-prefixes 10.30.0.0/16 \
  --subnet-name snet-web --subnet-prefixes 10.30.1.0/24
az network vnet subnet create -g rg-az104-labs --vnet-name vnet-sec \
  -n snet-pe --address-prefixes 10.30.2.0/24
```

## 2. Create application security groups and an NSG

```bash
az network asg create -g rg-az104-labs -n asg-web -l eastus
az network asg create -g rg-az104-labs -n asg-db -l eastus
az network nsg create -g rg-az104-labs -n nsg-web -l eastus
```

An ASG is a label you put on network interfaces ("these are web servers"). Rules then refer to the label, so you never have to update IP lists when servers come and go.

## 3. Add two rules that use the ASGs

```bash
az network nsg rule create -g rg-az104-labs --nsg-name nsg-web -n allow-https-web \
  --priority 200 --direction Inbound --access Allow --protocol Tcp \
  --source-address-prefixes Internet --source-port-ranges '*' \
  --destination-asgs asg-web --destination-port-ranges 443
az network nsg rule create -g rg-az104-labs --nsg-name nsg-web -n allow-sql-web-to-db \
  --priority 300 --direction Inbound --access Allow --protocol Tcp \
  --source-asgs asg-web --source-port-ranges '*' \
  --destination-asgs asg-db --destination-port-ranges 1433
az network vnet subnet update -g rg-az104-labs --vnet-name vnet-sec \
  -n snet-web --network-security-group nsg-web
```

The first rule lets HTTPS from the internet reach only interfaces labelled `asg-web`. The second lets only web servers reach database servers on SQL's port 1433. The last command associates the NSG with `snet-web`.

## 4. Read the rules, including the defaults

```bash
az network nsg rule list -g rg-az104-labs --nsg-name nsg-web --include-default -o table
```

You see your two rules at priorities **200** and **300**, then six default rules at **65000**, **65001** and **65500** for each direction: allow traffic within the virtual network, allow the Azure load balancer, and **deny all** at 65500. Lower numbers are processed first, and the first match wins, so your rules are checked before the default deny. In the portal, **nsg-web > Settings > Inbound security rules** shows the same list.

## 5. Create a storage account and a private endpoint

```bash
az storage account create -n $NAME -g rg-az104-labs -l eastus \
  --sku Standard_LRS --kind StorageV2 --allow-blob-public-access false
ACCOUNT_ID=$(az storage account show -n $NAME -g rg-az104-labs --query id -o tsv)
az network private-endpoint create -g rg-az104-labs -n pe-blob -l eastus \
  --vnet-name vnet-sec --subnet snet-pe \
  --private-connection-resource-id $ACCOUNT_ID \
  --group-id blob --connection-name pe-blob-conn
```

The endpoint gets a network interface with a private IP address from `snet-pe`, for the account's **blob** sub-resource only. Because you own the account, the connection is approved automatically.

## 6. Add private DNS

Clients must resolve the account's normal name to the private address. A private DNS zone does that:

```bash
az network private-dns zone create -g rg-az104-labs -n privatelink.blob.core.windows.net
az network private-dns link vnet create -g rg-az104-labs \
  --zone-name privatelink.blob.core.windows.net -n link-vnet-sec \
  --virtual-network vnet-sec --registration-enabled false
az network private-endpoint dns-zone-group create -g rg-az104-labs \
  --endpoint-name pe-blob -n default \
  --private-dns-zone privatelink.blob.core.windows.net --zone-name blob
```

The zone group keeps the zone's A record in step with the endpoint's IP address.

## 7. Read the record, then close public access

```bash
az network private-dns record-set a list -g rg-az104-labs \
  --zone-name privatelink.blob.core.windows.net \
  --query "[].{name:name, ip:aRecords[0].ipv4Address}" -o table
NIC_ID=$(az network private-endpoint show -g rg-az104-labs -n pe-blob \
  --query "networkInterfaces[0].id" -o tsv)
az network nic show --ids $NIC_ID --query "ipConfigurations[0].privateIPAddress" -o tsv
az storage account update -n $NAME -g rg-az104-labs --public-network-access Disabled
```

The A record named after your account points to an address such as `10.30.2.4`, the same one the NIC shows. Inside `vnet-sec` (and networks linked to the zone), `<name>.blob.core.windows.net` now resolves to that private IP. After the last command, the account's **Networking** page shows public network access **Disabled**: only the private endpoint can reach it.

## Check your work

- `nsg-web` lists your rules at 200 and 300 above the default rules.
- The private DNS zone has an A record for the account pointing to an address in 10.30.2.0/24.

## Clean up

The private endpoint bills by the hour, so clean up today:

```bash
az network private-endpoint delete -g rg-az104-labs -n pe-blob
az network private-dns link vnet delete -g rg-az104-labs \
  --zone-name privatelink.blob.core.windows.net -n link-vnet-sec --yes
az network private-dns zone delete -g rg-az104-labs \
  -n privatelink.blob.core.windows.net --yes
az storage account delete -n $NAME -g rg-az104-labs --yes
az network vnet subnet update -g rg-az104-labs --vnet-name vnet-sec \
  -n snet-web --network-security-group null
az network nsg delete -g rg-az104-labs -n nsg-web
az network asg delete -g rg-az104-labs -n asg-web
az network asg delete -g rg-az104-labs -n asg-db
az network vnet delete -g rg-az104-labs -n vnet-sec
```

Keep `rg-az104-labs`.
