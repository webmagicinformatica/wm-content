# Lab: Build a router and NAT with network namespaces

**Goal:** build a client, a router and a server out of network namespaces, route between two subnets, see what a missing return route looks like, then add source NAT (masquerade) for internet access and destination NAT for a port forward.

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 35 minutes. Free within your monthly Codespaces allowance.

**Before you start:** open the Codespace and run `scripts/reset.sh` so you start from a clean state. Every command uses `sudo`, because namespaces, routes and nftables need root.

The network you build:

```text
client 10.0.1.10/24 --eth0--eth1-- router --eth2--eth0-- server 10.0.2.10/24
                                 10.0.1.1   10.0.2.1
                                   eth0 10.0.254.2/30 --- lab-up 10.0.254.1/30 (the Codespace)
```

## Build the three namespaces

1. Create the namespaces and the two virtual cables, and add the addresses:

```bash
for ns in client router server; do sudo ip netns add $ns; sudo ip -n $ns link set lo up; done
sudo ip link add eth0 netns client type veth peer name eth1 netns router
sudo ip link add eth2 netns router type veth peer name eth0 netns server
sudo ip -n client addr add 10.0.1.10/24 dev eth0
sudo ip -n router addr add 10.0.1.1/24 dev eth1
sudo ip -n router addr add 10.0.2.1/24 dev eth2
sudo ip -n server addr add 10.0.2.10/24 dev eth0
sudo ip -n client link set eth0 up
sudo ip -n router link set eth1 up
sudo ip -n router link set eth2 up
sudo ip -n server link set eth0 up
```

2. Try to reach the server and read the client's route table:

```bash
sudo ip netns exec client ping -c 1 10.0.2.10
sudo ip -n client route
```

`ping` fails at once with `ping: connect: Network is unreachable`. The route table has only `10.0.1.0/24 dev eth0 proto kernel scope link`: the client knows its own subnet and nothing else.

## Route through the router

1. Add default routes in client and server, and switch IP forwarding off in the router to see its effect:

```bash
sudo ip -n client route add default via 10.0.1.1
sudo ip -n server route add default via 10.0.2.1
sudo ip netns exec router sysctl -w net.ipv4.ip_forward=0
sudo ip netns exec client ping -c 2 -W 1 10.0.2.10
```

Now there is no error, only `100% packet loss`: the router receives the packets but, as a host that doesn't forward, drops them. (Some systems create namespaces with forwarding already on, so always set it explicitly.)

2. Switch forwarding on and ping again:

```bash
sudo ip netns exec router sysctl -w net.ipv4.ip_forward=1
sudo ip netns exec client ping -c 2 10.0.2.10
```

Replies arrive with `ttl=63`: the router took one off the starting value of 64.

3. Ask each namespace which route it would use:

```bash
sudo ip -n client route get 10.0.2.10
sudo ip -n router route get 10.0.2.10
```

The client answers `10.0.2.10 via 10.0.1.1 dev eth0 src 10.0.1.10` (the default route, next hop the router). The router answers `10.0.2.10 dev eth2 src 10.0.2.1` (directly connected, no next hop).

## See one-way traffic

1. Remove the server's return route, capture on the server for eight seconds, and ping:

```bash
sudo ip -n server route del default
sudo ip netns exec server timeout 8 tcpdump -n -i eth0 icmp &
sleep 1
sudo ip netns exec client ping -c 2 -W 1 10.0.2.10
```

The capture shows `IP 10.0.1.10 > 10.0.2.10: ICMP echo request` lines and no replies. The requests arrive, but the server has no route back to `10.0.1.0/24`, so it can't answer. Flow logs in a cloud show the same pattern: traffic in, nothing out.

2. Put the route back and check:

```bash
sudo ip -n server route add default via 10.0.2.1
sudo ip netns exec client ping -c 1 10.0.2.10
```

## Masquerade: reach the internet from client

1. Connect the router to the Codespace with a third veth pair and give the router a default route:

```bash
sudo ip link add lab-up type veth peer name eth0 netns router
sudo ip addr add 10.0.254.1/30 dev lab-up
sudo ip link set lab-up up
sudo ip -n router addr add 10.0.254.2/30 dev eth0
sudo ip -n router link set eth0 up
sudo ip -n router route add default via 10.0.254.1
```

2. The Codespace itself is a private machine behind NAT, so it needs three host-side lines too: allow forwarding for `lab-up` (Docker's firewall drops forwarded traffic by default) and masquerade the router's uplink address. If the `iptables` lines report `No chain/target/match by that name`, Docker isn't running and you can skip them.

```bash
sudo sysctl -w net.ipv4.ip_forward=1
sudo iptables -I DOCKER-USER -i lab-up -j ACCEPT
sudo iptables -I DOCKER-USER -o lab-up -j ACCEPT
sudo nft add table ip lab-host
sudo nft add chain ip lab-host postrouting '{ type nat hook postrouting priority srcnat; policy accept; }'
sudo nft add rule ip lab-host postrouting ip saddr 10.0.254.0/30 oifname != "lab-up" masquerade
```

3. Give the client a resolver and try the internet before the router does NAT:

```bash
sudo mkdir -p /etc/netns/client
echo "nameserver 1.1.1.1" | sudo tee /etc/netns/client/resolv.conf
sudo ip netns exec client curl -sS -m 5 -o /dev/null -w '%{http_code}\n' http://example.com
```

`ip netns exec` uses `/etc/netns/client/resolv.conf` as the namespace's `/etc/resolv.conf`. The request fails with `curl: (28) Resolving timed out`: even the DNS query leaves with source `10.0.1.10`, and nothing upstream knows the way back to that address.

4. Add the masquerade rule on the router:

```bash
sudo ip netns exec router nft add table ip lab-nat
sudo ip netns exec router nft add chain ip lab-nat postrouting '{ type nat hook postrouting priority srcnat; policy accept; }'
sudo ip netns exec router nft add rule ip lab-nat postrouting oifname "eth0" ip saddr 10.0.0.0/16 masquerade
```

5. Capture on both sides of the router while the client fetches a page:

```bash
sudo ip netns exec router timeout 10 tcpdump -l -n -i eth1 'tcp port 80' > /tmp/inside.txt 2>/dev/null &
sudo ip netns exec router timeout 10 tcpdump -l -n -i eth0 'tcp port 80' > /tmp/outside.txt 2>/dev/null &
sleep 1
sudo ip netns exec client curl -sS -m 5 -o /dev/null -w '%{http_code}\n' http://example.com
sleep 10; head -2 /tmp/inside.txt; head -2 /tmp/outside.txt
```

`curl` prints `200`. In `inside.txt` the SYN reads `10.0.1.10.<port> > <server>.80`; in `outside.txt` the same SYN reads `10.0.254.2.<port> > <server>.80`. The source address was rewritten to the router's, and the sequence numbers match, so it is the same connection.

## Destination NAT: a port forward

1. Start a small web server in `server`:

```bash
mkdir -p /tmp/www && echo "hello from server 10.0.2.10" > /tmp/www/index.html
sudo ip netns exec server python3 -m http.server 80 --directory /tmp/www > /tmp/web.log 2>&1 &
sleep 2
```

2. Forward port 8080 on the router's uplink to it, and test from the Codespace:

```bash
sudo ip netns exec router nft add chain ip lab-nat prerouting '{ type nat hook prerouting priority dstnat; policy accept; }'
sudo ip netns exec router nft add rule ip lab-nat prerouting iifname "eth0" tcp dport 8080 dnat to 10.0.2.10:80
curl -sS http://10.0.254.2:8080
cat /tmp/web.log
```

`curl` prints `hello from server 10.0.2.10`, and the log line shows the request came from `10.0.254.1`, the Codespace. A direct `curl http://10.0.2.10` from the Codespace would time out: the Codespace has no route to `10.0.2.0/24`. Only the forwarded port is reachable.

3. Read the router's rules:

```bash
sudo ip netns exec router nft list ruleset
```

Table `ip lab-nat` holds the `masquerade` rule in `postrouting` and the `dnat to 10.0.2.10:80` rule in `prerouting`.

## Check your work

- `client` pings `server` through `router` (`ttl=63`).
- `client` reaches example.com, and your two captures show the source changing from `10.0.1.10` to `10.0.254.2`.
- `curl http://10.0.254.2:8080` from the Codespace returns the server's page.
- `nft list ruleset` in `router` shows the masquerade and DNAT rules.

## Clean up

1. Run `scripts/reset.sh`. It stops the web server, deletes the namespaces, the `lab-up` link, the `lab-host` table and the two `DOCKER-USER` lines.
2. Delete the scratch files: `rm -rf /tmp/www /tmp/web.log /tmp/inside.txt /tmp/outside.txt`.
3. Stop the Codespace when you take a break; `scripts/reset.sh` removes every namespace and container the labs made.
