# Lab: Set up your network lab and look at a real network

**Goal:** build a small lab repository, open it in a GitHub Codespace, read the Codespace's own addresses and routes, then join two network namespaces with a virtual cable and watch ARP and ping happen on the wire.

**Where and cost:** a GitHub Codespace on your own copy of the lab repository. About 25 minutes. Personal GitHub accounts get a free monthly Codespaces allowance (120 core hours and 15 GB of storage per month on GitHub Free when this was written; check the current numbers on GitHub's Codespaces billing page). A 2-core Codespace uses 2 core hours per hour, so stop it when you take a break.

**Before you start:**

- A free GitHub account, signed in.
- Every later Codespaces lab uses this repository, so take care with the file names.

## Create the lab repository

1. On github.com, click **+** (top right) > **New repository**.
2. Fill in **Repository name:** `network-lab`. Choose **Public** or **Private**. Turn on **Add README**. Click **Create repository**.
3. On the new repository page, click **Add file > Create new file**. In the name box type `.devcontainer/devcontainer.json` (typing `/` creates the folder). Paste this, then click **Commit changes...** > **Commit changes**:

```json
{
  "name": "network-lab",
  "image": "mcr.microsoft.com/devcontainers/base:ubuntu",
  "features": {
    "ghcr.io/devcontainers/features/docker-in-docker:2": {}
  },
  "postCreateCommand": "bash scripts/setup.sh"
}
```

The Docker-in-Docker feature runs the Codespace as a privileged container, which is what lets you create network namespaces and nftables rules inside it.

4. Repeat **Add file > Create new file** for `scripts/setup.sh`:

```bash
#!/usr/bin/env bash
# Installs the networking tools the labs use. Safe to run more than once.
set -euo pipefail
SUDO=""
if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi

export DEBIAN_FRONTEND=noninteractive
$SUDO apt-get update -q
$SUDO apt-get install -y -q --no-install-recommends \
  iproute2 nftables iptables tcpdump dnsutils iputils-ping netcat-openbsd \
  curl openssl ipcalc python3 wireguard-tools traceroute dnsmasq-base ca-certificates

chmod +x scripts/*.sh 2>/dev/null || true
echo "Lab tools installed."
```

5. Create `scripts/reset.sh`. It removes everything the labs make, and you can run it at any time:

```bash
#!/usr/bin/env bash
# Removes everything the labs create: namespaces, lab containers, the kind cluster,
# lab nftables tables and the host-side lab links. Safe to run more than once.
set -u
SUDO=""
if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi

# 1. Stop processes still running inside namespaces, then delete every namespace.
for ns in $($SUDO ip netns list | awk '{print $1}'); do
  pids=$($SUDO ip netns pids "$ns" 2>/dev/null)
  if [ -n "$pids" ]; then $SUDO kill $pids 2>/dev/null; fi
done
sleep 0.5
for ns in $($SUDO ip netns list | awk '{print $1}'); do
  pids=$($SUDO ip netns pids "$ns" 2>/dev/null)
  if [ -n "$pids" ]; then $SUDO kill -9 $pids 2>/dev/null; fi
  $SUDO ip netns delete "$ns" 2>/dev/null && echo "deleted namespace $ns"
done
$SUDO rm -rf /etc/netns /tmp/netlab-drill /tmp/netlab-capstone 2>/dev/null

# 2. Host-side links the labs add (their peers vanish with the namespaces).
for link in lab-up dns-host; do
  $SUDO ip link delete "$link" 2>/dev/null && echo "deleted link $link"
done

# 3. Lab containers and networks (every lab container has the label netlab).
if command -v docker >/dev/null 2>&1; then
  ids=$(docker ps -aq --filter label=netlab)
  if [ -n "$ids" ]; then docker rm -f $ids >/dev/null && echo "removed lab containers"; fi
  nets=$(docker network ls -q --filter label=netlab)
  if [ -n "$nets" ]; then docker network rm $nets >/dev/null && echo "removed lab networks"; fi
fi

# 4. The kind cluster, if there is one.
if command -v kind >/dev/null 2>&1 && kind get clusters 2>/dev/null | grep -qx netlab; then
  kind delete cluster --name netlab
fi

# 5. Lab nftables tables (names start with "lab") and the host forward rules for the uplink.
$SUDO nft list tables 2>/dev/null | while read -r _ family name; do
  case "$name" in lab*) $SUDO nft delete table "$family" "$name" && echo "deleted nft table $family $name" ;; esac
done
if command -v iptables >/dev/null 2>&1; then
  while $SUDO iptables -D DOCKER-USER -i lab-up -j ACCEPT 2>/dev/null; do :; done
  while $SUDO iptables -D DOCKER-USER -o lab-up -j ACCEPT 2>/dev/null; do :; done
fi

echo "Lab reset complete."
```

6. Create `scripts/topology.sh`. You will build this network by hand when you practise routing, and later labs rebuild it with this script:

```bash
#!/usr/bin/env bash
# Builds the client - router - server lab network:
#   client 10.0.1.10/24  --  10.0.1.1 router 10.0.2.1  --  server 10.0.2.10/24
# Removes the three namespaces first if they exist, so you can run it again at any time.
set -euo pipefail
SUDO=""
if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi

for ns in client router server; do
  if $SUDO ip netns list | grep -qw "$ns"; then
    pids=$($SUDO ip netns pids "$ns")
    if [ -n "$pids" ]; then $SUDO kill $pids 2>/dev/null || true; fi
    $SUDO ip netns delete "$ns"
  fi
  $SUDO ip netns add "$ns"
  $SUDO ip -n "$ns" link set lo up
done

# Two virtual Ethernet cables: client eth0 <-> router eth1, router eth2 <-> server eth0
$SUDO ip link add eth0 netns client type veth peer name eth1 netns router
$SUDO ip link add eth2 netns router type veth peer name eth0 netns server

$SUDO ip -n client addr add 10.0.1.10/24 dev eth0
$SUDO ip -n router addr add 10.0.1.1/24 dev eth1
$SUDO ip -n router addr add 10.0.2.1/24 dev eth2
$SUDO ip -n server addr add 10.0.2.10/24 dev eth0
$SUDO ip -n client link set eth0 up
$SUDO ip -n router link set eth1 up
$SUDO ip -n router link set eth2 up
$SUDO ip -n server link set eth0 up

$SUDO ip -n client route add default via 10.0.1.1
$SUDO ip -n server route add default via 10.0.2.1
$SUDO ip netns exec router sysctl -qw net.ipv4.ip_forward=1

echo "Topology ready: client 10.0.1.10 -> router 10.0.1.1 / 10.0.2.1 -> server 10.0.2.10"
```

7. Create `.gitignore` so private keys and captures from later labs never reach GitHub:

```text
# Private keys and generated files from the labs: never commit them.
*.key
*.pcap
tls/pki/
capstone/pki/
```

## Open the Codespace

1. On the repository page, click **Code > Codespaces > Create codespace on main**. A personal account gets a 2-core machine by default, which is enough for every lab.
2. Wait for the terminal at the bottom of the editor. The `postCreateCommand` runs `scripts/setup.sh` for you; it ends with `Lab tools installed.` If you missed it, run it again (it is safe to repeat):

```bash
bash scripts/setup.sh
```

## Look at the Codespace's network

1. Run these three commands:

```bash
ip -br addr
ip route
ip neigh
```

`ip -br addr` lists one interface per line: `lo` with `127.0.0.1/8`, `eth0` with the Codespace's private address, and `docker0` from Docker-in-Docker. `ip route` starts with a line `default via <address> dev eth0`: the address after `via` is your **default gateway**, the next hop for every address that is not on a local network. `ip neigh` shows the gateway's IP address with its MAC address after `lladdr`. That entry is what ARP learned.

## Join two namespaces with a virtual cable

1. Create two namespaces and one veth pair (a virtual Ethernet cable) with one end in each:

```bash
sudo ip netns add red
sudo ip netns add blue
sudo ip link add veth-red netns red type veth peer name veth-blue netns blue
sudo ip -n red addr add 10.0.1.10/24 dev veth-red
sudo ip -n blue addr add 10.0.1.20/24 dev veth-blue
sudo ip -n red link set veth-red up
sudo ip -n blue link set veth-blue up
```

2. Note each end's MAC address (the value after `link/ether`):

```bash
sudo ip -n red link show veth-red
sudo ip -n blue link show veth-blue
```

3. Ping blue from red:

```bash
sudo ip netns exec red ping -c 3 10.0.1.20
```

You see three replies with `ttl=64` and 0% packet loss.

## Capture ARP and ICMP

1. Clear both neighbour tables, start a capture in blue, ping, and stop the capture:

```bash
sudo ip -n red neigh flush all
sudo ip -n blue neigh flush all
sudo ip netns exec blue tcpdump -e -n -i veth-blue -w /tmp/arp.pcap &
sleep 1
sudo ip netns exec red ping -c 2 10.0.1.20
sleep 1
sudo pkill tcpdump
```

2. Read the capture:

```bash
sudo tcpdump -e -n -r /tmp/arp.pcap
```

`-e` prints the MAC addresses. You see:

- An **ARP request** from red's MAC to `ff:ff:ff:ff:ff:ff` (broadcast): `Request who-has 10.0.1.20 tell 10.0.1.10`.
- An **ARP reply** from blue's MAC to red's MAC: `Reply 10.0.1.20 is-at` followed by blue's MAC.
- Two `ICMP echo request` and two `ICMP echo reply` lines, each with the two MACs in the Ethernet header.

Match the MACs with the ones you noted to see which namespace sent each frame.

## Watch ARP happen again

1. Look at red's neighbour table, flush it, and look again:

```bash
sudo ip -n red neigh
sudo ip -n red neigh flush all
sudo ip -n red neigh
```

The first command shows `10.0.1.20 dev veth-red lladdr ... REACHABLE` (or `STALE` after a while); after the flush the table is empty.

2. Watch the next ARP exchange live:

```bash
sudo ip netns exec blue timeout 5 tcpdump -e -n -i veth-blue arp &
sleep 1
sudo ip netns exec red ping -c 1 10.0.1.20
```

The who-has and is-at pair appears again, because red had forgotten blue's MAC. Run `sudo ip -n red neigh` once more: the entry is back.

## Check your work

- `ping` between the two namespaces shows replies and 0% packet loss.
- Your capture shows an ARP who-has and is-at pair followed by ICMP echo request and reply.
- You can say which MAC address belongs to `red` and which to `blue`.

## Clean up

1. Run `scripts/reset.sh`. It deletes the `red` and `blue` namespaces and prints a line for each. Delete the capture with `rm /tmp/arp.pcap`.
2. Keep the repository and the Codespace: every Codespaces lab uses them.
3. Stop the Codespace when you take a break: on github.com/codespaces, open the **...** menu next to it and choose **Stop codespace**. A stopped Codespace uses no compute hours; `scripts/reset.sh` removes every namespace and container the labs made.
