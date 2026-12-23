# Lab: Public and private DNS zones in Azure DNS

**Goal:** host a public DNS zone in Azure DNS, add records and query Azure's name servers directly, then create a private zone linked to a virtual network with auto-registration and add a record to it.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash) and the Azure portal. About 20 minutes. Each DNS zone has a small monthly fee, charged pro rata, plus a tiny charge per million queries; a zone you delete the same day costs a few cents at most.

**Before you start:**

- You need `rg-az104-labs`.
- You don't need to own a domain. Azure DNS will host any zone name you create; without delegation from the domain's registrar, only queries sent straight to Azure's name servers get answers, which is enough for this lab. Pick a name nobody would use (run `echo` on each and note the value; if Cloud Shell reconnects, set it again to that same value, not a new random one):

```bash
ZONE=az104lab$RANDOM.com
```

## 1. Create a public zone

```bash
az network dns zone create -g rg-az104-labs -n $ZONE
```

The output lists four `nameServers`, such as `ns1-01.azure-dns.com.`. These are the servers you would enter at your registrar to **delegate** the domain to Azure DNS. Azure also created the zone's **SOA** and **NS** records for you.

## 2. Add an A record and a TXT record

```bash
az network dns record-set a add-record -g rg-az104-labs -z $ZONE \
  -n www -a 203.0.113.10
az network dns record-set txt add-record -g rg-az104-labs -z $ZONE \
  -n @ -v "lab=az104"
az network dns record-set list -g rg-az104-labs -z $ZONE \
  --query "[].{name:name, type:type, ttl:ttl}" -o table
```

The list shows `@` with NS, SOA and TXT record sets, and `www` with an A record set and the default TTL of 3600 seconds. A **record set** is all the records with one name and type.

## 3. Query an Azure name server directly

```bash
NS=$(az network dns zone show -g rg-az104-labs -n $ZONE --query "nameServers[0]" -o tsv)
nslookup www.$ZONE $NS
nslookup -type=TXT $ZONE $NS
```

The first query returns `Address: 203.0.113.10`, and the second returns `"lab=az104"`. The answers come from Azure's authoritative servers. A normal `nslookup www.$ZONE` without the server would fail, because the domain isn't delegated.

In the portal, open **DNS zones > your zone** to see the record sets and the four name servers.

## 4. Create a private zone and link it with auto-registration

Private zones answer only inside linked virtual networks. Create a network and the zone, then link them:

```bash
az network vnet create -g rg-az104-labs -n vnet-dns -l eastus \
  --address-prefixes 10.40.0.0/16 \
  --subnet-name snet-app --subnet-prefixes 10.40.1.0/24
az network private-dns zone create -g rg-az104-labs -n corp.internal
az network private-dns link vnet create -g rg-az104-labs -z corp.internal \
  -n link-vnet-dns --virtual-network vnet-dns --registration-enabled true
```

With **auto-registration** on, every VM you create in `vnet-dns` gets an A record in `corp.internal` automatically, and the record is removed when the VM is deleted. A virtual network can have only one zone linked with auto-registration, but many links without it.

## 5. Add a record to the private zone

```bash
az network private-dns record-set a add-record -g rg-az104-labs -z corp.internal \
  -n app -a 10.40.1.10
az network private-dns record-set list -g rg-az104-labs -z corp.internal \
  --query "[].{name:name, type:type}" -o table
az network private-dns link vnet list -g rg-az104-labs -z corp.internal \
  --query "[].{name:name, registration:registrationEnabled, state:virtualNetworkLinkState}" -o table
```

The record sets include `app` (A) and the zone's SOA. The link shows `registration` set to `True` and state `Completed`. A VM in `vnet-dns` would now resolve `app.corp.internal` to 10.40.1.10; nobody on the internet can.

## Check your work

- `nslookup` against the Azure name server returned `203.0.113.10` for `www`.
- `corp.internal` has a virtual network link with auto-registration and the `app` record.

## Clean up

```bash
az network dns zone delete -g rg-az104-labs -n $ZONE --yes
az network private-dns link vnet delete -g rg-az104-labs -z corp.internal \
  -n link-vnet-dns --yes
az network private-dns zone delete -g rg-az104-labs -n corp.internal --yes
az network vnet delete -g rg-az104-labs -n vnet-dns
```

A private zone can't be deleted while it still has virtual network links, so the link goes first. Keep `rg-az104-labs`.
