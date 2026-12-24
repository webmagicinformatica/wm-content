# IPv6 for cloud engineers: addresses, prefixes and dual stack

Your cloud bill shows a line for public IPv4 addresses, a Kubernetes cluster asks whether you want "dual stack", and a log line shows `2001:db8:12:3a00::1f`. IPv6 is no longer something to learn later. The good news is that most of what you know about IPv4 carries over, and the hardest part of IPv4, running out of addresses, simply goes away.

IPv4 is a city that ran out of street numbers and shares them through receptionists. IPv6 gives every door its own number, so you lock doors instead of hiding them.

## Reading an IPv6 address

An IPv6 address is **128 bits**, written as eight groups of four hexadecimal digits separated by colons:

`2001:0db8:0012:3a00:0000:0000:0000:001f`

Two rules shorten it:

1. Drop **leading zeros** in each group: `0db8` becomes `db8`, `001f` becomes `1f`.
2. Replace **one** run of consecutive all-zero groups with `::` (only once, or the address becomes ambiguous). By convention you replace the longest run.

So the address above is `2001:db8:12:3a00::1f`. The documentation prefix is `2001:db8::/32`, the IPv6 version of the example ranges.

## Prefixes

IPv6 uses the same prefix notation as IPv4. The difference is scale:

- A **subnet is almost always a `/64`**: 64 bits for the network and 64 bits for hosts. That is so many host addresses that nobody counts them.
- A network gets a larger block to carve into `/64`s. For example, AWS gives a VPC a `/56` (256 possible `/64` subnets), and you can also bring your own range or allocate one from an IP address manager.

No more squeezing subnets into a `/28` to save addresses.

## Address types

| Prefix | Type | Meaning |
|---|---|---|
| `2000::/3` | Global unicast | Public, routable on the internet |
| `fc00::/7` | Unique local | Private-style addresses, not routed on the internet |
| `fe80::/10` | Link-local | Every interface has one; works only on the local link |
| `::1/128` | Loopback | This machine |

Every IPv6 interface has a link-local `fe80::` address in addition to any other address, so seeing one is normal.

## Dual stack

In a **dual-stack** network, a resource has both an IPv4 and an IPv6 address. DNS returns an `A` record for IPv4 and an `AAAA` record for IPv6. When both exist, clients try IPv6 first and quickly fall back to IPv4 if it doesn't work, a technique called **Happy Eyeballs**. Amazon VPC, Azure Virtual Network, Google Cloud VPC and Kubernetes all support dual stack.

## No NAT for size, but you still control access

IPv6 global addresses are routable, so a private subnet doesn't need NAT to save addresses. To let machines start connections out but not accept connections in, you use **firewall rules**, or on AWS an **egress-only internet gateway**, which allows outbound IPv6 and the replies but blocks inbound connections.

For **IPv6-only** workloads that still need to reach IPv4-only services, **DNS64** makes up `AAAA` answers for IPv4-only names, and **NAT64** translates the traffic. AWS supports both for IPv6-only subnets through its resolver and NAT gateway.

## Why it matters now

- Public IPv4 addresses are scarce and cost money in the cloud; IPv6 addresses don't carry that charge.
- Large Kubernetes clusters can run out of IPv4 Pod addresses; IPv6 removes that limit.
- More services and clients prefer IPv6, so a broken `AAAA` record can fail some users while working for you.

## Worked example

A dual-stack subnet in a VPC:

| Field | Value |
|---|---|
| IPv4 subnet | `10.20.1.0/24` |
| IPv6 subnet | `2001:db8:12:3a01::/64` (from the VPC's `/56`) |
| Web server | `10.20.1.15` and `2001:db8:12:3a01::15` |
| DNS | `A` and `AAAA` records for `www.example.com` |
| Inbound | Allow TCP 443 from `0.0.0.0/0` and `::/0` |

Notice the last row: firewall rules need both an IPv4 and an IPv6 "everywhere" entry. Forgetting `::/0` is a classic dual-stack mistake.

## Try it

1. Run `ip -6 addr` on Linux and find your `fe80::` link-local address.
2. Shorten an address in Python: `python3 -c "import ipaddress; print(ipaddress.ip_address('2001:0db8:0000:0000:0000:0000:0000:0001').compressed)"` prints `2001:db8::1`.
3. Run `dig AAAA example.com +short` to see an IPv6 record.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Using `::` twice in one address.
- Adding IPv6 to a subnet but forgetting the `::/0` route or firewall rules.
- Assuming a NAT gateway protects IPv6 the way it does IPv4. IPv6 needs explicit inbound rules or an egress-only gateway.
- Publishing an `AAAA` record for a server that doesn't actually answer on IPv6.

## Key terms

- **Hextet**: one of the eight 16-bit groups in an IPv6 address.
- **`/64`**: the standard size of an IPv6 subnet.
- **Dual stack**: running IPv4 and IPv6 side by side on the same resources.
- **Egress-only internet gateway**: an AWS gateway that lets IPv6 traffic out and its replies back, but no new inbound connections.
- **NAT64 and DNS64**: the pair that lets IPv6-only machines reach IPv4-only services.
