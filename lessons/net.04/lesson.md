# CIDR and subnetting without fear

A colleague asks for "a /22 for the new app" and you have to decide whether it fits inside `10.20.0.0/16`, how many machines it holds, and where it starts. Subnetting looks like arithmetic homework, but in practice you need one idea (every extra bit halves the block) and a small table you will soon know by heart.

Think of slicing a cake. Every cut halves a piece, and you can't hand out a slice that overlaps one you already gave away.

## CIDR notation

**CIDR** (Classless Inter-Domain Routing) writes a network as an address and a prefix length: `10.20.0.0/16`. The prefix length is how many leading bits are fixed for the network. The remaining bits are free for hosts, so a `/n` block holds **2^(32 − n)** addresses.

| Prefix | Addresses | Same as |
|---|---|---|
| `/16` | 65,536 | 256 × /24 |
| `/20` | 4,096 | 16 × /24 |
| `/22` | 1,024 | 4 × /24 |
| `/24` | 256 | 4 × /26 |
| `/26` | 64 | 4 × /28 |
| `/28` | 16 | the smallest subnet AWS allows (Azure allows a `/29`) |

Each step of one in the prefix halves the block: a `/25` is half a `/24`, a `/23` is two `/24`s.

The older **subnet mask** says the same thing in dotted form: `/24` is `255.255.255.0`, `/16` is `255.255.0.0`, `/26` is `255.255.255.192`.

## Network, broadcast and usable addresses

On a classic network, the first address of a block is the **network address** and the last is the **broadcast address**, so a `/24` has 254 usable host addresses: `.1` to `.254`.

Cloud networks reserve more. **AWS and Azure reserve 5 addresses in every subnet** (the network address, the next three for the router, DNS and future use, and the last address). **Google Cloud reserves 4** (the network address, the gateway, the second-to-last and the last address). So a `/28` gives you 11 usable addresses on AWS and Azure and 12 on Google Cloud, not 14.

## Splitting a block

Subnets must not overlap, and each must start on its own boundary: a block's starting address must be a multiple of its size.

- `10.20.0.0/16` split into `/24`s gives 256 subnets: `10.20.0.0/24`, `10.20.1.0/24`, ... `10.20.255.0/24`.
- `10.20.1.0/24` split into four `/26`s gives `10.20.1.0/26` (`.0`–`.63`), `10.20.1.64/26` (`.64`–`.127`), `10.20.1.128/26` and `10.20.1.192/26`.
- A `/22` must start at a multiple of 4 in the third octet: `10.20.4.0/22` covers `10.20.4.0` to `10.20.7.255`. `10.20.5.0/22` is not a valid block.

## Is this address in that subnet?

Look at the block size in the octet that changes. `10.20.1.70` with `/26`: blocks of 64 in the last octet start at 0, 64, 128, 192. 70 falls in the block starting at 64, so it is in `10.20.1.64/26` and not in `10.20.1.0/26`.

## Check your work with tools

`ipcalc` prints everything about a block:

```bash
ipcalc 10.20.4.0/22
```

Python's standard `ipaddress` module splits blocks and tests membership:

```python
import ipaddress
net = ipaddress.ip_network("10.20.0.0/16")
print(list(net.subnets(new_prefix=20))[:4])
print(ipaddress.ip_address("10.20.1.70") in ipaddress.ip_network("10.20.1.64/26"))
print(ipaddress.ip_network("10.20.0.0/20").overlaps(ipaddress.ip_network("10.20.8.0/24")))
```

The first line prints the first four `/20` blocks, the second prints `True`, and the third prints `True` because `10.20.8.0/24` sits inside `10.20.0.0/20`.

## Worked example

You have `10.20.0.0/16` and need three tiers (web, app, data) in three availability zones, with room for about 200 machines per subnet:

1. 200 machines plus 5 reserved needs at least 205 addresses, so each subnet is a `/24` (256).
2. Nine subnets: `10.20.0.0/24` to `10.20.8.0/24`, one per tier per zone.
3. That uses 9 of the 256 `/24`s in the `/16`, leaving plenty of room to grow.

## Try it

1. Run `ipcalc 10.20.4.0/22` (install the `ipcalc` package if needed) and read the first and last host.
2. Run the Python snippet above and change `new_prefix` to `24`, then `26`.
3. Work out by hand which `/26` contains `10.20.1.200`, then check it with Python.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Forgetting the cloud's reserved addresses and sizing a subnet too small.
- Starting a block on the wrong boundary, such as `10.20.5.0/22`.
- Making subnets so small that autoscaling, load balancers or Kubernetes Pods run out of addresses.
- Overlapping two subnets, which cloud APIs reject inside one network and which blocks peering between networks.

## Key terms

- **CIDR**: notation that writes a network as an address plus a prefix length.
- **Prefix length**: the number of fixed network bits; a `/n` block holds 2^(32 − n) addresses.
- **Subnet mask**: the dotted form of the prefix length, such as `255.255.255.0`.
- **Block boundary**: the rule that a block starts at a multiple of its own size.
- **Reserved addresses**: addresses in each subnet the cloud keeps for itself.
