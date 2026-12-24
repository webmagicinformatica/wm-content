# Shared networking lessons (`net.*`, wave 9: CB43 Networking for Cloud and DevOps)

Wave 9 (24 Dec 2026). CB43 builds a vendor-neutral networking course for cloud and DevOps engineers. It reuses the
networking lessons already in the AWS, Azure, Google Cloud, Kubernetes and Linux registries (`aws-associate-shared.md`,
`azure-shared.md`, `gcp-shared.md`, `k8s-shared.md`, `core-net.11`, `linux-for-beginners.12`/`.14`) and writes new
lessons only for the gaps: the protocol and design fundamentals no single-vendor lesson teaches.

**Rule:** before writing a lesson about IP addressing, subnetting, routing, NAT, TCP/UDP, DNS, HTTP, TLS, proxies,
load balancing, firewalls, VPNs or packet captures, look here and in `lessons/` on `main`. If a key fits, list it. If
you need one that isn't here, take the next free number, add a row here in the same pull request and merge it early.
Lessons are written course-neutral: no course name, no "in this course", no exam names or section numbers in the
script; "next" only by topic.

**Family and owner:** `net.*`, written by CB43 (`networking-for-cloud-and-devops`), branch
`claude/cb43-networking`. It replaces the unwritten `core-net.01`-`.10` plan in `library.json` (same scope, deeper);
`core-net.11` (troubleshooting toolkit) is written and reused as is. Nearby: `cloud-fund.15`-`.18` (CB44) compare
the three clouds' networks at beginner level; `net.22`/`.23` go deeper on the differences that bite and on
connecting cloud networks.

| Key | Title | Minutes |
|---|---|---|
| `net.01` | How data moves: packets, layers, encapsulation and the TCP/IP model | 7 |
| `net.02` | The local network: Ethernet, MAC addresses, ARP and switches, and what changes in a cloud network | 6 |
| `net.03` | IPv4 addresses: public and private ranges, and the special addresses | 6 |
| `net.04` | CIDR and subnetting without fear | 8 |
| `net.05` | IPv6 for cloud engineers: addresses, prefixes and dual stack | 7 |
| `net.06` | Planning address space for cloud networks: no overlaps, reserved addresses and room to grow | 6 |
| `net.07` | Routing: route tables, longest prefix match, default routes and next hops | 7 |
| `net.08` | NAT: how private addresses reach the internet, and what gets in | 6 |
| `net.09` | TCP: ports, the three-way handshake, connection states, resets and timeouts | 7 |
| `net.10` | UDP and QUIC: when not to use TCP | 5 |
| `net.11` | DNS: how a name becomes an address, resolvers, caching and TTL | 7 |
| `net.12` | DNS records and zones: A, AAAA, CNAME, alias, MX, TXT, NS, SOA and CAA, and delegation | 7 |
| `net.13` | Private DNS: private zones, split horizon and resolving between cloud and on-premises | 6 |
| `net.14` | HTTP for engineers: methods, status codes, headers, HTTP/2 and HTTP/3 | 7 |
| `net.15` | TLS and certificates: the handshake, chains, SNI, mutual TLS and shorter certificate lifetimes | 8 |
| `net.16` | Proxies, reverse proxies and API gateways | 6 |
| `net.17` | Load balancers: layer 4 and layer 7, algorithms, health checks and TLS termination | 7 |
| `net.18` | CDNs and caching at the edge: cache keys, cache headers, origins and invalidation | 6 |
| `net.19` | Firewalls: stateful and stateless filtering, allow lists and the security group model | 7 |
| `net.20` | VPNs and tunnels: IPsec, WireGuard, site-to-site and remote access | 7 |
| `net.21` | Reaching private servers safely: bastions, session managers and identity-aware proxies | 6 |
| `net.22` | One model, three clouds: VPC, VNet and Google Cloud VPC differences that bite | 8 |
| `net.23` | Connecting cloud networks: peering, hub and spoke, transit and private endpoints | 7 |
| `net.24` | Packet captures: tcpdump and Wireshark for cloud engineers | 7 |
| `net.25` | Troubleshooting cloud connectivity: a method, flow logs and the clouds' path analysers | 8 |
