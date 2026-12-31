# Lab: Firewall rules with nftables and a WireGuard tunnel

**Goal:** write a stateful firewall policy on a router and count what it drops, see why a stateless rule set breaks replies, then join two sites with a WireGuard tunnel and confirm that the internet in between only sees encrypted UDP.

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 35 minutes. Free within your monthly Codespaces allowance.

**Before you start:** open the Codespace. The tunnel part needs the WireGuard kernel module, which Codespaces normally have. Check it now:

```bash
sudo ip link add wgtest type wireguard && sudo ip link delete wgtest && echo "WireGuard OK"
```

If it prints `WireGuard OK`, you are ready. If it prints `Error: Unknown device type.`, run `sudo modprobe wireguard` and try again. If that also fails, your machine has no WireGuard module: do the firewall parts, and read the tunnel part without running it.

## Build the network and start two services

1. Rebuild the client, router and server namespaces:

```bash
scripts/reset.sh
scripts/topology.sh
```

2. Start a web server on port 80 and an SSH-like listener on port 2222 in `server`:

```bash
mkdir -p /tmp/www && echo "web page from server" > /tmp/www/index.html
sudo ip netns exec server python3 -m http.server 80 --directory /tmp/www > /tmp/web.log 2>&1 &
sudo ip netns exec server nc -lk 2222 > /dev/null &
sleep 2
sudo ip netns exec client curl -sS -m 3 http://10.0.2.10/
sudo ip netns exec client nc -zv -w 3 10.0.2.10 2222
```

Before any firewall, both work: `web page from server` and `Connection to 10.0.2.10 2222 port [tcp/*] succeeded!`.

## A stateful policy on the router

1. Write the policy to a file and load it into the router:

```bash
cat > /tmp/router-stateful.nft <<'EOF'
table inet lab-fw {
    chain forward {
        type filter hook forward priority filter; policy drop;
        ct state established,related accept
        iifname "eth1" ip saddr 10.0.1.0/24 ip daddr 10.0.2.10 tcp dport 80 accept
        counter drop
    }
}
EOF
sudo ip netns exec router nft -f /tmp/router-stateful.nft
```

Read it top to bottom. The `forward` hook sees packets the router passes between interfaces. Replies to connections the router has already seen are accepted by `ct state established,related` (connection tracking). New connections are accepted only from the client network to the server on port 80. Everything else reaches `counter drop`, which counts and drops it; the `policy drop` would drop it anyway, but without a count.

2. Test the three flows:

```bash
sudo ip netns exec client curl -sS -m 3 http://10.0.2.10/
sudo ip netns exec client nc -zv -w 3 10.0.2.10 2222
sudo ip netns exec client ping -c 1 -W 1 10.0.2.10
sudo ip netns exec router nft list ruleset
```

The web page still loads. Port 2222 now fails with `timed out: Operation now in progress`, and ping shows 100% packet loss. The ruleset shows `counter packets <n> bytes <n> drop` with a number above zero: your blocked attempts.

## A stateless rule set

1. Replace the policy with one that has no connection tracking:

```bash
sudo ip netns exec router nft delete table inet lab-fw
cat > /tmp/router-stateless.nft <<'EOF'
table inet lab-fw {
    chain forward {
        type filter hook forward priority filter; policy drop;
        iifname "eth1" ip saddr 10.0.1.0/24 ip daddr 10.0.2.10 tcp dport 80 accept
        counter drop
    }
}
EOF
sudo ip netns exec router nft -f /tmp/router-stateless.nft
sudo ip netns exec client curl -sS -m 3 http://10.0.2.10/
```

`curl` now fails with `Connection timed out after 3002 milliseconds`. The SYN is allowed out, but the server's SYN-ACK comes back from port 80 to the client's random port, and no rule allows that direction.

2. Allow the return traffic explicitly, as you would in a stateless network ACL:

```bash
sudo ip netns exec router nft insert rule inet lab-fw forward iifname "eth2" ip saddr 10.0.2.10 tcp sport 80 ip daddr 10.0.1.0/24 tcp dport 1024-65535 accept
sudo ip netns exec client curl -sS -m 3 http://10.0.2.10/
```

The page loads again. A stateless filter needs a rule for each direction, including the ephemeral port range the client picks from.

3. Go back to the stateful policy for the rest of the lab:

```bash
sudo ip netns exec router nft delete table inet lab-fw
sudo ip netns exec router nft -f /tmp/router-stateful.nft
```

## Two sites and an internet

1. Build `office` and `cloud`, connected only through an `internet` namespace. They use documentation addresses as their public addresses:

```bash
for ns in office internet cloud; do sudo ip netns add $ns; sudo ip -n $ns link set lo up; done
sudo ip link add eth0 netns office type veth peer name eth1 netns internet
sudo ip link add eth2 netns internet type veth peer name eth0 netns cloud
sudo ip -n office addr add 203.0.113.10/24 dev eth0
sudo ip -n internet addr add 203.0.113.1/24 dev eth1
sudo ip -n internet addr add 198.51.100.1/24 dev eth2
sudo ip -n cloud addr add 198.51.100.10/24 dev eth0
sudo ip -n office link set eth0 up
sudo ip -n internet link set eth1 up
sudo ip -n internet link set eth2 up
sudo ip -n cloud link set eth0 up
sudo ip -n office route add default via 203.0.113.1
sudo ip -n cloud route add default via 198.51.100.1
sudo ip netns exec internet sysctl -qw net.ipv4.ip_forward=1
sudo ip netns exec office ping -c 1 198.51.100.10
```

The ping between the two public addresses works.

2. Create a key pair for each side, outside the repository so it is never committed. `umask 077` makes the files readable only by you:

```bash
mkdir -p ~/wg-lab && cd ~/wg-lab
(umask 077; wg genkey | tee office.key | wg pubkey > office.pub)
(umask 077; wg genkey | tee cloud.key | wg pubkey > cloud.pub)
cat office.pub cloud.pub
```

Each `.pub` file holds one line of 44 characters ending in `=`. Only public keys are ever shared with the other side.

## Join them with WireGuard

1. Create `wg0` in each site and configure it. `AllowedIPs` is both the routing table and the filter of the tunnel: the office sends only `10.99.0.2` into it, and accepts from it only packets from that address.

```bash
sudo ip -n office link add wg0 type wireguard
sudo ip netns exec office wg set wg0 private-key ./office.key listen-port 51820 \
  peer "$(cat cloud.pub)" allowed-ips 10.99.0.2/32 endpoint 198.51.100.10:51820
sudo ip -n office addr add 10.99.0.1/24 dev wg0
sudo ip -n office link set wg0 up

sudo ip -n cloud link add wg0 type wireguard
sudo ip netns exec cloud wg set wg0 private-key ./cloud.key listen-port 51820 \
  peer "$(cat office.pub)" allowed-ips 10.99.0.1/32 endpoint 203.0.113.10:51820
sudo ip -n cloud addr add 10.99.0.2/24 dev wg0
sudo ip -n cloud link set wg0 up
```

2. In a second terminal, capture everything the `internet` namespace forwards from the office:

```bash
sudo ip netns exec internet tcpdump -n -i eth1
```

3. Back in the first terminal, ping across the tunnel and read the tunnel state:

```bash
sudo ip netns exec office ping -c 3 10.99.0.2
sudo ip netns exec office wg show
```

The pings succeed. `wg show` lists the peer with its endpoint, `allowed ips: 10.99.0.2/32`, a `latest handshake` a few seconds ago and bytes transferred. The capture shows only lines such as `203.0.113.10.51820 > 198.51.100.10.51820: UDP, length 148` (the handshake), then `UDP, length 128` for each ping (newer tcpdump versions may label them WireGuard). No ICMP and no `10.99.0.x` address is visible: the internet carries encrypted UDP between two public addresses. Stop the capture with Ctrl+C.

## See why tunnels need a smaller MTU

1. Read the tunnel's MTU and send pings that are not allowed to fragment (`-M do`):

```bash
sudo ip -n office link show wg0 | head -1
sudo ip netns exec office ping -c 1 -M do -s 1392 10.99.0.2
sudo ip netns exec office ping -c 1 -M do -s 1393 10.99.0.2
```

`wg0` has `mtu 1420`, 80 bytes less than the `1500` of the link underneath, to leave room for the outer IP, UDP and WireGuard headers. A 1392-byte payload plus 28 bytes of IP and ICMP headers is exactly 1420, so it passes. One byte more fails with `Message too long` (`ping: sendmsg: Message too long`; older versions of `ping` print `ping: local error: message too long, mtu=1420`).

2. Lower the tunnel MTU, as you would when the path underneath is smaller (another tunnel, a provider link):

```bash
sudo ip -n office link set wg0 mtu 1380
sudo ip netns exec office ping -c 1 -M do -s 1393 10.99.0.2
sudo ip netns exec office ping -c 1 -M do -s 1352 10.99.0.2
```

Now the limit is 1352 bytes of payload. If a tunnel's MTU is larger than the path can carry, small packets work and large ones are lost, which looks like "ping works but downloads hang". Lowering the MTU or clamping the TCP MSS fixes it.

## Check your work

- `client` reaches `server` on port 80 but not on port 2222.
- `nft list ruleset` in `router` shows counters on the drop rule.
- `office` pings `10.99.0.2` through `wg0`, while the capture in `internet` shows only UDP datagrams on port 51820.

## Clean up

1. Go back to the repository (`cd /workspaces/network-lab`) and run `scripts/reset.sh`. It deletes every namespace, which removes the `wg0` interfaces and the router's rules.
2. Delete the scratch files and the keys: `rm -rf ~/wg-lab /tmp/www /tmp/web.log /tmp/router-stateful.nft /tmp/router-stateless.nft`.
3. Stop the Codespace when you take a break; `scripts/reset.sh` removes every namespace and container the labs made.
