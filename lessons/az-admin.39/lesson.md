# Azure DNS: public zones, private zones, record sets and delegation

A company moves its website to Azure and wants to manage contoso.com in the same place as everything else. It also wants its VMs to find each other by names like sql01.corp.internal, without anyone editing hosts files. **Azure DNS** handles both: **public zones** for internet names and **private zones** for names inside virtual networks.

## Public DNS zones and delegation

A **public DNS zone** holds a domain's records on Azure's name servers. Azure DNS is **not a registrar**: you still buy the domain from a registrar. When you create the zone, Azure assigns **four name servers**, such as `ns1-01.azure-dns.com`, `ns2-01.azure-dns.net`, `ns3-01.azure-dns.org` and `ns4-01.azure-dns.info`.

To **delegate** the domain, set those four **NS records** at the **registrar**. Until you do, the internet still asks the old name servers. After you change them, resolvers can keep caching the old delegation for up to a day or two, depending on the record TTL, so make the switch well before you need it. For a subdomain such as **shop.contoso.com**, create a child zone and add NS records for it **in the parent zone** instead.

## Record sets

Records live in **record sets**: all records with the same name and type, sharing one **TTL** (time to live, how long resolvers cache the answer).

| Type | Use |
|---|---|
| **A / AAAA** | Name to IPv4 / IPv6 address |
| **CNAME** | Name to another name (not allowed at the apex) |
| **MX** | Mail servers |
| **TXT** | Verification and SPF text |
| **NS / SOA** | Delegation and zone authority, created with the zone |
| **SRV** | Service location |
| **CAA** | Which certificate authorities may issue certificates |
| **PTR** | Reverse lookup |

## Alias records

An **alias record set** points at an **Azure resource** instead of a fixed value: a **public IP**, a **Traffic Manager** profile, an **Azure Front Door** endpoint, or another record set in the zone. When the resource's address changes, the record **follows it automatically**, and if the resource is deleted the record stops answering rather than pointing at an address someone else may get.

Aliases also solve the **zone apex** problem. You can't put a CNAME on contoso.com itself, but you can add an **alias A record** at the apex that points to a Front Door endpoint or public IP.

## Private DNS zones

A **private DNS zone**, such as corp.internal, resolves **only inside virtual networks linked to it**.

- A **virtual network link** connects a zone to a network. One zone can link to many networks.
- With **auto-registration** on the link, VMs in that network get A records created and removed automatically.
- A virtual network can have **only one** auto-registration zone, but can be linked for resolution to many zones.

## Choosing name resolution

| Option | When |
|---|---|
| **Azure-provided** | Default; VMs in one network resolve each other's hostnames, at 168.63.129.16 |
| **Private DNS zones** | Your own domain names across linked networks |
| **Custom DNS servers** | You run your own, such as domain controllers; set on the network |

For **hybrid** resolution, **Azure DNS Private Resolver** gives on-premises DNS an inbound endpoint into Azure private zones, and Azure an outbound path to on-premises names, without running DNS VMs.

## Testing and protection

Query an Azure name server directly to check a record before delegation: `nslookup www.contoso.com ns1-01.azure-dns.com`, or `dig @ns1-01.azure-dns.com www.contoso.com`.

Put a **CanNotDelete** resource lock on important zones. Deleting a zone deletes every record in it.

## Worked example

The admin creates the public zone **contoso.com**, adds an **A** record for www, a **CNAME** for blog, and an **alias A record** at the apex pointing to the site's public IP. They test with nslookup against the first Azure name server, then set the four NS records at the registrar. Next, a private zone **corp.internal** is linked to the hub with **auto-registration** and to a spoke for resolution only. Finally, a **CanNotDelete** lock goes on both zones.

## Try it

1. Create a resource group for the exercise: `az group create -n rg-dns-lab -l <region>`.
2. Create a public zone for a test name you don't own: `az network dns zone create -g rg-dns-lab -n <test-zone>`.
3. Add an A record for www: `az network dns record-set a add-record -g rg-dns-lab -z <test-zone> -n www -a 203.0.113.10`.
4. List the zone's name servers with `az network dns zone show -g rg-dns-lab -n <test-zone> --query nameServers`, then run `nslookup www.<test-zone> <first name server>`. You get an answer even though nothing on the internet is delegated to Azure: you asked the authoritative server directly.
5. Clean up: `az group delete -n rg-dns-lab --yes`, which deletes the zone and its records.

## Exam tips

- Delegate: copy the **four** name servers to the registrar; until you do, the internet keeps asking the old name servers.
- Apex pointing at an Azure resource: **alias record**, because a CNAME isn't allowed at the apex.
- Automatic VM records: **auto-registration** on the link, with only one auto-registration zone per virtual network.
- Private zone names resolve only inside linked virtual networks, never from the internet.

## Key terms

- **Delegation**: pointing a domain at authoritative name servers.
- **Zone apex**: the domain's root name.
- **TTL**: how long an answer is cached.
