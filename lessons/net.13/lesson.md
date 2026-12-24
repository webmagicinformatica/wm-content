# Private DNS: private zones, split horizon and resolving between cloud and on-premises

Your database has a private endpoint, and from the application's network it works perfectly. From a second, peered network, the same connection string reaches the database's **public** address and is refused. From the office, over the VPN, the name doesn't resolve at all. The network path is fine in all three cases. The difference is which DNS answers each one gets.

Split horizon is a building with two receptions. Staff ask the inside desk and get the room number; visitors ask the front desk and only get the public entrance.

## Private zones

A **private zone** holds records that only certain networks can see. You **link** (associate) it to virtual networks, and only resolvers in those networks answer from it:

- **Amazon Route 53 private hosted zones**, associated with VPCs.
- **Azure Private DNS zones**, linked to virtual networks.
- **Cloud DNS private zones**, visible to the VPC networks you authorise.

Use them for internal names such as `db.internal.example.com`, so applications use names rather than hard-coded private addresses.

## Split horizon

**Split-horizon DNS** gives different answers for the same name depending on who asks. Inside the network, `app.example.com` resolves to a private address; on the internet, it resolves to a public load balancer, or not at all. In the cloud you get this by having a public zone and a private zone with the same name: networks linked to the private zone see the private answers.

## Private endpoints depend on DNS

A **private endpoint** gives a managed service (a database, a storage account, a key vault) a private address in your network. Applications keep using the service's normal name, so DNS must return the **private** address inside your network:

- On Azure, the service's name is a CNAME to a `privatelink` name (for example `mystore.privatelink.blob.core.windows.net`), and a Private DNS zone for `privatelink.blob.core.windows.net`, linked to your virtual network, holds the private address.
- On AWS, interface VPC endpoints can enable **private DNS**, so the service's usual name resolves to the endpoint's private addresses inside the VPC.
- On Google Cloud, Private Service Connect endpoints come with DNS names you can resolve privately.

The common failure: the private zone is linked to one network but not to a peered one. That second network gets the **public** answer, its traffic goes to the public endpoint, and the service, which only allows private access, refuses it.

## Hybrid resolution: cloud and office

Offices have their own DNS servers. Two directions need forwarding:

- **Office to cloud**: on-premises DNS servers **forward** queries for cloud private zones to an **inbound endpoint** in the cloud network.
- **Cloud to office**: cloud resolvers forward queries for company names (`corp.example.com`) through an **outbound endpoint** or **forwarding rules** to the office DNS servers.

The services:

| Cloud | Inbound and outbound |
|---|---|
| AWS | Route 53 Resolver inbound and outbound endpoints, with forwarding rules |
| Azure | Azure DNS Private Resolver, with inbound and outbound endpoints and forwarding rulesets |
| Google Cloud | Cloud DNS inbound server policies and forwarding zones |

Both directions travel over the VPN or dedicated connection, so routes and firewall rules must allow DNS (UDP and TCP 53) between the resolvers.

## Worked example

```bash
# From a VM in the linked network
$ dig +short mystore.blob.core.windows.net
mystore.privatelink.blob.core.windows.net.
10.10.4.5

# From a VM in a peered network without the zone link
$ dig +short mystore.blob.core.windows.net
mystore.privatelink.blob.core.windows.net.
blob.xyz12prdstr01a.store.core.windows.net.
203.0.113.77
```

The fix is to link the `privatelink.blob.core.windows.net` zone to the peered network too, or to resolve through a central resolver that can see it.

## Try it

1. On a cloud VM, run `dig +short` for a name in a private zone, then run the same query from your laptop and compare.
2. If you have a private endpoint, look up its service name from inside and outside the network and note the CNAME chain.
3. In the cloud console, list which networks each private zone is linked to.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Linking a private zone to one network and forgetting peered or spoke networks.
- Testing DNS from a laptop when the problem is inside a specific network.
- Forgetting to allow DNS traffic between office resolvers and cloud resolver endpoints.
- Overriding a VM's resolver with a public one and losing private names.

## Key terms

- **Private zone**: a DNS zone visible only to the networks it is linked to.
- **Split horizon**: different answers for the same name inside and outside.
- **Private endpoint**: a private address in your network for a managed service.
- **Inbound endpoint**: a resolver address in the cloud that on-premises servers forward to.
- **Outbound endpoint / forwarding rule**: how cloud resolvers forward company names to on-premises servers.
