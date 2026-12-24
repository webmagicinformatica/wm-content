# Lab: Subnetting workbook with ipcalc and Python

**Goal:** read CIDR blocks with `ipcalc`, split an address space with Python's `ipaddress` module, write a small overlap checker, and fix an address plan until it reports no overlaps.

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 25 minutes. Free within your monthly Codespaces allowance. Nothing here creates network objects.

**Before you start:** open the Codespace (github.com/codespaces > `network-lab` > **Open in browser**) and make sure the terminal is in the repository folder (`/workspaces/network-lab`). Create a file `workbook.md` in the editor for your answers.

## Read two blocks with ipcalc

1. Run:

```bash
ipcalc -n 10.20.0.0/16
ipcalc -n 10.20.4.0/22
```

`-n` hides the binary columns. For `10.20.0.0/16` you see `Network: 10.20.0.0/16`, `HostMin: 10.20.0.1`, `HostMax: 10.20.255.254`, `Broadcast: 10.20.255.255` and `Hosts/Net: 65534`. For `10.20.4.0/22`: network `10.20.4.0/22`, first host `10.20.4.1`, last host `10.20.7.254`, broadcast `10.20.7.255`, and `1022` hosts.

2. In your workbook, write the number of **addresses** in each block (2 to the power of 32 minus the prefix): 65,536 and 1,024. `Hosts/Net` is two fewer, because the network and broadcast addresses can't be given to hosts.

## Split the space with Python

1. Split `10.20.0.0/16` into `/20` blocks for four environments, then split production into `/24` subnets for three tiers in three zones:

```bash
python3 - <<'EOF'
import ipaddress
company = ipaddress.ip_network("10.20.0.0/16")
envs = list(company.subnets(new_prefix=20))[:4]
for name, net in zip(["prod", "staging", "dev", "test"], envs):
    print(f"{name:8} {net}")
prod = envs[0]
subnets = prod.subnets(new_prefix=24)
for tier in ["web", "app", "db"]:
    for zone in ["a", "b", "c"]:
        print(f"prod-{tier}-{zone}  {next(subnets)}")
print(len(list(company.subnets(new_prefix=20))), "blocks of /20 in the /16")
EOF
```

You see `prod 10.20.0.0/20`, `staging 10.20.16.0/20`, `dev 10.20.32.0/20`, `test 10.20.48.0/20`, then nine subnets from `prod-web-a 10.20.0.0/24` to `prod-db-c 10.20.8.0/24`, and `16 blocks of /20 in the /16`. Production still has seven unused `/24`s (`10.20.9.0` to `10.20.15.0`) for growth.

## Write an overlap checker

1. Create the plan to check:

```bash
cat > plan.txt <<'EOF'
# name     cidr
prod       10.20.0.0/20
staging    10.20.16.0/20
dev        10.20.32.0/20
test       10.20.44.0/22
office     192.168.1.0/24
vpn        192.168.0.0/23
EOF
```

2. Write `scripts/overlap.py` yourself first. It should read `name cidr` lines, skip blank lines and `#` comments, compare every pair with `ip_network(a).overlaps(ip_network(b))`, print each overlapping pair, and print `no overlaps` when there are none. Then compare with this reference solution:

```bash
cat > scripts/overlap.py <<'EOF'
#!/usr/bin/env python3
"""Report which pairs of networks in a plan file overlap.

Each line of the plan is a name and a CIDR block, for example "prod 10.20.0.0/20".
Blank lines and lines starting with # are skipped.
"""
import ipaddress
import itertools
import sys


def read_plan(path):
    networks = []
    with open(path) as f:
        for number, line in enumerate(f, start=1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            name, cidr = line.split()
            try:
                networks.append((name, ipaddress.ip_network(cidr)))
            except ValueError as err:
                sys.exit(f"line {number}: {err}")
    return networks


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: overlap.py <plan file>")
    networks = read_plan(sys.argv[1])
    found = False
    for (name_a, net_a), (name_b, net_b) in itertools.combinations(networks, 2):
        if net_a.version == net_b.version and net_a.overlaps(net_b):
            print(f"overlap: {name_a} {net_a} and {name_b} {net_b}")
            found = True
    if found:
        sys.exit(1)
    print("no overlaps")


if __name__ == "__main__":
    main()
EOF
chmod +x scripts/overlap.py
```

`ip_network()` is strict: a block with host bits set, such as `10.20.4.1/22`, stops the script with a clear error instead of being checked wrongly.

3. Run it:

```bash
scripts/overlap.py plan.txt
```

It prints two lines: `overlap: dev 10.20.32.0/20 and test 10.20.44.0/22` (dev runs to `10.20.47.255`) and `overlap: office 192.168.1.0/24 and vpn 192.168.0.0/23` (a `/23` covers both `192.168.0.0` and `192.168.1.0`).

4. Fix the plan: give `test` the block from your Python split, and move the VPN out of home-router space:

```bash
sed -i 's|^test .*|test       10.20.48.0/20|; s|^vpn .*|vpn        10.99.0.0/24|' plan.txt
scripts/overlap.py plan.txt
```

It now prints `no overlaps`.

## Count usable addresses in a cloud /28

1. A `/28` has 16 addresses. Clouds reserve some in every subnet:

| Cloud | Reserved | Usable in a /28 |
|---|---|---|
| AWS | 5 (network, VPC router, DNS, future use, broadcast) | 11 |
| Azure | 5 (network, default gateway, two for DNS, broadcast) | 11 |
| Google Cloud | 4 (network, default gateway, second-to-last, broadcast) | 12 |

2. Check the arithmetic:

```bash
python3 -c "import ipaddress; n = ipaddress.ip_network('10.20.4.0/28'); print(n.num_addresses, n.num_addresses - 5, n.num_addresses - 4)"
```

It prints `16 11 12`. Write the three answers in your workbook.

## Shorten IPv6 addresses

1. In your workbook, shorten these by hand (drop leading zeros in each group, replace the longest run of zero groups with `::` once):
   - `2001:0db8:0000:0000:0000:0000:0000:0001`
   - `2001:0db8:0a00:0000:0000:00ff:0000:0010`
   - `fe80:0000:0000:0000:0204:61ff:fe9d:f156`
2. Check your answers:

```bash
python3 - <<'EOF'
import ipaddress
for a in ["2001:0db8:0000:0000:0000:0000:0000:0001",
          "2001:0db8:0a00:0000:0000:00ff:0000:0010",
          "fe80:0000:0000:0000:0204:61ff:fe9d:f156"]:
    print(ipaddress.ip_address(a).compressed)
EOF
```

You see `2001:db8::1`, `2001:db8:a00::ff:0:10` and `fe80::204:61ff:fe9d:f156`. In the second one, the two zero groups in the middle become `::`, and the single zero group near the end stays as `0`.

## Check your work

- `scripts/overlap.py plan.txt` prints `no overlaps`.
- Your workbook answers (address counts, the split, the /28 counts and the IPv6 forms) match the tools' output.

## Clean up

Nothing to delete: this lab made only files. Keep `scripts/overlap.py` and `plan.txt`, because the capstone uses the checker. Stop the Codespace when you take a break; `scripts/reset.sh` removes every namespace and container the labs made.
