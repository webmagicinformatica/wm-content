# The local network: Ethernet, MAC addresses, ARP and switches, and what changes in a cloud network

Two servers sit in the same subnet. One knows the other's IP address, `10.0.1.20`, but an IP address alone can't put a frame on the wire. Before the first packet leaves, the sender has to find out which network card owns that address. On a local network that job belongs to Ethernet, MAC addresses and ARP, and in a cloud network the provider quietly does most of it for you.

Think of shouting across an open office, "Who is Priya?", and Priya waving back. In a cloud network there is a receptionist who already knows every desk and answers for her.

## MAC addresses and frames

Every network interface has a **MAC address**, 48 bits written as six pairs of hex digits, such as `02:42:ac:11:00:02`. Within one local network (one **layer 2 segment**), data moves in **frames** addressed from one MAC address to another. A MAC address only matters on the local link: a router throws the old frame away and builds a new one for the next link.

## Switches

A **switch** connects the machines on a local network. It learns which MAC address sits behind which of its ports by reading the source address of every frame, and keeps a table of them. When a frame arrives for a known MAC address, the switch sends it only out of that port. A frame for an unknown address, or a **broadcast** frame (destination `ff:ff:ff:ff:ff:ff`), goes out of every port.

A **VLAN** splits one physical switch into several separate layer 2 networks. Machines in different VLANs can't reach each other without a router, even when they share the same switch.

## ARP: from IP address to MAC address

The **Address Resolution Protocol (ARP)** maps an IPv4 address to a MAC address on the local network:

1. The sender broadcasts: "Who has `10.0.1.20`? Tell `10.0.1.10`."
2. The owner of `10.0.1.20` replies directly (unicast): "`10.0.1.20` is at `02:42:0a:00:01:14`."
3. The sender stores the answer in its **neighbour table** (the ARP cache) for a while, so it doesn't ask again for every packet.

On Linux, `ip neigh` shows the table. IPv6 doesn't use ARP; it uses **Neighbor Discovery**, which does the same job with ICMPv6 messages.

## The one decision every host makes

Before sending a packet, a host compares the destination with its own subnet:

- **Same subnet**: send it directly. ARP for the destination's MAC address.
- **Different subnet**: send it to the **default gateway** (the router). ARP for the gateway's MAC address, not the destination's.

This is why a wrong subnet mask or a wrong gateway breaks connectivity in confusing ways. With a wrong mask, the host either looks for a remote machine on the local wire or sends local traffic to the router. With a wrong gateway, local traffic works but nothing outside the subnet answers.

## What changes in a cloud network

Amazon VPC, Azure Virtual Network and Google Cloud VPC are **software-defined**. There is no physical switch you manage, and the provider's network fabric delivers every packet:

- **No broadcast or multicast by default.** Frames aren't flooded to every machine.
- **The provider answers ARP itself.** It knows which interface owns each address, because you assigned it through the cloud's API.
- **Every subnet has a provider router** at a fixed address (for example the first usable address in the subnet), which is the default gateway.
- **Moving an IP address** between machines happens through the cloud's API (reassigning a secondary IP or an Elastic IP, for example), not with network tricks.

So some on-premises techniques don't work as they are in a VPC: failover by **gratuitous ARP** (a machine announcing "this IP is mine now"), clustering software that relies on **multicast**, and anything that expects to see other machines' traffic on the wire. Cloud designs use load balancers, health checks and API calls instead.

## Worked example

Host A is `10.0.1.10/24` with gateway `10.0.1.1`.

| A sends to | Same subnet? | A sends ARP for | Frame goes to |
|---|---|---|---|
| `10.0.1.20` | Yes | `10.0.1.20` | Host B |
| `10.0.2.30` | No | `10.0.1.1` | The router |
| `203.0.113.10` | No | `10.0.1.1` | The router |

## Try it

1. On a Linux machine, run `ip -br addr` and `ip route` to see your address, subnet and default gateway.
2. Run `ip neigh` to see the neighbour table. You should see at least your gateway with a MAC address.
3. Ping another machine on your network (or your gateway) and run `ip neigh` again to see the new or refreshed entry.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Expecting a cloud network to forward broadcast or multicast traffic like a physical switch.
- Relying on gratuitous ARP for failover in a VPC instead of the cloud's API or a load balancer.
- Setting the wrong subnet mask, so a host tries to reach a remote address directly on the local link.
- Thinking ARP crosses routers. It only works within one local network.

## Key terms

- **MAC address**: the hardware address of a network interface, used within one local network.
- **Frame**: the unit of data at the link layer, addressed by MAC address.
- **Switch**: a device that learns MAC addresses and forwards frames to the right port.
- **ARP**: the protocol that finds the MAC address for an IPv4 address on the local network.
- **Default gateway**: the router a host sends traffic to when the destination is outside its subnet.
