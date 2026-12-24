# Capstone: Design and build a small production-style network

**Goal:** design an address plan for a small company network, build a scaled-down copy of it with namespaces (a public load balancer with TLS, private app and database tiers, outbound NAT, private DNS and an office VPN), write the firewall rules for every flow, prove it with a check script, and write a one-page design note.

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 45 minutes. Free within your monthly Codespaces allowance.

**Before you start:**

- Open the Codespace, go to the repository root (`cd /workspaces/network-lab`) and run `scripts/reset.sh`.
- You need `scripts/overlap.py` from the lab "Subnetting workbook with ipcalc and Python". If it is missing, create it from that lab first.
- The office tunnel uses WireGuard. If `sudo ip link add wgtest type wireguard` fails in your Codespace (even after `sudo modprobe wireguard`), build everything else; only the office checks will fail. If it works, remove the test link with `sudo ip link delete wgtest`.

## The brief

A small company runs one shop application in the cloud.

- **Hub network** `10.10.0.0/16`: a public subnet `10.10.1.0/24` with the load balancer `lb` (10.10.1.10), and a shared-services subnet `10.10.2.0/24` with the private DNS server `dns` (10.10.2.53).
- **Production app network** `10.20.0.0/16`: app subnets `10.20.1.0/24` (`app1`, 10.20.1.10) and `10.20.2.0/24` (`app2`, 10.20.2.10), and a database subnet `10.20.3.0/24` (`db`, 10.20.3.10).
- **Staging app network** `10.30.0.0/16`: planned, not built.
- **Office** LAN `10.40.0.0/24`, connected by a WireGuard tunnel on `10.99.0.0/24` (hub end 10.99.0.1, office end 10.99.0.2).
- The `hub` namespace plays the cloud router, firewall and NAT gateway. Its public address is `198.51.100.10`. The `inet` namespace (198.51.100.1) plays the internet; the office's public address is `203.0.113.10`.

Required flows, and nothing else:

| # | From | To | Port |
|---|---|---|---|
| 1 | Internet | `https://shop.example.com` on 198.51.100.10, forwarded to `lb` | TCP 443 |
| 2 | `lb` | `app1`, `app2` | TCP 8080 |
| 3 | App tier | `db` | TCP 5432 |
| 4 | Private servers | `dns` | UDP and TCP 53 |
| 5 | App tier | Internet, through NAT as 198.51.100.10 | any |
| 6 | Office, only through the tunnel | every private server's admin port | TCP 2222 |

## Write the address plan

1. Write the top-level ranges and check them for overlaps:

```bash
mkdir -p capstone
cat > capstone/plan.txt <<'EOF'
# name       cidr
hub          10.10.0.0/16
app-prod     10.20.0.0/16
app-staging  10.30.0.0/16
office       10.40.0.0/24
office-vpn   10.99.0.0/24
EOF
scripts/overlap.py capstone/plan.txt
```

It prints `no overlaps`. The subnets live inside these ranges, so they belong in the design note, not in this file: the checker would report each subnet as overlapping its parent.

## Build the network

1. Create the build script. It makes the namespaces, links, addresses and routes, the private DNS server, the app servers on port 8080, the database port 5432, admin listeners on port 2222, an "internet" echo server that answers with the caller's address, and the nginx load balancer with a certificate for `shop.example.com`. It adds no firewall or NAT: that is your part.

```bash
cat > capstone/build.sh <<'CAPEOF'
#!/usr/bin/env bash
# Builds the capstone network: namespaces, links, addresses, routes and services.
# Firewall and NAT rules (capstone/hub.nft) and the WireGuard tunnel are added separately.
set -euo pipefail
SUDO=""
if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi
cd "$(dirname "$0")"
RUN=/tmp/netlab-capstone
NSS="inet hub dns app1 app2 db office"

# Start clean: remove old capstone namespaces and the load balancer container.
for ns in $NSS lb; do
  if $SUDO ip netns list | grep -qw "$ns"; then
    pids=$($SUDO ip netns pids "$ns")
    if [ -n "$pids" ] && [ "$ns" != lb ]; then $SUDO kill $pids 2>/dev/null || true; fi
    $SUDO ip netns delete "$ns"
  fi
done
docker rm -f cap-lb >/dev/null 2>&1 || true
$SUDO rm -rf "$RUN"; mkdir -p "$RUN"

for ns in $NSS; do $SUDO ip netns add "$ns"; $SUDO ip -n "$ns" link set lo up; done

# Certificate for shop.example.com from a small CA (kept in capstone/pki).
if [ ! -f pki/shop.crt ]; then
  mkdir -p pki
  openssl req -x509 -newkey rsa:2048 -nodes -keyout pki/ca.key -out pki/ca.crt -days 30 \
    -subj "/CN=Capstone CA" 2>/dev/null
  openssl req -newkey rsa:2048 -nodes -keyout pki/shop.key -out pki/shop.csr \
    -subj "/CN=shop.example.com" 2>/dev/null
  printf "subjectAltName=DNS:shop.example.com\nextendedKeyUsage=serverAuth\n" > pki/shop.ext
  openssl x509 -req -in pki/shop.csr -CA pki/ca.crt -CAkey pki/ca.key -CAcreateserial \
    -days 30 -extfile pki/shop.ext -out pki/shop.crt 2>/dev/null
fi

# The load balancer: nginx in a container with no network, adopted as namespace "lb".
mkdir -p lb
cat > lb/default.conf <<'NGINX'
upstream app {
    zone app 64k;
    server 10.20.1.10:8080 max_fails=2 fail_timeout=10s;
    server 10.20.2.10:8080 max_fails=2 fail_timeout=10s;
}
server {
    listen 443 ssl;
    http2 on;
    server_name shop.example.com;
    ssl_certificate     /etc/nginx/pki/shop.crt;
    ssl_certificate_key /etc/nginx/pki/shop.key;
    location / {
        proxy_pass http://app;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 2s;
    }
}
NGINX
docker run -d --name cap-lb --label netlab=1 --network none \
  -v "$PWD/lb:/etc/nginx/conf.d:ro" -v "$PWD/pki:/etc/nginx/pki:ro" nginx:alpine >/dev/null
sleep 1
$SUDO ip netns attach lb "$(docker inspect -f '{{.State.Pid}}' cap-lb)"

# Links. Each line: namespace interface address  <->  namespace interface address
link() {
  $SUDO ip link add "$2" netns "$1" type veth peer name "$5" netns "$4"
  $SUDO ip -n "$1" addr add "$3" dev "$2"; $SUDO ip -n "$1" link set "$2" up
  $SUDO ip -n "$4" addr add "$6" dev "$5"; $SUDO ip -n "$4" link set "$5" up
}
link hub eth0 198.51.100.10/24   inet   eth0 198.51.100.1/24
link hub eth1 10.10.1.1/24       lb     eth0 10.10.1.10/24
link hub eth2 10.10.2.1/24       dns    eth0 10.10.2.53/24
link hub eth3 10.20.1.1/24       app1   eth0 10.20.1.10/24
link hub eth4 10.20.2.1/24       app2   eth0 10.20.2.10/24
link hub eth5 10.20.3.1/24       db     eth0 10.20.3.10/24
link inet eth1 203.0.113.1/24    office eth0 203.0.113.10/24

# Routes: every private namespace uses the hub; the hub uses the internet.
for pair in lb:10.10.1.1 dns:10.10.2.1 app1:10.20.1.1 app2:10.20.2.1 db:10.20.3.1; do
  $SUDO ip -n "${pair%%:*}" route add default via "${pair##*:}"
done
$SUDO ip -n hub route add default via 198.51.100.1
$SUDO ip -n office route add default via 203.0.113.1
# The "internet" can try private addresses through the hub, so the firewall really has to stop them.
$SUDO ip -n inet route add 10.0.0.0/8 via 198.51.100.10
$SUDO ip netns exec hub sysctl -qw net.ipv4.ip_forward=1
$SUDO ip netns exec inet sysctl -qw net.ipv4.ip_forward=1

# Private DNS.
printf "10.10.1.10 lb.lab.internal\n10.20.1.10 app1.lab.internal\n10.20.2.10 app2.lab.internal\n10.20.3.10 db.lab.internal\n" > "$RUN/hosts"
$SUDO ip netns exec dns dnsmasq --no-resolv --no-hosts --addn-hosts="$RUN/hosts" \
  --listen-address=10.10.2.53 --bind-interfaces --user=root --pid-file="$RUN/dnsmasq.pid"
for ns in app1 app2 db; do
  $SUDO mkdir -p "/etc/netns/$ns"
  echo "nameserver 10.10.2.53" | $SUDO tee "/etc/netns/$ns/resolv.conf" >/dev/null
done

# Services: two app servers on 8080, a database port, admin ports, and an internet echo server.
for app in app1 app2; do
  mkdir -p "$RUN/$app"; echo "hello from $app" > "$RUN/$app/index.html"
  $SUDO ip netns exec "$app" nohup python3 -m http.server 8080 --directory "$RUN/$app" >/dev/null 2>&1 &
done
for ns in app1 app2 db; do
  $SUDO ip netns exec "$ns" nohup nc -lk 2222 >/dev/null 2>&1 &
done
$SUDO ip netns exec db nohup nc -lk 5432 >/dev/null 2>&1 &
cat > "$RUN/echo.py" <<'PY'
import http.server
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = (self.client_address[0] + "\n").encode()
        self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *args):
        pass
http.server.ThreadingHTTPServer(("198.51.100.1", 80), H).serve_forever()
PY
$SUDO ip netns exec inet nohup python3 "$RUN/echo.py" >/dev/null 2>&1 &
# Wait until the servers listen (Python can take a few seconds to start).
for i in $(seq 1 30); do
  if $SUDO ip netns exec inet ss -Hltn 'sport = :80' | grep -q . \
     && $SUDO ip netns exec app1 ss -Hltn 'sport = :8080' | grep -q . \
     && $SUDO ip netns exec app2 ss -Hltn 'sport = :8080' | grep -q .; then break; fi
  sleep 0.5
done
echo "Capstone network built. Next: load capstone/hub.nft and set up the WireGuard tunnel."
CAPEOF
chmod +x capstone/build.sh
capstone/build.sh
```

It ends with `Capstone network built.` The load balancer is an nginx container started with no network; `ip netns attach` names its network namespace `lb`, so you wire it up like any other namespace. Private keys go to `capstone/pki`, which the `.gitignore` keeps out of Git.

2. See what works before any rules:

```bash
sudo ip netns exec inet curl -sS -m 3 http://10.20.1.10:8080/
sudo ip netns exec app1 curl -sS -m 3 http://198.51.100.1/
```

The first command prints `hello from app1`: the internet reaches a private app server directly, which is exactly what the firewall must stop. The second prints `10.20.1.10`: the app server reaches the internet without NAT, using its private address.

## Write the firewall and NAT rules

1. Write `capstone/hub.nft` yourself from the flow table: a NAT table with the port forward for flow 1 and the masquerade for flow 5, and a filter table whose `forward` chain drops by default and allows each flow, plus an `input` chain that protects the hub itself and lets the WireGuard UDP port in. Then compare with this reference:

```bash
cat > capstone/hub.nft <<'CAPEOF'
# Firewall and NAT for the hub. Load with:
#   sudo ip netns exec hub nft -f capstone/hub.nft
# Loading the file again replaces the rules (the tables are destroyed first).
table ip lab-nat
delete table ip lab-nat
table inet lab-fw
delete table inet lab-fw

define PUBLIC_IP = 198.51.100.10
define LB        = 10.10.1.10
define DNS       = 10.10.2.53
define APP_NETS  = { 10.20.1.0/24, 10.20.2.0/24 }
define DB        = 10.20.3.10
define PRIVATE   = { 10.10.0.0/16, 10.20.0.0/16 }
define OFFICE_VPN = 10.99.0.0/24

table ip lab-nat {
    chain prerouting {
        type nat hook prerouting priority dstnat; policy accept;
        # Public HTTPS on the hub's public address goes to the load balancer.
        iifname "eth0" ip daddr $PUBLIC_IP tcp dport 443 dnat to $LB:443
    }
    chain postrouting {
        type nat hook postrouting priority srcnat; policy accept;
        # Outbound NAT: private sources leave with the hub's public address.
        oifname "eth0" ip saddr $PRIVATE masquerade
    }
}

table inet lab-fw {
    chain input {
        type filter hook input priority filter; policy drop;
        ct state established,related accept
        iifname "lo" accept
        # The WireGuard tunnel from the office.
        iifname "eth0" udp dport 51820 accept
        icmp type echo-request accept
        counter drop
    }

    chain forward {
        type filter hook forward priority filter; policy drop;
        ct state established,related accept
        ct state invalid drop

        # 1. Internet to the load balancer, only HTTPS that was DNATed.
        iifname "eth0" ip daddr $LB tcp dport 443 ct status dnat accept
        # 2. Load balancer to the app tier.
        ip saddr $LB ip daddr $APP_NETS tcp dport 8080 accept
        # 3. App tier to the database.
        ip saddr $APP_NETS ip daddr $DB tcp dport 5432 accept
        # 4. Private servers to the private DNS server.
        ip saddr $PRIVATE ip daddr $DNS udp dport 53 accept
        ip saddr $PRIVATE ip daddr $DNS tcp dport 53 accept
        # 5. App tier out to the internet (NAT happens in lab-nat).
        ip saddr $APP_NETS oifname "eth0" accept
        # 6. Admin access only from the office, through the tunnel.
        iifname "wg0" ip saddr $OFFICE_VPN tcp dport 2222 accept
        iifname "wg0" ip saddr $OFFICE_VPN icmp type echo-request accept

        counter drop
    }
}
CAPEOF
sudo ip netns exec hub nft -f capstone/hub.nft
```

The first four lines create each table and then delete it, so you can load the file again after every change. `ct status dnat` in flow 1 accepts only connections that came through the port forward, so `10.10.1.10:443` can't be reached directly. Flow 6 matches `iifname "wg0"`: an admin connection is accepted only if it arrived through the tunnel.

2. Repeat the two tests from the build step: the direct call to `10.20.1.10:8080` now times out, and `app1` now reaches the internet as `198.51.100.10`.

## Add the office tunnel

1. Create keys outside the repository:

```bash
mkdir -p ~/wg-capstone && cd ~/wg-capstone
(umask 077; wg genkey | tee hub.key | wg pubkey > hub.pub)
(umask 077; wg genkey | tee office.key | wg pubkey > office.pub)
```

2. Configure the hub end. The hub accepts from the office peer only its tunnel address:

```bash
sudo ip -n hub link add wg0 type wireguard
sudo ip netns exec hub wg set wg0 private-key ./hub.key listen-port 51820 \
  peer "$(cat office.pub)" allowed-ips 10.99.0.2/32
sudo ip -n hub addr add 10.99.0.1/24 dev wg0
sudo ip -n hub link set wg0 up
```

3. Configure the office end. Its `AllowedIPs` let the tunnel range and both cloud networks through the tunnel, and the two routes send that traffic into it:

```bash
sudo ip -n office link add wg0 type wireguard
sudo ip netns exec office wg set wg0 private-key ./office.key \
  peer "$(cat hub.pub)" allowed-ips 10.99.0.0/24,10.10.0.0/16,10.20.0.0/16 \
  endpoint 198.51.100.10:51820 persistent-keepalive 25
sudo ip -n office addr add 10.99.0.2/24 dev wg0
sudo ip -n office link set wg0 up
sudo ip -n office route add 10.10.0.0/16 dev wg0
sudo ip -n office route add 10.20.0.0/16 dev wg0
cd /workspaces/network-lab
```

4. Test admin access:

```bash
sudo ip netns exec office nc -zv -w 3 10.20.1.10 2222
sudo ip netns exec inet nc -zv -w 3 10.20.1.10 2222
```

From the office: `Connection to 10.20.1.10 2222 port [tcp/*] succeeded!`. From the internet: `timed out`.

## Prove every flow

1. Create the check script:

```bash
cat > scripts/capstone-check.sh <<'CAPEOF'
#!/usr/bin/env bash
# Checks the capstone network against the brief. Run from the repository root.
set -u
SUDO=""
if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi
cd "$(dirname "$0")/.."
pass=0; fail=0
in_ns() { local ns=$1; shift; $SUDO ip netns exec "$ns" "$@"; }
ok()  { printf "  PASS  %s\n" "$1"; pass=$((pass + 1)); }
bad() { printf "  FAIL  %s\n" "$1"; fail=$((fail + 1)); }
expect_open()   { if in_ns "$1" nc -z -w 2 "$2" "$3" 2>/dev/null; then ok "$4"; else bad "$4"; fi; }
expect_closed() { if in_ns "$1" nc -z -w 2 "$2" "$3" 2>/dev/null; then bad "$4"; else ok "$4"; fi; }

for ns in inet hub lb dns app1 app2 db office; do
  if ! $SUDO ip netns list | grep -qw "$ns"; then echo "Namespace $ns is missing. Run capstone/build.sh first."; exit 1; fi
done

echo "1. HTTPS through the load balancer"
seen=""
for i in 1 2 3 4; do
  seen="$seen $(in_ns inet curl -sS -m 3 --cacert capstone/pki/ca.crt \
    --resolve shop.example.com:443:198.51.100.10 https://shop.example.com/ 2>/dev/null)"
done
if echo "$seen" | grep -q app1 && echo "$seen" | grep -q app2; then
  ok "https://shop.example.com from the internet reaches app1 and app2"
else
  bad "https://shop.example.com from the internet reaches app1 and app2 (got:${seen:- nothing})"
fi

echo "2. Private tiers unreachable from outside"
expect_closed inet 10.10.1.10 443  "internet -> load balancer directly (10.10.1.10:443) is blocked"
expect_closed inet 10.20.1.10 8080 "internet -> app1:8080 is blocked"
expect_closed inet 10.20.3.10 5432 "internet -> db:5432 is blocked"
expect_closed inet 10.10.2.53 53   "internet -> private DNS (tcp 53) is blocked"
expect_closed inet 198.51.100.10 2222 "internet -> hub public address port 2222 is blocked"
expect_closed lb   10.20.3.10 5432 "load balancer -> db:5432 is blocked (only the app tier may)"
expect_open   app1 10.20.3.10 5432 "app1 -> db:5432 is allowed"
expect_open   lb   10.20.2.10 8080 "load balancer -> app2:8080 is allowed"

echo "3. Outbound NAT"
src=$(in_ns app1 curl -sS -m 3 http://198.51.100.1/ 2>/dev/null)
if [ "$src" = "198.51.100.10" ]; then ok "app1 reaches the internet as 198.51.100.10"; else bad "app1 reaches the internet as 198.51.100.10 (got: ${src:-no answer})"; fi

echo "4. Admin access only from the office, through WireGuard"
if in_ns office ip route get 10.20.1.10 2>/dev/null | grep -q "dev wg"; then
  ok "office sends traffic for 10.20.0.0/16 into the tunnel"
else
  bad "office sends traffic for 10.20.0.0/16 into the tunnel"
fi
expect_open   office 10.20.1.10 2222 "office -> app1 admin port 2222 is allowed"
expect_open   office 10.20.3.10 2222 "office -> db admin port 2222 is allowed"
expect_closed office 10.20.3.10 5432 "office -> db:5432 is blocked (admin port only)"
expect_closed inet   10.20.1.10 2222 "internet -> app1 admin port is blocked"
expect_closed lb     10.20.1.10 2222 "load balancer -> app1 admin port is blocked"

echo "5. Private DNS"
ans=$(in_ns app1 dig +short +time=2 +tries=1 db.lab.internal 2>/dev/null)
if [ "$ans" = "10.20.3.10" ]; then ok "app1 resolves db.lab.internal to 10.20.3.10"; else bad "app1 resolves db.lab.internal to 10.20.3.10 (got: ${ans:-nothing})"; fi
if in_ns inet dig +short +time=2 +tries=1 @10.10.2.53 db.lab.internal >/dev/null 2>&1; then
  bad "the private DNS server does not answer the internet"
else
  ok "the private DNS server does not answer the internet"
fi

echo "6. Plan and design note"
if [ -f capstone/plan.txt ] && python3 scripts/overlap.py capstone/plan.txt >/dev/null; then
  ok "capstone/plan.txt has no overlaps"
else
  bad "capstone/plan.txt exists and has no overlaps"
fi
if [ -s capstone/README.md ]; then ok "capstone/README.md exists"; else bad "capstone/README.md exists"; fi

echo
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
CAPEOF
chmod +x scripts/capstone-check.sh
```

2. Write a first line of the design note (you complete it in the last step), then run the checks:

```bash
echo "# Capstone design note" > capstone/README.md
scripts/capstone-check.sh
```

The script runs twenty checks in six groups and takes around 20 seconds, because every blocked connection has to time out. With the reference rules and the tunnel it ends with `20 passed, 0 failed`. Each `FAIL` line names the flow; fix your rules, load them again with `sudo ip netns exec hub nft -f capstone/hub.nft`, and run the script again. To see which rule dropped something, read the counters: `sudo ip netns exec hub nft list chain inet lab-fw forward`.

## Write the design note

1. Write `capstone/README.md` in the editor (one page). Include:
   - **Diagram**: the namespaces as boxes with their addresses, the hub in the middle, the internet and the office outside. A text diagram is fine.
   - **Address plan**: the table from the brief, including the subnets and the reserved staging range.
   - **Flows and rules**: the six flows, each with the `hub.nft` rule that allows it, and the default drop.
   - **Cloud mapping**: how the design maps to one cloud of your choice. For AWS, for example: hub and app networks as VPCs joined by a transit gateway, the load balancer as an Application Load Balancer in public subnets, the masquerade as a NAT gateway, the forward rules as security groups (with `db` referencing the app tier's group), the private DNS as a Route 53 private hosted zone, and the office tunnel as a Site-to-Site VPN.

2. Run `scripts/capstone-check.sh` one last time.

## Check your work

- `scripts/capstone-check.sh` passes all its checks: HTTPS through the load balancer, private tiers unreachable from outside, outbound NAT, office-only admin access and DNS.
- Your design note is in `capstone/README.md`.

## Clean up

1. Run `scripts/reset.sh`. It deletes every namespace (with the `wg0` interfaces and the hub's rules), removes the `cap-lb` container and `/tmp/netlab-capstone`.
2. Delete the tunnel keys: `rm -rf ~/wg-capstone`. Keep the `capstone/` files; you may want to commit `plan.txt`, `hub.nft`, `build.sh` and `README.md` as a portfolio piece (the `pki/` keys stay ignored).
3. Stop the Codespace: on github.com/codespaces, open the **...** menu next to it and choose **Stop codespace**. Stop it whenever you take a break; `scripts/reset.sh` removes every namespace and container the labs made.
