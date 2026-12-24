# IPv4 addresses: public and private ranges, and the special addresses

A new server in the cloud shows two addresses: `10.0.1.25` and `203.0.113.40`. A container prints `172.17.0.2`. A script calls `169.254.169.254` to get its credentials. If you know which range each address comes from, you already know a lot about how traffic reaches it, and what can go wrong.

Private addresses are like internal extension numbers. Every company has an extension 201, and that only works because the switchboard handles calls to and from the outside.

## How an IPv4 address is built

An IPv4 address is **32 bits**, written as four numbers from 0 to 255 called **octets**: `10.0.1.25`. A **prefix length** says how many of the leading bits name the network; the rest name a host on that network. In `10.0.1.25/24`, the first 24 bits (`10.0.1`) are the network and the last 8 bits (`25`) are the host. Subnetting is about choosing that split, and it gets its own lesson.

## Private ranges

**RFC 1918** sets aside three ranges for private networks:

| Range | Size | Typical use |
|---|---|---|
| `10.0.0.0/8` | about 16.7 million addresses | Cloud networks, large companies |
| `172.16.0.0/12` | about 1 million addresses | Docker's default bridge uses `172.17.0.0/16` |
| `192.168.0.0/16` | 65,536 addresses | Home and small office routers |

Private addresses are not routed on the public internet. Every company and every cloud network reuses them, which is why two networks you want to connect can clash, and why traffic from a private address to the internet passes through NAT.

## Special ranges you will meet

- **`127.0.0.0/8` loopback**: `127.0.0.1` is the machine itself. A program listening only on `127.0.0.1` can't be reached from anywhere else.
- **`169.254.0.0/16` link-local**: addresses that only work on the local link. A host gives itself one when it can't get an address. The cloud **instance metadata service** lives at `169.254.169.254` on AWS, Azure and Google Cloud; a virtual machine asks it for its identity, settings and temporary credentials.
- **`100.64.0.0/10` shared address space**: meant for carrier-grade NAT inside internet providers, and also used by some cloud and Kubernetes setups as extra non-public space.
- **`0.0.0.0/0`**: in a route or a firewall rule, it means "every address". A server listening on `0.0.0.0` listens on all of its interfaces.
- **Documentation ranges**: `192.0.2.0/24`, `198.51.100.0/24` and `203.0.113.0/24` are reserved for examples, so nothing real ever uses them.

## Public addresses

Everything else that is assigned is a **public** address, routable on the internet. Public IPv4 addresses ran out years ago and are now scarce and costly. In the cloud they cost money: AWS has charged for every public IPv4 address by the hour since February 2024, whether it is attached or idle. That is one more reason to keep most machines on private addresses behind a load balancer or NAT.

A public address is reachable only if routes and firewall rules allow it. A private address is not automatically safe either: anything inside the network, or connected to it, can reach it unless rules stop it.

## Worked example

| Address | What it tells you |
|---|---|
| `10.0.1.25` | Private, typical of a cloud network; reachable only from inside or connected networks |
| `203.0.113.40` | A documentation example of a public address; reachable from the internet if rules allow |
| `172.17.0.2` | Private, the default Docker bridge network on a host |
| `127.0.0.1:5432` | A database accepting connections only from the same machine |
| `169.254.169.254` | The cloud metadata service, reachable only from inside the instance |
| `100.64.12.7` | Shared address space, often behind a provider's NAT |

## Try it

1. Run `ip -4 addr` on Linux and classify each address you see: loopback, private or public.
2. Run `curl -s https://checkip.amazonaws.com` to see the public address your traffic leaves from, and compare it with your own address.
3. In Python, check ranges: `python3 -c "import ipaddress as i; print(i.ip_address('10.0.1.25').is_private)"`.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Treating private as secure. A private address is only unreachable from the internet, not from inside.
- Binding a service to `127.0.0.1` and then wondering why a load balancer health check fails.
- Choosing `172.17.0.0/16` or `192.168.1.0/24` for a cloud network and clashing with Docker or home VPN users.
- Using real public addresses in documentation instead of the reserved example ranges.

## Key terms

- **Octet**: one of the four 8-bit numbers in an IPv4 address.
- **Prefix length**: the number of leading bits that identify the network, written after a slash.
- **RFC 1918**: the standard that defines the three private IPv4 ranges.
- **Loopback**: the address range that always means "this machine".
- **Instance metadata service**: the cloud endpoint at `169.254.169.254` that gives a virtual machine its settings and credentials.
