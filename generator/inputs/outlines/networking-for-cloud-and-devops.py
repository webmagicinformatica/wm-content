"""The planned outline of Networking for Cloud and DevOps (wm-lms BLUEPRINT v81, CB43-02).

Planned in a Claude session; the lessons, scripts, quizzes and labs are written in the session too (owner, 22 Dec:
no API key), in the generator's formats and saved with tools/ingest_answers.py. Run once to write courses/<slug>.yaml
and the lesson and lab meta files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/networking-for-cloud-and-devops.py

The net.* lessons are shared library lessons (registry: generator/inputs/net-shared.md) and are written
course-neutral. Cloud and Kubernetes sections reuse the written aws-net.*, az-admin.*, az-arch.*, gcp-core.*,
k8s-core.* and k8s-security.* lessons.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "networking-for-cloud-and-devops"

WHERE = ("a GitHub Codespace on your own copy of the lab repository (Docker-in-Docker, so the container may create "
         "network namespaces), with iproute2, nftables, tcpdump, dig, openssl, curl and Docker")


def L(title, minutes, after, covers, show, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, analogy=""):
    """A new shared library lesson (net.*), written course-neutral so other courses can reuse it."""
    return L(title, minutes, after, covers, show, kind="new", ref=ref, analogy=analogy)


def R(ref, title):
    """A library lesson reused as written: its title, length and brief are the library's. It keeps its one
    existing video (whose job must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    if not meta.get("shared"):
        # another course's own lesson (Linux: Zero to Pro), listed by its key: one lesson, many courses (P10-12)
        item.update(ref=None, key=ref, kind="course")
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="10%", env="codespaces"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


KEEP = "Stop the Codespace when you take a break; `scripts/reset.sh` removes every namespace and container the labs made."
FREE = ("Everything this lab creates is free (networks, subnets, route tables and firewall rules have no charge); it "
        "creates no virtual machine, NAT gateway or public IP address. Delete it at the end anyway.")

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: how networks carry your app",
    "lessons": [
        L("Start here: the networking a cloud and DevOps engineer needs", 5,
          "Explain why networking skills decide how fast you can ship and debug in the cloud, and describe the path and the lab setup.",
          ["most 'the app is broken' tickets in cloud and DevOps work are really network questions: a name that resolves wrong, a route that is missing, a firewall rule, a certificate, a health check",
           "what you will be able to do: read and plan IP address space, follow a packet through routes and NAT, read DNS, HTTP and TLS, choose load balancers and firewalls, build private connectivity, and debug any of it",
           "the path: how data moves, addressing and subnetting, routing and NAT, TCP and UDP, DNS, HTTP and TLS, load balancing and edges, security and private access, the cloud network model, then AWS, Azure and Google Cloud, Kubernetes networking, and troubleshooting",
           "vendor-neutral first, then each cloud: the same ideas carry across Amazon VPC, Azure Virtual Network and Google Cloud VPC",
           "the labs: a GitHub Codespace where Linux network namespaces become tiny computers and routers you wire together yourself; three optional cloud labs use only free resources in Cloud Shell",
           "how to study: watch, read the notes, do the lab, take the quiz; break things on purpose and watch the packets"],
          "a single request from a laptop to an app in the cloud, lit up hop by hop (name lookup, route, NAT, firewall, load balancer, TLS, app); then the course path as a road with stops.",
          analogy="Networking is the road system under every app: you can build a great shop, but if the roads, signs and gates are wrong, no customer arrives."),
        N("net.01", "How data moves: packets, layers, encapsulation and the TCP/IP model", 7,
          "Describe what happens to data between a browser and a server, layer by layer, and use the layer names engineers use.",
          ["data is split into packets; each packet carries addresses and is forwarded hop by hop, independently",
           "the TCP/IP model's four layers (link, internet, transport, application) and the OSI numbers people still say: layer 2, layer 3, layer 4, layer 7",
           "encapsulation: application data inside a TCP or UDP segment, inside an IP packet, inside an Ethernet frame; each layer adds a header and the receiver peels them off",
           "what each layer's address is: MAC address (link), IP address (internet), port (transport), names and URLs (application)",
           "why the layers matter in practice: a 'layer 4 load balancer' sees IPs and ports, a 'layer 7' one sees HTTP; security groups filter at layers 3 and 4; a WAF at layer 7",
           "MTU and fragmentation in one paragraph: the 1500-byte Ethernet default, why tunnels and VPNs lower it, and the 9001-byte jumbo frames some clouds allow inside a network"],
          "a letter being placed into envelopes inside envelopes (application, TCP, IP, Ethernet), then the envelopes opened at the other side; a table of layers with their address and example devices.",
          analogy="Sending a parcel: the gift (data) goes in a box labelled with the room (port), the box in a crate with the street address (IP), and the crate on a lorry that only knows the next depot (MAC)."),
        N("net.02", "The local network: Ethernet, MAC addresses, ARP and switches, and what changes in a cloud network", 6,
          "Explain how two machines on the same network find each other, and what a cloud virtual network does differently.",
          ["a MAC address identifies a network interface on the local link; frames are delivered by MAC address within one network",
           "switches learn which MAC address is on which port and forward frames only there; broadcasts go to every port",
           "ARP: 'who has 10.0.1.20? tell 10.0.1.10'; the reply gives the MAC; the answer is cached (`ip neigh`); IPv6 uses Neighbor Discovery instead",
           "the decision every host makes: is the destination in my subnet (send directly, ARP for it) or not (send to my default gateway, ARP for the gateway)",
           "VLANs in one paragraph: one switch split into separate layer 2 networks",
           "cloud virtual networks are software-defined: no broadcast or multicast by default, the provider answers ARP itself, and every subnet has a provider router at a fixed address; this is why some on-premises tricks (gratuitous ARP failover, multicast clustering) don't work in a VPC"],
          "two hosts on a switch, an ARP request broadcast and a unicast reply, the neighbour table filling; then the same two hosts in a cloud subnet where the provider's virtual switch answers.",
          analogy="ARP is shouting across an office 'Who is Priya?' and Priya waving back; the cloud network is a receptionist who already knows every desk and answers for her."),
    ],
    "labs": [
        LAB("Lab: Set up your network lab and look at a real network", 3, 25,
            ["Create your own copy of the lab repository from the files the guide gives, open it in a GitHub Codespace and run `scripts/setup.sh` (installs iproute2, nftables, tcpdump, dnsutils and friends).",
             "List your Codespace's interfaces, addresses, routes and neighbour table with `ip -br addr`, `ip route` and `ip neigh`, and name the default gateway.",
             "Create two network namespaces joined by a virtual Ethernet pair, give them addresses in 10.0.1.0/24, and ping one from the other.",
             "Capture the exchange with `tcpdump -e -n` and find the ARP request, the ARP reply and the ICMP packets with their MAC addresses.",
             "Flush the neighbour table and watch ARP happen again."],
            "The two namespaces ping each other, the capture shows an ARP who-has and is-at pair followed by ICMP echo request and reply, and you can say which MAC belongs to which namespace.",
            "Run `scripts/reset.sh` to delete the namespaces. " + KEEP),
    ],
    "quiz": {"focus": [
        "Which layer a MAC address, an IP address and a port belong to",
        "What encapsulation means and the order of headers on the wire",
        "What a layer 4 device can see compared with a layer 7 device",
        "Why tunnels and VPNs lower the usable MTU",
        "How a host decides whether to send directly or via its default gateway",
        "What ARP does and where its answers are cached",
        "What a switch learns and how it forwards frames",
        "What IPv6 uses instead of ARP",
        "Why broadcast and multicast tricks often fail in a cloud network",
        "Who answers ARP in a cloud virtual network",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "IP addressing and subnetting",
    "lessons": [
        N("net.03", "IPv4 addresses: public and private ranges, and the special addresses", 6,
          "Read an IPv4 address, tell public from private, and recognise the special ranges you meet in cloud work.",
          ["an IPv4 address is 32 bits written as four octets; the network part and the host part are split by a prefix length",
           "private ranges (RFC 1918): 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16; not routed on the internet, reused by every company and cloud network",
           "special ranges: 127.0.0.0/8 loopback, 169.254.0.0/16 link-local (and 169.254.169.254, the instance metadata address on AWS, Azure and Google Cloud), 100.64.0.0/10 shared address space used by carrier-grade NAT and some Kubernetes and cloud services, 0.0.0.0/0 meaning 'everywhere' in a route or rule",
           "documentation ranges 192.0.2.0/24, 198.51.100.0/24 and 203.0.113.0/24 for examples",
           "public IPv4 addresses are scarce and cost money in the cloud (AWS has charged per public IPv4 address per hour since February 2024), which is one more reason for private addressing and NAT",
           "a public address is reachable only if routes and firewalls allow it; private is not the same as secure"],
          "an address split into octets and bits; a map of the IPv4 space with the private, loopback, link-local, CGNAT and documentation blocks highlighted.",
          analogy="Private addresses are internal extension numbers: every company has an extension 201, and that only works because the switchboard (NAT) handles outside calls."),
        N("net.04", "CIDR and subnetting without fear", 8,
          "Split an address block into subnets and count the usable addresses in each, by hand and with a tool.",
          ["CIDR notation: 10.0.0.0/16 means the first 16 bits are the network; the rest are hosts; a /n block has 2^(32-n) addresses",
           "the quick table: /16 = 65,536, /20 = 4,096, /24 = 256, /26 = 64, /28 = 16; every extra bit halves the block",
           "network address, broadcast address and usable hosts on a classic network; the subnet mask (255.255.255.0 = /24)",
           "splitting a /16 into /24s (256 of them) or a /24 into four /26s; subnets must not overlap and must start on their own boundary",
           "clouds reserve addresses in every subnet (AWS and Azure keep 5, Google Cloud keeps 4), so a /28 gives 11 or 12 usable addresses, not 14",
           "checking work with `ipcalc` or Python's `ipaddress` module; 'is this address in this subnet?' as a one-line check"],
          "a /16 drawn as a long bar split into /24 slices, then one /24 split into four /26s with their first and last addresses labelled; a halving table.",
          analogy="Subnetting is slicing a cake: every cut halves a piece, and you can't hand out a slice that overlaps another."),
        N("net.05", "IPv6 for cloud engineers: addresses, prefixes and dual stack", 7,
          "Read an IPv6 address and prefix, and explain how dual-stack cloud networks and IPv6-only workloads behave.",
          ["128-bit addresses written as eight groups of hex; shortening rules (drop leading zeros, one `::` for the longest run of zero groups)",
           "prefixes: providers hand out a /56 to a VPC (AWS) and subnets are /64; no subnetting arithmetic pain and no NAT needed for size",
           "address types: global unicast (2000::/3), unique local (fc00::/7), link-local (fe80::/10), loopback ::1",
           "dual stack: a resource has both an IPv4 and an IPv6 address; DNS returns A and AAAA records; clients prefer IPv6 when it works (Happy Eyeballs)",
           "IPv6 addresses are globally routable, so outbound-only access uses an egress-only internet gateway (AWS) or firewall rules rather than NAT; NAT64 and DNS64 let IPv6-only workloads reach IPv4-only services",
           "why it matters now: public IPv4 costs money, Kubernetes and the three big clouds support dual stack, and some new services are IPv6-first"],
          "a full IPv6 address shrinking to its short form; a dual-stack VM with an A and an AAAA record; an IPv6-only subnet reaching an IPv4 service through NAT64.",
          analogy="IPv4 is a city that ran out of street numbers and shares them through receptionists; IPv6 gives every door its own number, so you lock doors instead of hiding them."),
        N("net.06", "Planning address space for cloud networks: no overlaps, reserved addresses and room to grow", 6,
          "Plan non-overlapping address ranges for several environments, regions and an office, with room to grow.",
          ["the expensive mistake: two networks with overlapping CIDRs can't be peered or routed together; fixing it later means rebuilding",
           "a simple plan: one large private block for the company (for example 10.0.0.0/8), carved by region and environment into /16s, then into subnets per tier and zone",
           "leave room: allocate bigger blocks than you need today, keep spare ranges for new regions, and size subnets for autoscaling, load balancers, Kubernetes Pod ranges and private endpoints",
           "avoid ranges that clash: on-premises networks, partner networks, home VPN ranges such as 192.168.0.0/24 and 192.168.1.0/24, Docker's default 172.17.0.0/16, Kubernetes Pod and Service ranges",
           "IP address management tools: Amazon VPC IPAM, Azure Virtual Network Manager IP address pools, and a written plan in the repository for smaller teams",
           "Kubernetes eats addresses: Pod IPs from the VPC (Amazon EKS default, Azure CNI) or from an overlay range (kubenet, Azure CNI Overlay, GKE alias ranges); plan them up front"],
          "a company address plan as a tree: 10.0.0.0/8 to regions to environments to subnets, with an office range and a Kubernetes Pod range shown so nothing overlaps; a red overlap that blocks a peering.",
          analogy="Planning addresses is like planning a city's street numbers before the city grows: renumbering later means every letter goes to the wrong house."),
    ],
    "labs": [
        LAB("Lab: Subnetting workbook with ipcalc and Python", 4, 25,
            ["Use `ipcalc` to read 10.20.0.0/16 and 10.20.4.0/22: network, broadcast, first and last host, and number of addresses.",
             "Split 10.20.0.0/16 into /20 blocks for four environments and one of them into /24 subnets for three tiers in three zones, with Python's `ipaddress` module (`subnets(new_prefix=...)`).",
             "Write a tiny script `scripts/overlap.py` that reports which pairs of CIDRs in `plan.txt` overlap, and fix the plan the guide gives until it reports none.",
             "Count the usable addresses in a /28 on AWS, Azure and Google Cloud after the reserved addresses.",
             "Shorten three IPv6 addresses and check them with Python's `ipaddress.ip_address(...).compressed`."],
            "`scripts/overlap.py plan.txt` prints 'no overlaps', and your workbook answers match the tools' output.",
            "Nothing to delete. " + KEEP, ui="0%"),
    ],
    "quiz": {"focus": [
        "How many addresses a given prefix length holds",
        "Which ranges are private under RFC 1918",
        "What 169.254.169.254 is used for in the cloud",
        "How many addresses AWS, Azure and Google Cloud reserve in each subnet",
        "Whether two given CIDR blocks overlap",
        "Splitting a block into equal subnets",
        "How to shorten an IPv6 address correctly",
        "Why IPv6 outbound-only access doesn't use NAT",
        "Why overlapping ranges block peering",
        "Which address ranges to avoid when planning a cloud network",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Routing and NAT",
    "lessons": [
        N("net.07", "Routing: route tables, longest prefix match, default routes and next hops", 7,
          "Read a route table and predict where a packet goes, in a Linux host and in a cloud network.",
          ["a router forwards each packet by looking up the destination in its route table; each route is a destination prefix and a next hop (an address, an interface or a gateway)",
           "longest prefix match: the most specific route wins (10.0.1.0/24 beats 10.0.0.0/16 beats 0.0.0.0/0)",
           "the default route 0.0.0.0/0 (and ::/0) catches everything else, usually towards the internet or a firewall",
           "the local route: every cloud network has a route for its own range that sends traffic between subnets directly, and in most clouds it can't be removed",
           "static routes and dynamic routing: BGP exchanges routes between networks (VPN and dedicated connections to the cloud use it); clouds call static ones user-defined or custom routes",
           "return traffic needs a route too: asymmetric routing breaks stateful firewalls; packets also need IP forwarding switched on in a Linux router (`net.ipv4.ip_forward=1`)",
           "`ip route get <address>` asks Linux which route it will use"],
          "a route table with four rows and three packets being matched to the longest prefix; a two-subnet network with a router in the middle and a return path drawn.",
          analogy="Route tables are road signs: at each junction you follow the most specific sign that matches your destination, and 'all other destinations' is the motorway."),
        N("net.08", "NAT: how private addresses reach the internet, and what gets in", 6,
          "Explain source NAT, port address translation and destination NAT, and what each does to connections.",
          ["source NAT rewrites a private source address to a public one on the way out and back again on the way in; port address translation (PAT, 'masquerade') lets many hosts share one public address by tracking ports",
           "NAT keeps a connection table; replies match an existing entry, unsolicited inbound connections don't, which is why outbound-only NAT is a common pattern for private subnets",
           "destination NAT (port forwarding) maps a public address and port to a private server; load balancers do a managed version of this",
           "cloud NAT services: AWS NAT gateway (zonal, or regional availability mode since November 2025), Azure NAT Gateway, Google Cloud NAT; each costs per hour and per gigabyte, so traffic to the provider's own services is better kept private with endpoints",
           "limits: source port exhaustion when many connections go to one destination, connection idle timeouts, and the fact that the remote side sees the NAT address (allow lists need it)",
           "NAT is not a firewall, even though it blocks unsolicited inbound traffic as a side effect"],
          "a private host's packet leaving through NAT with its source rewritten, the NAT table entry, and the reply rewritten back; an unsolicited packet from outside finding no entry and being dropped.",
          analogy="A hotel reception: guests call out through the switchboard, which remembers who called whom, so returning calls reach the right room; a stranger calling 'room 412' without a booking gets nowhere."),
        R("linux-for-beginners.12", "Linux networking: IP addresses, routes, ports and DNS settings"),
    ],
    "labs": [
        LAB("Lab: Build a router and NAT with network namespaces", 2, 35,
            ["Create three namespaces, `client` (10.0.1.10/24), `router` (10.0.1.1 and 10.0.2.1) and `server` (10.0.2.10/24), joined by two veth pairs; check that client can't reach server yet and read the error.",
             "Add default routes in client and server via the router, switch on IP forwarding in the router, and ping across; use `ip route get` to see the route chosen.",
             "Remove the server's return route and see one-way traffic in `tcpdump`, then put it back.",
             "Connect the router to the Codespace through a third veth pair and add an nftables masquerade rule so client reaches the internet; watch the source address change in two captures.",
             "Add a destination NAT rule that forwards port 8080 on the router to a small web server in `server`, and test it with curl from the Codespace."],
            "client pings server through router; client reaches an internet site with its source address rewritten to the router's; curl to the router's port 8080 returns the server's page; `nft list ruleset` shows the masquerade and DNAT rules.",
            "Run `scripts/reset.sh`. " + KEEP, ui="0%"),
    ],
    "quiz": {"focus": [
        "Which route longest prefix match chooses",
        "What the default route does",
        "What the local route in a cloud network does",
        "Why return traffic needs its own route",
        "What BGP is used for between networks",
        "The difference between source NAT and destination NAT",
        "How port address translation lets many hosts share an address",
        "Why unsolicited inbound connections fail through outbound NAT",
        "What causes source port exhaustion",
        "Why NAT is not a firewall",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Transport: TCP, UDP and ports",
    "lessons": [
        N("net.09", "TCP: ports, the three-way handshake, connection states, resets and timeouts", 7,
          "Read a TCP connection's life in a capture and tell a refused connection from a timeout from a reset.",
          ["ports identify the program: well-known server ports (22, 53, 80, 443, 5432) and ephemeral client ports (Linux 32768-60999); a connection is the 4-tuple of addresses and ports",
           "the three-way handshake: SYN, SYN-ACK, ACK; then data with sequence numbers and acknowledgements, retransmission when something is lost; FIN to close",
           "connection states you see in `ss`: LISTEN, SYN-SENT, ESTABLISHED, TIME-WAIT, CLOSE-WAIT; what a pile of each usually means",
           "refused (a RST straight back: nothing listens) versus timeout (silence: a firewall dropped it) versus reset mid-connection (an idle timeout, a proxy or a crash)",
           "idle timeouts on load balancers, NAT gateways and firewalls (often 350 seconds on AWS NAT gateways, 4 minutes by default on Azure) kill quiet long-lived connections; keepalives fix it",
           "flow control and congestion control in one paragraph: why throughput depends on latency, and why a long-distance transfer is slower than the link speed"],
          "a ladder diagram of the handshake, data and close; then three failing connections side by side: RST, silence and a mid-stream RST, each with the error message an app shows.",
          analogy="A TCP connection is a phone call: dial (SYN), 'hello?' (SYN-ACK), 'hi, it's me' (ACK), talk, then both say goodbye; a refused call is a busy tone, a timeout is ringing forever."),
        N("net.10", "UDP and QUIC: when not to use TCP", 5,
          "Explain what UDP gives up and gains, where it is used, and why HTTP/3 runs on QUIC over UDP.",
          ["UDP sends independent datagrams: no handshake, no delivery guarantee, no ordering; the application decides what to do about loss",
           "where UDP is used: DNS, NTP, DHCP, syslog, video and voice, games, VPNs (WireGuard, IPsec NAT traversal) and QUIC",
           "QUIC: reliable, encrypted streams built on UDP with TLS 1.3 inside; faster connection setup, no head-of-line blocking between streams, connections that survive an address change; HTTP/3 runs on it",
           "operational consequences: firewalls and load balancers must allow UDP 443 for HTTP/3 (browsers fall back to TCP if it's blocked), stateless filters need rules for replies, and UDP health checks are harder",
           "testing UDP: `nc -u`, `dig` for DNS; 'no reply' proves little for UDP, so test with the real protocol"],
          "TCP's handshake next to UDP's single datagram; a QUIC connection carrying several streams where one lost packet holds up only its own stream.",
          analogy="TCP is registered post with signatures; UDP is a postcard: cheap and fast, and if it matters whether it arrived, you ask."),
    ],
    "labs": [
        LAB("Lab: Watch TCP and UDP on the wire", 2, 25,
            ["Start a TCP listener with `nc -l` in `server` and connect from `client`; capture the handshake, a message and the close with `tcpdump -n`, and mark SYN, SYN-ACK, ACK and FIN.",
             "List the connection with `ss -tn` on both sides while it is open and name its state; close it and find TIME-WAIT.",
             "Connect to a port with nothing listening and capture the RST; then drop SYNs with an nftables rule in `server` and see the client time out instead.",
             "Send UDP datagrams with `nc -u`, capture them, and see that nothing confirms delivery.",
             "Run `dig` against a public resolver from the Codespace and capture the UDP query and answer on port 53."],
            "Your notes show a full handshake and close, a refused connection (RST) and a timed-out one (no reply) with the client errors for each, and a UDP exchange with no handshake.",
            "Run `scripts/reset.sh`. " + KEEP, ui="0%"),
    ],
    "quiz": {"focus": [
        "What identifies a TCP connection",
        "The order of the three-way handshake",
        "What a connection refused error means on the network",
        "What a timeout usually means",
        "Why idle long-lived connections get reset behind NAT or a load balancer",
        "What TIME-WAIT and CLOSE-WAIT indicate",
        "What UDP gives up compared with TCP",
        "Which common protocols use UDP",
        "Why HTTP/3 needs UDP 443 open",
        "How to test a UDP service meaningfully",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "DNS: names for everything",
    "lessons": [
        N("net.11", "DNS: how a name becomes an address, resolvers, caching and TTL", 7,
          "Follow a DNS lookup from the application to the authoritative server and explain why changes take time to appear.",
          ["the stub resolver in the operating system (`/etc/resolv.conf`, systemd-resolved) asks a recursive resolver; the recursive resolver walks root, top-level domain and authoritative servers",
           "caching at every step, controlled by each record's TTL; why 'DNS propagation' is really caches expiring; lower the TTL before a migration, not during it",
           "negative caching: a 'no such name' answer (NXDOMAIN) is cached too",
           "the cloud resolvers: every VPC or virtual network has a provider resolver (AWS at the VPC base address plus two and at 169.254.169.253, Azure at 168.63.129.16, Google Cloud at 169.254.169.254)",
           "DNS over UDP and TCP port 53, and encrypted DNS (DNS over HTTPS and DNS over TLS)",
           "`dig +trace` shows the walk; `dig @server` asks one server; the answer section, TTL and status tell the story"],
          "a lookup for app.example.com drawn as arrows: app to stub to recursive resolver to root, .com, example.com's servers and back, with caches filling and TTL counters ticking.",
          analogy="DNS is asking a librarian: they check their notes (cache) first, otherwise ask the national library, then the right shelf, and write the answer down for an hour."),
        N("net.12", "DNS records and zones: A, AAAA, CNAME, alias, MX, TXT, NS, SOA and CAA, and delegation", 7,
          "Choose the right record type for a job and delegate a subdomain to another DNS service.",
          ["a zone holds the records for a domain; NS records name its authoritative servers and the SOA record holds its serial and negative-cache TTL",
           "A and AAAA map a name to IPv4 and IPv6; CNAME makes a name an alias of another name; a CNAME can't sit at the zone apex or beside other records",
           "provider alias records (Route 53 alias, Azure DNS alias record sets) and CNAME flattening solve the apex problem for load balancers and CDNs",
           "MX for mail, TXT for verification and email policy (SPF, DKIM, DMARC), CAA to say which certificate authorities may issue for the domain, SRV for service discovery",
           "delegation: NS records in the parent zone hand a subdomain (dev.example.com) to another set of servers, for example a team's own cloud DNS zone",
           "dangling records: a CNAME pointing to a deleted cloud resource can be taken over; delete records with the resource"],
          "a zone file for example.com with each record type labelled; the apex with an alias to a load balancer; a delegation arrow from example.com's NS records to a dev subdomain zone.",
          analogy="A zone is a company phone directory: A records are desk numbers, a CNAME says 'see Priya's number', NS records say which directory is authoritative, and MX is the post room."),
        N("net.13", "Private DNS: private zones, split horizon and resolving between cloud and on-premises", 6,
          "Design name resolution for private cloud resources and for traffic between the cloud and an office.",
          ["private zones are visible only inside the networks they are linked to: Route 53 private hosted zones, Azure Private DNS zones, Cloud DNS private zones",
           "split horizon: the same name answers differently inside and outside (an internal address inside, a public one outside)",
           "private endpoints depend on DNS: the service's usual name must resolve to the private address inside your network (privatelink zones on Azure, private DNS options on AWS interface endpoints)",
           "hybrid resolution: on-premises servers forward cloud names to the cloud's inbound resolver endpoint; cloud networks forward company names out through outbound endpoints or forwarding rules (Route 53 Resolver endpoints, Azure DNS Private Resolver, Cloud DNS forwarding zones and server policies)",
           "a common failure: a private endpoint works from one network but not from a peered one, because the private zone isn't linked there",
           "test from the right place: `dig` from inside the network that has the problem"],
          "two views of db.internal.example.com (inside: 10.0.2.15; outside: no answer); an office DNS server forwarding to a cloud inbound endpoint and the cloud forwarding back through an outbound endpoint.",
          analogy="Split horizon is a building with two receptions: staff ask the inside desk and get the room number; visitors ask the front desk and only get the public entrance."),
    ],
    "labs": [
        LAB("Lab: Read DNS like an engineer", 3, 25,
            ["Use `dig +trace` to follow a lookup from the root servers to the answer for a well-known domain, and name each level.",
             "Compare the TTL in two answers a few seconds apart from the same resolver to see caching; ask a second public resolver and compare.",
             "Look up A, AAAA, CNAME, MX, TXT, NS, SOA and CAA records for real domains, and find a CNAME chain.",
             "Run a small local DNS server (CoreDNS in a container) with a private zone `lab.internal` and point a namespace at it; resolve the same name inside and outside the namespace to see split horizon.",
             "Break the zone on purpose (a typo in a name) and find it with `dig` status codes (NXDOMAIN versus NOERROR with no answer)."],
            "Your notes list each step of a `+trace`, a TTL counting down, one record of every type, and `dig @<local server> web.lab.internal` returning your private address while the public resolver returns NXDOMAIN.",
            "Stop the CoreDNS container (`docker rm -f coredns`) and run `scripts/reset.sh`. " + KEEP, ui="0%"),
    ],
    "quiz": {"focus": [
        "The difference between a stub resolver and a recursive resolver",
        "What a TTL controls and why changes appear slowly",
        "What NXDOMAIN means and that it is cached",
        "Where the provider resolver is in AWS, Azure and Google Cloud networks",
        "Why a CNAME can't be used at the zone apex and what alias records do",
        "What CAA, TXT and MX records are for",
        "How delegation of a subdomain works",
        "What split-horizon DNS is",
        "Why private endpoints depend on private DNS zones",
        "How on-premises and cloud resolvers forward to each other",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "HTTP, TLS, load balancers and the edge",
    "lessons": [
        N("net.14", "HTTP for engineers: methods, status codes, headers, HTTP/2 and HTTP/3", 7,
          "Read an HTTP exchange and explain what a status code or header says about where a problem is.",
          ["a request is a method, a path, headers and an optional body; a response is a status code, headers and a body",
           "methods and what safe and idempotent mean (GET, HEAD, POST, PUT, PATCH, DELETE) and why retries are safe only for idempotent ones",
           "status codes by family, and the ones that point at the network path: 301/302/307/308 redirects, 401 versus 403, 404, 429, 502 (the proxy got a bad answer or none), 503 (no healthy backend or overloaded), 504 (the proxy timed out waiting)",
           "headers that matter in operations: Host, Content-Type, Cache-Control, Location, Set-Cookie, Authorization, X-Forwarded-For and Forwarded, Strict-Transport-Security",
           "HTTP/1.1 keep-alive, HTTP/2 multiplexing over one TLS connection, HTTP/3 over QUIC; gRPC uses HTTP/2",
           "`curl -v`, `curl -I` and `curl --resolve` (test a server before DNS points at it)"],
          "a request and response laid out line by line with labels; a chain client to load balancer to app where each of 502, 503 and 504 is pinned to the hop that produced it.",
          analogy="An HTTP request is a form handed over a counter: the method is the kind of form, the headers are the boxes ticked, the status code is the stamp you get back."),
        N("net.15", "TLS and certificates: the handshake, chains, SNI, mutual TLS and shorter certificate lifetimes", 8,
          "Explain how TLS proves a server's identity and encrypts traffic, and fix the common certificate errors.",
          ["TLS gives encryption, integrity and server authentication; TLS 1.3 is current, TLS 1.2 still common, older versions are off",
           "the handshake in plain words: client hello with SNI (the hostname), server certificate, key agreement, then encrypted data; TLS 1.3 needs one round trip",
           "certificates: a public key bound to names (the Subject Alternative Name list) and signed by a certificate authority; the chain leaf to intermediate to root; servers must send the intermediates",
           "the usual errors: expired, name mismatch, incomplete chain, self-signed or private CA not trusted; `openssl s_client -connect host:443 -servername host` shows the chain",
           "certificate lifetimes are shrinking: the CA/Browser Forum maximum fell to 200 days on 15 March 2026 and falls to 100 days on 15 March 2027 and 47 days in 2029, so renewal must be automated (ACME, Let's Encrypt, cert-manager, AWS Certificate Manager, Azure Key Vault, Google Certificate Manager)",
           "mutual TLS: the client presents a certificate too; used between services and in service meshes",
           "TLS termination at a load balancer or proxy, and re-encryption to the backend when the path must stay encrypted"],
          "a handshake ladder between client and server with SNI, certificate and key agreement; a chain of three certificates with a missing intermediate breaking validation; a calendar showing 398, 200, 100 and 47 days.",
          analogy="A certificate is a passport: a trusted authority vouches that the name matches the face, it has an expiry date, and border control checks the issuer's stamp."),
        N("net.16", "Proxies, reverse proxies and API gateways", 6,
          "Tell a forward proxy from a reverse proxy and an API gateway, and know what each adds and breaks.",
          ["a forward proxy acts for clients (company egress proxies, `HTTPS_PROXY` and `NO_PROXY` variables); a reverse proxy acts for servers (nginx, Envoy, HAProxy, the cloud load balancers)",
           "what a reverse proxy adds: TLS termination, routing by host and path, compression, caching, rate limits, retries and timeouts",
           "what it changes: the backend sees the proxy's address, so the client's goes in X-Forwarded-For or Forwarded (and the PROXY protocol at layer 4); trust only headers set by your own proxy",
           "API gateways add API concerns: authentication, API keys, quotas, request validation and versioning (Amazon API Gateway, Azure API Management, Apigee)",
           "timeouts stack: client, proxy and app timeouts must fit together or you get 504s",
           "service meshes put a proxy beside every service, or on every node, for mutual TLS and traffic control"],
          "a forward proxy in an office egress path next to a reverse proxy in front of three app servers, with the X-Forwarded-For header added at the proxy.",
          analogy="A forward proxy is your company's travel desk booking for you; a reverse proxy is a hotel's reception that decides which staff member handles your request."),
        N("net.17", "Load balancers: layer 4 and layer 7, algorithms, health checks and TLS termination", 7,
          "Choose a layer 4 or layer 7 load balancer for a workload and debug a failing health check.",
          ["layer 4 load balancers forward TCP and UDP connections by address and port (fast, protocol-agnostic, can keep the client's source address); layer 7 ones understand HTTP and route by host, path and headers",
           "algorithms: round robin, least connections, hashing for stickiness; session affinity by cookie and why stateless apps don't need it",
           "health checks: protocol, path, port, interval, thresholds; a backend is taken out after failures and returned after passes; check a real readiness endpoint, not just 'port open'",
           "the classic health check failures: the firewall doesn't allow the load balancer's ranges, the path returns a redirect or 401, the app listens on 127.0.0.1",
           "public and internal load balancers; cross-zone balancing; connection draining (deregistration delay) for safe deploys",
           "where TLS ends: at the load balancer, passed through, or re-encrypted; global load balancers and DNS-based traffic managers for multi-region"],
          "one client spread across three backends with one turning red after failed health checks and traffic shifting away; a layer 4 and a layer 7 balancer side by side showing what each can see.",
          analogy="A layer 4 balancer is a car-park attendant who waves cars to free rows; a layer 7 one reads each driver's ticket and sends deliveries, staff and visitors to different gates."),
        N("net.18", "CDNs and caching at the edge: cache keys, cache headers, origins and invalidation", 6,
          "Explain how a CDN serves content close to users, control what it caches, and fix stale or uncached content.",
          ["a CDN has edge locations near users; a cache hit is served from the edge, a miss goes to the origin (a bucket, a load balancer, an app)",
           "Cache-Control (max-age, s-maxage, no-store, private), ETag and Last-Modified revalidation; the origin decides, the CDN can override",
           "the cache key: host, path and, only if needed, query strings, headers and cookies; adding too much to the key destroys the hit ratio, too little serves one user's content to another",
           "versioned file names (app.3f2a1c.js) beat invalidations; invalidations cost time and sometimes money",
           "edge features: TLS at the edge, web application firewalls, DDoS protection, edge functions; examples Amazon CloudFront, Azure Front Door, Cloud CDN and Cloudflare",
           "protect the origin so users can't bypass the CDN (origin access control, private origins, allow only the CDN)"],
          "users on three continents hitting nearby edges, one miss travelling to the origin and filling the cache; headers with max-age counting down; a versioned file name replacing an invalidation.",
          analogy="A CDN is a chain of local corner shops stocked from one central warehouse: most customers never travel to the warehouse, and the label on each box says how long it stays fresh."),
    ],
    "labs": [
        LAB("Lab: TLS with your own certificate authority", 2, 30,
            ["Inspect a real website's certificate chain with `openssl s_client -connect <host>:443 -servername <host> -showcerts` and read the issuer, names and expiry dates.",
             "Create a small private certificate authority and issue a server certificate for `web.lab.internal` with the right Subject Alternative Name, using `openssl`.",
             "Serve HTTPS with that certificate from an nginx container and call it with `curl -v`: first see the trust error, then trust your CA with `--cacert` and see it succeed.",
             "Break it three ways (wrong name with `--resolve`, an expired certificate made with a past validity window, a missing intermediate) and record each error message.",
             "Turn on HTTP/2 in nginx and confirm the protocol with `curl -v --http2`."],
            "`curl --cacert ca.crt https://web.lab.internal:8443` (with `--resolve`) returns the page over TLS 1.3 and HTTP/2, and your notes hold the exact error for each of the three broken cases.",
            "Run `docker compose down` in `tls/` and `scripts/reset.sh`. " + KEEP, ui="0%"),
        LAB("Lab: A reverse proxy and load balancer with health checks", 4, 30,
            ["Start three small web backends and an nginx reverse proxy with `docker compose up` from `lb/`, and send twenty requests to see round robin.",
             "Switch the upstream to least connections and add an `X-Forwarded-For` header; read the backends' logs to see the client address.",
             "Stop one backend and watch nginx's passive health checks take it out (failures and `max_fails`), then bring it back.",
             "Make one backend slow and set proxy timeouts so the proxy returns a 504; then make one backend return errors and find the 502.",
             "Add a host-based route so `api.lab.internal` and `www.lab.internal` go to different backends, and test with `curl -H 'Host: ...'`."],
            "Requests are spread across healthy backends, a stopped backend gets no traffic, you produced and explained a 502 and a 504, and the two host names reach different backends.",
            "Run `docker compose down` in `lb/`. " + KEEP, ui="0%"),
    ],
    "quiz": {"focus": [
        "Which hop usually produced a 502, a 503 and a 504",
        "Why only idempotent requests are safe to retry",
        "What SNI is for",
        "Why a server must send its intermediate certificates",
        "The current and coming maximum certificate lifetimes",
        "What mutual TLS adds",
        "The difference between a forward proxy and a reverse proxy",
        "How a backend learns the client's address behind a proxy",
        "When to choose a layer 4 or a layer 7 load balancer",
        "What a CDN cache key is and why it matters",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Network security and private access",
    "lessons": [
        N("net.19", "Firewalls: stateful and stateless filtering, allow lists and the security group model", 7,
          "Write firewall rules for a three-tier app and know which filters are stateful and which need rules for return traffic.",
          ["a firewall rule matches on source, destination, protocol and port and allows or denies; rules are evaluated by priority or order, with a default at the end",
           "stateful filters remember connections, so return traffic is allowed automatically; stateless filters judge every packet and need explicit rules for replies (ephemeral ports)",
           "the cloud split: AWS security groups (stateful, allow only, attached to interfaces) and network ACLs (stateless, ordered, per subnet); Azure network security groups (stateful, priorities, subnet or interface); Google Cloud firewall rules and Cloud NGFW policies (stateful, network-wide, targets by tags or service accounts)",
           "reference identities, not addresses: security group references, application security groups, service account targets",
           "a three-tier pattern: the internet to the load balancer on 443, the load balancer to the app on its port, the app to the database on 5432, nothing else; outbound rules matter too",
           "host firewalls (nftables, ufw, firewalld, Windows Firewall) as a second layer; next-generation firewalls and WAFs for inspection at layer 7"],
          "a three-tier app with three rule boxes and arrows for allowed flows; a stateful filter letting the reply back automatically next to a stateless one that needs an ephemeral-port rule.",
          analogy="A stateful firewall is a doorman who remembers who went out and lets them back in; a stateless one checks every person's pass both ways."),
        R("linux-for-beginners.14", "Firewalls on a Linux server: ufw and firewalld"),
        N("net.20", "VPNs and tunnels: IPsec, WireGuard, site-to-site and remote access", 7,
          "Explain how a VPN tunnel joins networks across the internet and choose site-to-site or remote access.",
          ["a tunnel wraps packets inside other packets (encapsulation again), here encrypted, so two private networks talk over the internet",
           "site-to-site VPNs join an office or data centre to a cloud network; remote-access (client) VPNs join one user's device",
           "IPsec: IKE negotiates keys, ESP carries traffic, UDP 500 and 4500 through NAT; route-based tunnels with BGP versus policy-based tunnels; the cloud VPN gateways use it (AWS Site-to-Site VPN, Azure VPN Gateway, Cloud VPN HA)",
           "WireGuard: small, modern, key pairs per peer, `AllowedIPs` acts as both routing and access list, UDP; used by many remote-access products and mesh VPNs",
           "design points: two tunnels for redundancy, non-overlapping address ranges, MTU and MSS clamping, monitoring tunnel state",
           "when a VPN isn't enough: dedicated private connections (AWS Direct Connect, Azure ExpressRoute, Cloud Interconnect) for steady bandwidth and latency"],
          "an office and a cloud network joined by two encrypted tunnels over the internet with BGP routes exchanged; a laptop with a remote-access tunnel; a packet shown inside its outer encrypted packet.",
          analogy="A VPN is a sealed armoured van on a public motorway: everyone sees the van, nobody sees inside, and it delivers between two private car parks."),
        N("net.21", "Reaching private servers safely: bastions, session managers and identity-aware proxies", 6,
          "Give engineers access to private servers without opening SSH or RDP to the internet.",
          ["the risk: SSH and RDP open to 0.0.0.0/0 are scanned within minutes; private servers should have no inbound admin ports from the internet",
           "a bastion (jump host) is one hardened entry point; `ssh -J` jumps through it; it still needs patching, keys and logging",
           "managed alternatives with identity and audit, no public addresses: AWS Systems Manager Session Manager and EC2 Instance Connect Endpoint, Azure Bastion, Google Cloud IAP TCP forwarding and OS Login",
           "zero trust access: every request is checked against identity and device, not network location; identity-aware proxies for web apps",
           "port forwarding through these tools for databases and dashboards, short-lived credentials, and session logs",
           "the checklist: no inbound 22/3389 from the internet, MFA, least privilege, recorded sessions"],
          "a private subnet with no inbound internet rules; three paths in: a bastion, a session manager over the provider's control channel, and an identity-aware proxy; a red 0.0.0.0/0 port 22 rule crossed out.",
          analogy="Instead of leaving the back door unlocked for staff, everyone enters through a staffed reception that checks ID, signs them in and escorts them."),
    ],
    "labs": [
        LAB("Lab: Firewall rules with nftables and a WireGuard tunnel", 3, 35,
            ["Rebuild the client, router and server namespaces with `scripts/topology.sh`, and start a web server and an SSH-like listener in `server`.",
             "Write a stateful nftables policy on the router: allow established and related traffic, allow client to server on port 80 only, drop the rest, and count the drops.",
             "Try the same with a stateless rule set (no connection tracking) and see why replies fail until you allow the return ports.",
             "Create two new namespaces, `office` and `cloud`, connected only through an 'internet' namespace, and join them with a WireGuard tunnel (`wg genkey`, `wg set`, `AllowedIPs`).",
             "Ping across the tunnel, capture on the 'internet' side to see only encrypted UDP, and lower the MTU to see why tunnels need it."],
            "client reaches server on port 80 but not on port 2222, `nft list ruleset` shows counters on the drop rule, and office pings cloud through `wg0` while the 'internet' capture shows only UDP datagrams to the WireGuard port.",
            "Run `scripts/reset.sh`. " + KEEP, ui="0%"),
    ],
    "quiz": {"focus": [
        "The difference between stateful and stateless filtering",
        "Which AWS, Azure and Google Cloud filters are stateful",
        "Why stateless rules need ephemeral port ranges",
        "How to reference identities instead of addresses in cloud firewall rules",
        "The minimum rules for a three-tier app",
        "What IKE and ESP do in IPsec",
        "What AllowedIPs does in WireGuard",
        "When a dedicated connection beats a VPN",
        "Why SSH and RDP shouldn't be open to the internet",
        "Which managed services give access to private servers without public addresses",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Cloud networks: one model, three clouds",
    "lessons": [
        N("net.22", "One model, three clouds: VPC, VNet and Google Cloud VPC differences that bite", 8,
          "Map the same network design onto Amazon VPC, Azure Virtual Network and Google Cloud VPC and avoid the differences that catch people out.",
          ["the shared model: a private address space, subnets, route tables, a way out to the internet, firewall rules, private access to the provider's services, and connections to other networks",
           "scope: an Amazon VPC and an Azure virtual network are regional with subnets in one Availability Zone (AWS) or spanning zones (Azure); a Google Cloud VPC network is global with regional subnets",
           "the way out: AWS needs an internet gateway and a route (and a NAT gateway for private subnets); Azure virtual networks created since 31 March 2026 have private subnets by default, so outbound needs a NAT gateway, a load balancer outbound rule or a public IP; Google Cloud needs an external IP or Cloud NAT",
           "default firewall stance: AWS security groups deny inbound and allow outbound; Azure NSGs have default rules that allow traffic inside the virtual network; Google Cloud has implied deny-ingress and allow-egress rules, and the default network adds permissive rules you should remove",
           "reserved addresses per subnet (5, 5 and 4), and the provider resolver and metadata addresses",
           "naming traps: 'gateway' means different things; Azure's 'service endpoints' and AWS 'gateway endpoints' are not private IPs; peering is not transitive in any of them"],
          "one three-tier design drawn three times side by side (AWS, Azure, Google Cloud) with the same boxes and the differences highlighted in colour: scope, outbound path, default rules.",
          analogy="Three car makers all sell cars with a wheel, pedals and lights, but the indicator stalk is on a different side in each, and that is the one you hit by mistake."),
        N("net.23", "Connecting cloud networks: peering, hub and spoke, transit and private endpoints", 7,
          "Choose how to connect many cloud networks and reach provider services privately.",
          ["peering joins two networks directly; it is not transitive (A-B and B-C doesn't give A-C) and needs non-overlapping ranges",
           "hub and spoke: shared services, firewalls and connections to on-premises live in a hub; spokes connect to it; transit services route between many networks (AWS Transit Gateway and Cloud WAN, Azure Virtual WAN and Virtual Network Manager, Google Cloud Network Connectivity Center)",
           "inspecting traffic between spokes means routing it through a firewall in the hub (user-defined routes, appliance mode, routing intent)",
           "private access to provider services: gateway endpoints and interface endpoints with AWS PrivateLink, Azure Private Link and private endpoints, Private Google Access and Private Service Connect",
           "publishing your own service privately to other teams or customers through PrivateLink or Private Service Connect without peering, even with overlapping ranges",
           "choose by scale and control: a few networks, peer them; many, use a hub or transit service; one service to many consumers, use private links"],
          "five networks first meshed with peering lines (and a missing transitive path), then redrawn as a hub with spokes and a firewall; a private endpoint inside a spoke reaching a storage service.",
          analogy="Peering is building a private road between two neighbours; a hub is a roundabout every road joins; a private endpoint is a delivery hatch from the shop straight into your building."),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Which cloud's VPC network is global and which are regional",
        "What Azure changed for outbound access in new virtual networks from March 2026",
        "What each cloud needs for private subnets to reach the internet",
        "The default inbound and outbound stance in each cloud",
        "How many addresses each cloud reserves per subnet",
        "Why peering is not transitive and what that means for designs",
        "What hub and spoke solves",
        "Which transit services each cloud offers",
        "What a private endpoint gives you",
        "How to publish a service privately to consumers with overlapping ranges",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Networking on AWS",
    "lessons": [
        R("aws-net.10", "Building a VPC: CIDR blocks, subnets, route tables, internet and NAT gateways, IPv6"),
        R("aws-net.01", "Security groups and network ACLs: stateful vs stateless filtering"),
        R("aws-net.11", "Private connectivity: gateway and interface endpoints, AWS PrivateLink and VPC peering"),
        R("aws-net.07", "Elastic Load Balancing: Application, Network and Gateway Load Balancers"),
        R("aws-net.08", "Amazon Route 53: records, alias records, routing policies and health checks"),
    ],
    "labs": [
        LAB("Lab (optional, AWS): Build a two-tier VPC with the AWS CLI in CloudShell", 2, 35,
            ["Open AWS CloudShell in your own account and set a Region; create a VPC 10.50.0.0/16 with `aws ec2 create-vpc` and tag it.",
             "Create a public and a private subnet in one Availability Zone, an internet gateway, and a public route table with 0.0.0.0/0 to the gateway; leave the private subnet on the main route table.",
             "Create two security groups: `web` allowing 443 from anywhere, and `db` allowing 5432 only from the `web` group (a group reference, not a CIDR).",
             "Add a network ACL rule set to the private subnet that allows the app tier's range on 5432 and the ephemeral return ports, and explain why the return rule is needed.",
             "Describe the route tables and the security group rules, and draw the VPC from what the CLI shows."],
            "`aws ec2 describe-route-tables` shows the public subnet with a 0.0.0.0/0 route to the internet gateway and the private one with only the local route, and the `db` group's rule references the `web` group.",
            "Run the guide's clean-up commands in order (security groups, network ACL, subnets, route table, detach and delete the internet gateway, VPC). " + FREE,
            where="AWS CloudShell in your own AWS account (free; the lab creates no instance, NAT gateway or public IP)", env="cloudshell", ui="30%"),
    ],
    "quiz": {"focus": [
        "What makes an AWS subnet public",
        "How a private subnet reaches the internet and the zonal and regional NAT gateway options",
        "What an egress-only internet gateway is for",
        "Security groups versus network ACLs in AWS",
        "Gateway endpoints versus interface endpoints",
        "When to use VPC peering and when Transit Gateway",
        "Choosing an Application, Network or Gateway Load Balancer",
        "What a Route 53 alias record is",
        "Route 53 routing policies and health checks",
        "Why a referenced security group is better than a CIDR",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Networking on Azure",
    "lessons": [
        R("az-admin.32", "Virtual networks and subnets: address spaces, planning and private subnets"),
        R("az-admin.36", "Network security groups and application security groups: rules, priorities and effective security rules"),
        R("az-admin.33", "Public IP addresses and outbound connectivity: Standard SKU, static addresses and NAT Gateway"),
        R("az-arch.06", "Choosing a load-balancing and routing service: Load Balancer, Application Gateway, Front Door and Traffic Manager"),
        R("az-admin.46", "Azure Network Watcher: connection troubleshoot, IP flow verify, next hop, flow logs and Connection Monitor"),
    ],
    "labs": [
        LAB("Lab (optional, Azure): A virtual network, NSGs and effective rules in Cloud Shell", 2, 30,
            ["Open Azure Cloud Shell (Bash) in your own subscription and create a resource group `rg-netlab` and a virtual network 10.60.0.0/16 with `web` and `db` subnets using `az network vnet create` and `az network vnet subnet create`.",
             "Check that both subnets are private (no default outbound access) and explain what a VM there would need to reach the internet.",
             "Create two application security groups and an NSG on the `db` subnet that allows 5432 only from the `web` ASG at priority 100, and denies other inbound virtual-network traffic at priority 4000.",
             "List the NSG's default rules and your rules in priority order and explain which rule a packet from `web` and one from the internet would hit.",
             "Read the virtual network's address space and subnets back with `az network vnet show` and draw the network."],
            "`az network nsg rule list --include-default` shows your allow rule at 100, your deny at 4000 and the default rules at 65000 and above, and you can explain the outcome for both test packets.",
            "Delete the resource group (`az group delete -n rg-netlab --yes`). " + FREE,
            where="Azure Cloud Shell in your own Azure subscription (free; the lab creates no VM, NAT gateway or public IP)", env="cloudshell", ui="30%"),
    ],
    "quiz": {"focus": [
        "How Azure plans virtual network address spaces and subnets",
        "What private subnets by default mean for outbound access",
        "Network security group priorities and default rules",
        "What application security groups add",
        "Effective security rules when an NSG sits on a subnet and an interface",
        "Outbound options: NAT Gateway, public IPs and load balancer outbound rules",
        "Choosing Load Balancer, Application Gateway, Front Door or Traffic Manager",
        "Which services are regional and which are global",
        "What IP flow verify and next hop show",
        "What Connection Monitor and flow logs are for",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Networking on Google Cloud",
    "lessons": [
        R("gcp-core.16", "VPC networks: global networks, regional subnets, IP ranges and routes"),
        R("gcp-core.17", "Firewall rules and Cloud NGFW policies: targets, network tags, secure tags and service accounts"),
        R("gcp-core.18", "Private and outbound access: static IPs, Cloud NAT, Private Google Access and Cloud DNS"),
        R("gcp-core.19", "Cloud Load Balancing: choosing a load balancer, and Network Service Tiers"),
        R("gcp-core.20", "Connecting networks: VPC Network Peering, Shared VPC, Cloud VPN and Cloud Interconnect"),
    ],
    "labs": [
        LAB("Lab (optional, Google Cloud): A custom VPC, firewall rules and a Connectivity Test in Cloud Shell", 2, 30,
            ["Open Cloud Shell in your own project, enable the Compute Engine and Network Management APIs, and create a custom-mode VPC network `netlab` with subnets in two regions.",
             "Add firewall rules: allow TCP 443 from anywhere to targets tagged `web`, allow TCP 5432 from the `web` tag to the `db` tag, and allow IAP's range 35.235.240.0/20 on TCP 22.",
             "List the rules with their priorities and explain the implied rules you can't see.",
             "Turn on Private Google Access on one subnet and read the routes the network created.",
             "Run a Connectivity Test between two internal addresses in the two subnets on port 5432 and read the analysis (it needs no VM for a configuration analysis between IP addresses)."],
            "`gcloud compute firewall-rules list --filter=network=netlab` shows your three rules, `gcloud compute routes list` shows the subnet routes in both regions, and the Connectivity Test result explains which rule allows or blocks the path.",
            "Delete the Connectivity Test, the firewall rules, the subnets and the network (commands in the guide). The network, "
            "subnets and firewall rules have no charge, and the lab creates no virtual machine, Cloud NAT or external IP; "
            "Connectivity Tests may be charged per run, so check the current Network Intelligence Center pricing and delete "
            "the test at the end.",
            where="Google Cloud Shell in your own Google Cloud project (no VM, Cloud NAT or external IP; check Connectivity Tests pricing)", env="cloudshell", ui="30%"),
    ],
    "quiz": {"focus": [
        "Why a Google Cloud VPC network is global and its subnets regional",
        "Auto mode versus custom mode networks",
        "Firewall rule targets: network tags, secure tags and service accounts",
        "The implied firewall rules",
        "What Cloud NAT does and doesn't do",
        "What Private Google Access gives a VM with no external IP",
        "Choosing a Cloud Load Balancing product",
        "What Network Service Tiers change",
        "Peering versus Shared VPC",
        "Cloud VPN versus Cloud Interconnect",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Kubernetes networking",
    "lessons": [
        R("k8s-core.17", "The Kubernetes network model: Pod IPs, CNI plugins and kube-proxy"),
        R("k8s-core.18", "Services: ClusterIP, NodePort, LoadBalancer and headless"),
        R("k8s-core.19", "DNS and service discovery with CoreDNS"),
        R("k8s-core.21", "Gateway API basics: GatewayClass, Gateway and HTTPRoute"),
        R("k8s-security.06", "NetworkPolicy fundamentals: default deny, selectors and how policies add up"),
    ],
    "labs": [
        LAB("Lab: Kubernetes networking on a kind cluster", 5, 35,
            ["Create a two-node kind cluster from `k8s/kind.yaml` and deploy the two small apps in `k8s/apps.yaml`; list the Pods with their IPs and nodes.",
             "Curl one Pod from another by IP across nodes, then create a ClusterIP Service and curl it by name; read the EndpointSlice.",
             "Look up the Service from a Pod with `nslookup` and read the Pod's `/etc/resolv.conf` search domains.",
             "Expose the app with a NodePort Service and reach it from the Codespace through the port mapping in `kind.yaml`.",
             "Apply a default-deny ingress NetworkPolicy, see the curl fail, then allow only Pods with the label `role=client` and see it work again."],
            "A Pod reaches the Service by its DNS name, the NodePort answers from the Codespace, and after the policies only the `role=client` Pod can reach the app.",
            "Delete the cluster (`kind delete cluster --name netlab`). " + KEEP),
    ],
    "quiz": {"focus": [
        "The Kubernetes network model's rules for Pod addressing",
        "What a CNI plugin does",
        "What kube-proxy does",
        "ClusterIP, NodePort, LoadBalancer and headless Services",
        "How Pods find Services by DNS name",
        "What an EndpointSlice holds",
        "Why Gateway API replaces Ingress for new work",
        "GatewayClass, Gateway and HTTPRoute roles",
        "What a default-deny NetworkPolicy does",
        "How NetworkPolicies add up",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Troubleshooting networks",
    "lessons": [
        R("core-net.11", "Network troubleshooting toolkit: ping, dig, curl, traceroute, ss"),
        N("net.24", "Packet captures: tcpdump and Wireshark for cloud engineers", 7,
          "Capture the right packets with tcpdump, read them in Wireshark, and know how to capture in the cloud.",
          ["when to capture: when logs disagree, to prove which side stopped talking, to see TLS handshakes fail, retransmissions or resets",
           "`tcpdump -i <if> -n` with filters (`host`, `port`, `tcp[tcpflags]`), `-w` to save a file, `-c` to stop, and the privacy rule: captures hold data, so capture only what you need",
           "reading output: flags S, S., ., P., F., R; sequence numbers; retransmissions and duplicate ACKs as signs of loss",
           "Wireshark: display filters (`tcp.flags.reset==1`, `dns`, `tls.handshake`), Follow TCP Stream, the expert info view; encrypted payloads stay encrypted, but handshakes and errors are visible",
           "capturing in the cloud and Kubernetes: on the VM itself, traffic mirroring (AWS VPC Traffic Mirroring, Azure virtual network TAP, Google Cloud Packet Mirroring), `kubectl debug` with a tools container, and capture in Network Watcher",
           "flow logs are not captures: they record who talked to whom and whether it was allowed, not the contents"],
          "a tcpdump command built piece by piece; the same capture opened in Wireshark with a reset highlighted; a cloud network with a mirror session copying traffic to a capture box.",
          analogy="Logs are witness statements; a packet capture is the CCTV footage: it shows exactly who said what and when."),
        N("net.25", "Troubleshooting cloud connectivity: a method, flow logs and the clouds' path analysers", 8,
          "Find why one cloud resource can't reach another, step by step, using the clouds' own tools.",
          ["a method: define the exact flow (source, destination, port, protocol), then check name, route, filters at each hop, the listener and the app; change one thing at a time",
           "the usual suspects in order: DNS resolves to the wrong place; a missing route or a route to the wrong next hop; a security group, NSG or firewall rule (both directions for stateless ones); the app listening on 127.0.0.1; a health check failing; overlapping ranges; MTU",
           "flow logs: VPC Flow Logs on AWS, virtual network flow logs on Azure (NSG flow logs are being retired), VPC Flow Logs on Google Cloud; ACCEPT and REJECT records and what each means",
           "path analysers that read configuration without sending traffic: AWS VPC Reachability Analyzer and Network Access Analyzer, Azure Network Watcher (IP flow verify, next hop, connection troubleshoot), Google Cloud Connectivity Tests",
           "a worked case: an app can't reach its database after a change; DNS fine, route fine, a security group rule referencing the wrong group, fixed and verified",
           "write it down: the timeline, the check that found it, and a guard so it doesn't come back (infrastructure as code review, a test)"],
          "a troubleshooting flowchart from 'can't connect' through DNS, route, filters, listener and app; the same failing flow checked with each cloud's analyser, each pointing at the blocking rule.",
          analogy="Debugging connectivity is like a plumber with a leak: start at the tap and the main, test each joint in order, and don't replace pipes at random."),
        L("Capstone and next steps: a network design you can defend", 6,
          "Bring the course together in one design and choose what to learn next.",
          ["the capstone brief: a two-tier web app in a cloud network with public and private subnets, a load balancer with TLS, private database access, outbound access through NAT, private DNS, a VPN to an office and safe admin access",
           "the checklist to defend it: address plan with no overlaps and room to grow, routes for every flow and its return, least-privilege firewall rules, certificate automation, health checks, flow logs, and a troubleshooting runbook",
           "how the same design maps to AWS, Azure and Google Cloud, and to Kubernetes ingress and policies",
           "what to learn next: an associate cloud certification (AWS Solutions Architect Associate, Azure Administrator AZ-104, Google Cloud Associate Cloud Engineer), Kubernetes networking in depth, infrastructure as code with Terraform, and observability",
           "keep practising: rebuild the lab network from memory, then break it and fix it"],
          "the capstone network drawn piece by piece as each part of the course is named; then three paths forward as signposts.",
          analogy="A good network design is like a building plan an inspector signs off: every door, corridor and fire exit has a reason you can explain."),
    ],
    "labs": [
        LAB("Lab: Troubleshooting drill", 3, 35,
            ["Run `scripts/drill.sh`, which builds a small client, router, DNS and web topology with five hidden faults, one at a time.",
             "For each fault, define the failing flow, walk the ladder (name, route, filter, listener, app) and write down the check that found it.",
             "Fix each fault with the smallest change and prove it with the same check.",
             "Capture the failing and the fixed flow for one fault and compare them.",
             "Write a five-line runbook entry for the fault you found hardest."],
            "`scripts/drill.sh check` reports all five faults fixed, and your notes name the failing check and the fix for each.",
            "Run `scripts/reset.sh`. " + KEEP, ui="0%"),
        LAB("Capstone: Design and build a small production-style network", 3, 45,
            ["Write an address plan for the capstone brief (hub, two app networks, office) with no overlaps, and check it with `scripts/overlap.py`.",
             "Build a scaled-down version with namespaces: a public tier behind the nginx load balancer with TLS, a private app tier, a private database tier, NAT for outbound, and a private DNS name.",
             "Add a WireGuard tunnel from an 'office' namespace and allow admin access only through it.",
             "Write the firewall rules for every flow and prove that disallowed flows fail.",
             "Write a one-page design note: diagram, address plan, flows and rules, and how it maps to one cloud of your choice."],
            "`scripts/capstone-check.sh` passes all its checks (HTTPS through the load balancer, private tiers unreachable from outside, outbound NAT, office-only admin access, DNS) and your design note is in `capstone/README.md`.",
            "Run `scripts/reset.sh` and stop the Codespace. " + KEEP),
    ],
    "quiz": {"focus": [
        "The order of checks when a connection fails",
        "What a refused connection versus a timeout tells you",
        "Which tcpdump filters capture a given flow",
        "What a TCP reset looks like in a capture",
        "How to capture traffic in a cloud network",
        "What flow logs record and what they don't",
        "Which path analyser each cloud offers",
        "Why an app listening on 127.0.0.1 fails health checks",
        "How MTU problems show up",
        "What a good troubleshooting record contains",
    ]},
})

OUTLINE = {
    "slug": SLUG,
    "title": "Networking for Cloud and DevOps",
    "subtitle": "IP addressing, routing, DNS, TLS, load balancers, firewalls and VPNs, on AWS, Azure, Google Cloud and Kubernetes, with hands-on labs",
    "level": "beginner",
    "project": ("A lab network the learner builds in their own GitHub Codespace with Linux network namespaces: client, router "
                "and server hosts, NAT, a private DNS zone, TLS with their own certificate authority, an nginx load balancer, "
                "nftables firewalls, a WireGuard tunnel and a kind cluster, ending in a troubleshooting drill and a "
                "production-style capstone network; three optional free cloud labs (AWS, Azure, Google Cloud) in Cloud Shell."),
    "prerequisites": [],
    "page": {
        "description": (
            "<p>Almost every cloud and DevOps problem is, in the end, a networking problem: a name that resolves wrong, a "
            "missing route, a firewall rule, an expired certificate, a failing health check. <strong>Networking for Cloud "
            "and DevOps</strong> teaches the networking a cloud engineer uses every day: IP addressing and subnetting, "
            "routing and NAT, TCP and UDP, DNS, HTTP and TLS, proxies, load balancers and CDNs, firewalls, VPNs and safe "
            "private access, then how it all maps onto Amazon VPC, Azure Virtual Network, Google Cloud VPC and Kubernetes, "
            "and how to troubleshoot it.</p><p>Each section has short video lessons, a 10-question quiz with explained "
            "answers and guided labs. In the labs you build real networks from Linux network namespaces inside a GitHub "
            "Codespace (no cloud account or card needed), and three optional labs use only free resources in AWS, Azure "
            "and Google Cloud.</p>"
        ),
        "highlights": [
            "Subnetting, routing and NAT explained with networks you build yourself",
            "DNS, HTTP, TLS and certificates, including the shorter certificate lifetimes from 2026",
            "Load balancers, reverse proxies, CDNs, firewalls and VPNs, with real configurations",
            "The same design on AWS, Azure and Google Cloud, and what differs between them",
            "Kubernetes networking: Services, DNS, Gateway API and NetworkPolicies",
            "A troubleshooting method, packet captures and each cloud's path analysers",
        ],
        "who_this_is_for": [
            "Developers, sysadmins and DevOps beginners who work with cloud infrastructure",
            "Engineers preparing for AWS, Azure, Google Cloud or Kubernetes certifications who want solid networking first",
            "Anyone who has been stuck on 'it can't connect' and wants a method",
        ],
        "prerequisites": [
            "Comfortable with the Linux command line",
            "No networking knowledge needed: the course starts from packets and addresses",
            "A free GitHub account for the labs (a GitHub Codespace within the free monthly allowance); the optional cloud labs need your own AWS, Azure or Google Cloud account",
        ],
        "learning_outcomes": [
            "Explain how data moves through the layers, and read IPv4 and IPv6 addresses",
            "Plan and split address space with CIDR without overlaps",
            "Follow a packet through route tables, NAT and firewalls",
            "Read DNS, HTTP and TLS exchanges and fix common certificate and resolution problems",
            "Choose proxies, load balancers and CDNs and configure health checks",
            "Secure networks with stateful firewalls, VPNs and access without public admin ports",
            "Map one network design onto AWS, Azure, Google Cloud and Kubernetes",
            "Troubleshoot connectivity with a method, packet captures, flow logs and path analysers",
        ],
        "seo_title": "Networking for Cloud and DevOps: Subnetting, DNS, TLS, Load Balancers and VPC",
        "seo_description": "Learn the networking cloud and DevOps engineers use: IP and subnetting, routing, NAT, DNS, HTTP, TLS, load balancers, firewalls, VPNs, AWS, Azure, Google Cloud and Kubernetes, with labs.",
        "tools": ["Linux", "tcpdump", "Wireshark", "nftables", "WireGuard", "nginx", "OpenSSL", "CoreDNS", "Amazon VPC", "Azure Virtual Network", "Google Cloud VPC", "Kubernetes", "kind", "GitHub Codespaces"],
    },
    "sections": S,
    "notes": [
        "Beginner-to-practitioner course, vendor-neutral first, then AWS, Azure, Google Cloud and Kubernetes. Explain each term the first time it appears. Name products as examples, never as endorsements. Don't invent version numbers, dates, prices or limits beyond the facts below.",
        "Facts checked on 24 Dec 2026: the CA/Browser Forum ballot SC-081 cut the maximum public TLS certificate lifetime to 200 days from 15 March 2026, 100 days from 15 March 2027 and 47 days from 15 March 2029 (domain validation reuse 200, 100, then 10 days). Azure: virtual networks created with API version 2025-07-01 or later, after 31 March 2026, have private subnets by default (defaultOutboundAccess false); existing networks keep their behaviour; NAT Gateway is the recommended explicit outbound method. AWS: public IPv4 addresses cost US$0.005 per hour since 1 Feb 2024; NAT gateways can be zonal or, since 19 Nov 2025, regional (availability mode regional, expands across Availability Zones automatically, no private NAT). Ingress NGINX retired March 2026 (Gateway API is the path forward). Reserved addresses per subnet: AWS 5, Azure 5, Google Cloud 4. Provider resolvers: AWS VPC base+2 and 169.254.169.253, Azure 168.63.129.16, Google Cloud 169.254.169.254. Azure NSG flow logs are being retired in favour of virtual network flow logs (no new NSG flow logs since 30 June 2025; retirement 30 Sep 2027).",
        "Labs: the learner's own repository `network-lab`, opened in a GitHub Codespace (Ubuntu dev container with the Docker-in-Docker feature, so the container is privileged and can create network namespaces with sudo). `scripts/setup.sh` installs iproute2, nftables, tcpdump, dnsutils, ipcalc, netcat-openbsd, wireguard-tools, openssl and kind and kubectl; `scripts/topology.sh` builds client, router and server namespaces; `scripts/reset.sh` removes every namespace, container and cluster the labs made. Namespace commands use `sudo ip netns exec`. Containers: nginx, CoreDNS and small HTTP backends via Docker Compose. Cloud labs are optional and create only free resources.",
        "Shared net.* lessons are library lessons (registry generator/inputs/net-shared.md): write them course-neutral (no course name, no 'in this course', no 'in the lab'; 'next' only by topic). Reused lessons keep their videos. Two lessons are course-only: the start-here lesson and the capstone and next steps.",
    ],
    "source": "planned in a Claude session; content written in the session (owner, 22 Dec: no API key)",
}


def main() -> int:
    for s in S:
        s["lessons"] = [x for x in s["lessons"] if x is not None]
        for lab in s.get("labs", []):
            lab["after_lesson"] = min(lab["after_lesson"], len(s["lessons"]))
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
