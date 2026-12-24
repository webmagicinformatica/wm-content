# Routing: route tables, longest prefix match, default routes and next hops

A virtual machine in a private subnet can reach the database next door but not the internet. Another one reaches the internet but not the office over the VPN. In both cases the machines, the firewall and the application are fine: a route is missing or points the wrong way. Reading a route table is one of the most useful skills in cloud networking, and it takes one rule.

Route tables are road signs. At each junction you follow the most specific sign that matches your destination, and "all other destinations" is the motorway.

## What a route is

A **router** forwards each packet by looking up its **destination address** in a **route table**. Each route has:

- a **destination prefix**, such as `10.0.2.0/24`;
- a **next hop**: another router's address, an interface, or a gateway (an internet gateway, a NAT gateway, a VPN, a peering connection, a firewall appliance).

Every host has a small route table too. On Linux, `ip route` shows it.

## Longest prefix match

When several routes match, the **most specific** one wins: the route with the longest prefix.

| Route | Next hop |
|---|---|
| `10.0.0.0/16` | local |
| `10.0.2.0/24` | firewall appliance |
| `192.168.0.0/16` | VPN |
| `0.0.0.0/0` | internet gateway |

A packet to `10.0.2.7` matches both `10.0.0.0/16` and `10.0.2.0/24`; the `/24` is longer, so it goes to the firewall. A packet to `10.0.5.9` matches only the `/16`, so it stays local. A packet to `203.0.113.10` matches only `0.0.0.0/0`.

## The default route

`0.0.0.0/0` (and `::/0` for IPv6) is the **default route**: it matches everything, so it is used only when nothing more specific matches. In a cloud network it usually points to an internet gateway for public subnets, to a NAT gateway for private subnets, or to a firewall when all traffic must be inspected.

## The local route

Every cloud network has a **local route** for its own address range, so subnets in the same network reach each other directly. In AWS, Azure and Google Cloud you can't delete it. You can still steer some of that traffic through a firewall: with more specific routes in AWS and Azure, and with policy-based routes in Google Cloud.

## Static and dynamic routes

- **Static routes** are written by hand or by your infrastructure code. Clouds call them **user-defined routes** (Azure) or **custom routes** (Google Cloud), or simply routes in a route table (AWS).
- **Dynamic routes** are learned from other routers with a routing protocol. Between networks, that protocol is **BGP**. Cloud VPN gateways, AWS Direct Connect, Azure ExpressRoute and Cloud Interconnect exchange routes with your routers over BGP, so new office ranges appear without manual changes.

## Return traffic needs a route too

A conversation has two directions. If the server has no route back to the client, or the reply takes a different path through a stateful firewall that never saw the request (**asymmetric routing**), the connection fails even though the request arrived. When a connection hangs after the first packet, check the return path.

A Linux machine acting as a router also needs **IP forwarding** switched on (`net.ipv4.ip_forward=1`); otherwise it drops packets that aren't addressed to itself.

## Worked example

```bash
$ ip route
default via 10.0.1.1 dev eth0
10.0.1.0/24 dev eth0 proto kernel scope link src 10.0.1.10
192.168.50.0/24 via 10.0.1.254 dev eth0

$ ip route get 192.168.50.20
192.168.50.20 via 10.0.1.254 dev eth0 src 10.0.1.10
```

The host sends local traffic straight out of `eth0`, traffic to `192.168.50.0/24` to a VPN router at `10.0.1.254`, and everything else to the default gateway `10.0.1.1`. `ip route get` asks Linux which route it would really use.

## Try it

1. Run `ip route` on a Linux machine and name the default gateway.
2. Run `ip route get 8.8.8.8` and `ip route get` with an address in your own subnet, and compare the answers.
3. In a cloud console, open a subnet's route table and find its local route and its `0.0.0.0/0` route.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Adding a route on one side and forgetting the return route on the other.
- Expecting a less specific route to win because it was added later; only the prefix length decides.
- Forgetting IP forwarding on a Linux router or a firewall appliance (and, on AWS, the source/destination check).
- Pointing a private subnet's default route at an internet gateway and wondering why machines without public addresses still can't get out.

## Key terms

- **Route table**: the list of destination prefixes and next hops a router uses.
- **Next hop**: where a matching packet is sent next.
- **Longest prefix match**: the rule that the most specific matching route wins.
- **Default route**: `0.0.0.0/0` or `::/0`, used when nothing more specific matches.
- **BGP**: the routing protocol networks use to exchange routes.
