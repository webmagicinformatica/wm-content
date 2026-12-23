# Shared networking: Shared VPC, VPC Network Peering, Network Connectivity Center and Private Service Connect

Your company follows the advice of one project per application per environment. Now there are thirty projects, and each team has built its own VPC network. The payments service can't reach the shared database, two teams picked the same IP range, and the security team wants one place to manage firewall rules. Google Cloud has four tools for connecting networks across projects. Knowing which one fits is a common exam question.

## Shared VPC: one network, many projects

With **Shared VPC**, one **host project** owns a VPC network, and **service projects** attached to it deploy resources into its subnets.

| Who | Typical role | Manages |
|---|---|---|
| Shared VPC Admin | `roles/compute.xpnAdmin` on the organization or a folder | Which projects are hosts, which are attached |
| Network and security admins | Network Admin, Security Admin in the host project | Subnets, routes, firewall rules, Cloud NAT |
| Service project teams | `roles/compute.networkUser` on specific subnets | Their own VMs, GKE clusters and serverless connectors in those subnets |

The network team keeps central control of addressing and firewalls, while application teams keep their own projects for billing, quotas and IAM. Shared VPC works within one organization, and it is the usual starting point for an enterprise layout: often one host project per environment, such as `net-host-prod` and `net-host-nonprod`.

## VPC Network Peering: two networks, privately

**VPC Network Peering** connects two VPC networks so they exchange routes and reach each other on internal IP addresses. The networks can be in different projects or organizations, and each side keeps its own administration. Both sides must create the peering.

Two rules matter:

- **Non-transitive**: if A peers with B and B peers with C, A cannot reach C through B.
- **No overlapping ranges**: subnet IP ranges must not overlap across the peered networks.

Peering suits a small number of connections between networks with separate owners. As the number grows, a full mesh of peerings becomes hard to manage, and per-network peering limits apply; check the current quotas page.

## Network Connectivity Center: a hub with spokes

**Network Connectivity Center (NCC)** is a hub-and-spoke model. You create a **hub** and attach **spokes**:

- **VPC spokes**: VPC networks, possibly in different projects, that the hub connects to each other.
- **Hybrid spokes**: Cloud VPN tunnels, Cloud Interconnect VLAN attachments or router appliances that reach on-premises or other clouds.

Unlike peering, connectivity through the hub is **transitive**: every VPC spoke can reach every other one, and hybrid spokes can give site-to-site connectivity, depending on the hub's topology and configuration. It is the scalable answer when many VPCs, or many sites, need to talk. Check the current documentation for supported topologies and limits.

## Private Service Connect: services through private endpoints

**Private Service Connect (PSC)** is about reaching **services**, not joining networks. A consumer creates an **endpoint**, an internal IP address in its own VPC, that forwards to:

- **Google APIs**, such as Cloud Storage or BigQuery, so traffic to them never needs an external IP address.
- **Published services**: a producer, in another project or organization or a SaaS vendor, publishes a service behind a **service attachment**, and consumers connect to it.

Only the service is exposed, not the producer's whole network, and the consumer's and producer's IP ranges may overlap. Access is one direction: the consumer calls the service.

## Choosing: a decision table

| Situation | Choose |
|---|---|
| Central network team, many application projects in one organization | Shared VPC |
| Two networks with separate owners need private connectivity, few connections | VPC Network Peering |
| Many VPCs or sites need transitive connectivity, or on-premises reaches several VPCs | Network Connectivity Center |
| Consume one service privately, possibly across organizations or with overlapping ranges | Private Service Connect |
| Reach Google APIs on internal IP addresses | Private Service Connect endpoint for Google APIs |

## Worked example: three exam-style scenarios

1. *A platform team must control all firewall rules, while 20 application teams deploy their own GKE clusters in their own projects.* Shared VPC: a host project per environment, with `compute.networkUser` granted to each team on its subnets.
2. *A company has twelve VPC networks after an acquisition, and each must reach the others and the on-premises data center over Cloud Interconnect.* Network Connectivity Center: VPC spokes for the twelve networks and a hybrid spoke for the Interconnect. Peering would be a mesh, and it is not transitive.
3. *A partner exposes an internal API, and your VPC uses the same 10.0.0.0/16 range as theirs.* Private Service Connect: the partner publishes a service attachment, and you create an endpoint. Overlapping ranges rule out peering.

## Try it

1. In your lab project, open **VPC network > VPC networks** and look at the `default` network and its subnets per region.
2. Open **Network Connectivity > Network Connectivity Center** and read the hub and spoke options without creating anything.
3. Open **Network services > Private Service Connect** and look at the **Connected endpoints** and **Published services** tabs.
4. Nothing is created, so there is nothing to clean up. Creating hubs, VPN tunnels or endpoints can cost money, so check the current pricing pages before you experiment.

## Exam tips

- Peering is non-transitive and needs non-overlapping ranges. Any answer that relies on A reaching C through B over peering is wrong.
- "Central network team, application teams keep their own projects" is Shared VPC.
- "Many VPCs, transitive, hybrid" points to Network Connectivity Center.
- "Overlapping IP ranges", "expose one service" or "a SaaS producer" points to Private Service Connect.
- Shared VPC grants `compute.networkUser` at the subnet level for least privilege.

## Key terms

- **Host project**: the project that owns a Shared VPC network.
- **Service project**: a project attached to a host project that uses its subnets.
- **Non-transitive**: connectivity that does not pass through a middle network.
- **Hub and spoke**: a central hub connecting many networks, the model of Network Connectivity Center.
- **Endpoint**: an internal IP address in a consumer VPC that reaches a service through Private Service Connect.
- **Service attachment**: what a producer creates to publish a service through Private Service Connect.
