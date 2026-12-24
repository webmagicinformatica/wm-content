# NAT: how private addresses reach the internet, and what gets in

A server in a private subnet runs `apt update` and it works, even though the server has only a `10.x` address that the internet can't route. Yet when you try to connect to that server from outside, nothing answers. Both facts come from the same mechanism: **network address translation (NAT)**.

Think of a hotel switchboard. Guests call out through it, and it remembers who called whom, so returning calls reach the right room. A stranger who calls asking for "room 412" without an existing call gets nowhere.

## Source NAT and port address translation

**Source NAT (SNAT)** rewrites the **source address** of outgoing packets from a private address to a public one, and rewrites the **destination** of the replies back again.

Usually many private machines share one public address. To tell their connections apart, the NAT device also rewrites the **source port**. This is **port address translation (PAT)**, also called **masquerading** on Linux. The NAT device keeps a **connection table**:

| Inside (private) | Outside (public) | Remote |
|---|---|---|
| `10.0.2.15:51834` | `203.0.113.5:40001` | `198.51.100.20:443` |
| `10.0.2.16:51834` | `203.0.113.5:40002` | `198.51.100.20:443` |

When a reply arrives at `203.0.113.5:40002`, the table says it belongs to `10.0.2.16:51834`.

## What gets in

A reply matches an existing entry, so it is let through. An **unsolicited** inbound packet, a new connection started from outside, matches nothing, so the NAT device has nowhere to send it and drops it. That is why outbound-only NAT is the standard way to let private subnets reach the internet for updates and APIs without being reachable from it.

That blocking is a side effect, not a security policy. **NAT is not a firewall**: you still need firewall rules to say what is allowed, inside and out.

## Destination NAT

**Destination NAT (DNAT)**, also called **port forwarding**, works the other way: it maps a public address and port to a private server, so `203.0.113.5:8080` reaches `10.0.2.20:80`. Load balancers do a managed version of this, with health checks and many backends.

## NAT in the cloud

Each cloud has a managed NAT service for private subnets:

- **AWS NAT gateway**: zonal (one per Availability Zone, placed in a public subnet) or, since November 2025, **regional**, one gateway that expands across Availability Zones automatically.
- **Azure NAT Gateway**: attached to subnets. Virtual networks created since 31 March 2026 have private subnets by default, so an explicit outbound method such as NAT Gateway is the recommended way out.
- **Google Cloud NAT**: configured on a Cloud Router for a region; no VM to manage.

All three charge per hour and per gigabyte processed. Traffic from private subnets to the provider's own services (object storage, container registries) can avoid NAT with **private endpoints** or private service access, which is cheaper and keeps traffic off the internet path.

## Limits to know

- **Source port exhaustion**: one public address has about 64,000 source ports per remote destination address and port. Many connections to the same API can run out; add addresses to the NAT or reuse connections.
- **Idle timeouts**: the NAT forgets quiet connections after a while, and the next packet gets reset. Keepalives help long-lived connections.
- **The remote side sees the NAT address**: a partner's allow list must include your NAT's public addresses, not your servers' private ones.

## Worked example

Linux can do both kinds of NAT with nftables:

```bash
sudo nft add table ip nat
sudo nft add chain ip nat postrouting '{ type nat hook postrouting priority 100 ; }'
sudo nft add rule ip nat postrouting ip saddr 10.0.2.0/24 oifname "eth0" masquerade

sudo nft add chain ip nat prerouting '{ type nat hook prerouting priority -100 ; }'
sudo nft add rule ip nat prerouting iifname "eth0" tcp dport 8080 dnat to 10.0.2.20:80
```

The first rule masquerades traffic from the private subnet as it leaves `eth0`. The second forwards port 8080 on the router to a web server inside. The machine also needs IP forwarding switched on.

## Try it

1. On a machine behind a home router, compare `ip -4 addr` with the address `curl -s https://checkip.amazonaws.com` reports. The difference is NAT.
2. On a Linux router you control, list the connection tracking table with `sudo conntrack -L` (from the `conntrack` package) while you browse.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Treating NAT as a firewall and skipping inbound rules.
- Giving a partner your servers' private addresses for their allow list.
- Sending large volumes of traffic to the provider's own services through a paid NAT gateway instead of a private endpoint.
- Forgetting keepalives on long-lived connections behind NAT.

## Key terms

- **SNAT**: rewriting the source address of outgoing traffic.
- **PAT / masquerade**: SNAT that also rewrites ports so many machines share one address.
- **DNAT / port forwarding**: rewriting the destination so outside traffic reaches an inside server.
- **Connection table**: the NAT device's record of active translations.
- **Port exhaustion**: running out of source ports for connections to one destination.
