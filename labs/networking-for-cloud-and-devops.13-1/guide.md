# Lab: Troubleshooting drill

**Goal:** find and fix five hidden faults in a small network, one at a time, by walking the same ladder every time: name, route, filter, listener, application. Prove each fix with the check that found it.

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 35 minutes. Free within your monthly Codespaces allowance.

**Before you start:** open the Codespace and run `scripts/reset.sh`. Create `drill-notes.md`; for each fault you will write the failing flow, the check that found it and the fix.

## Create the drill script

1. Paste this to create `scripts/drill.sh`. The faults are stored base64-encoded at the end of the file, so you don't see them while copying. Don't decode or read them before you have tried; `scripts/drill.sh answers` prints them when you are done.

```bash
cat > scripts/drill.sh <<'DRILL'
#!/usr/bin/env bash
# Troubleshooting drill: builds a small network with five hidden faults.
#   scripts/drill.sh             build the drill network (removes an old one first)
#   scripts/drill.sh check       report which faults are fixed
#   scripts/drill.sh reload-dns  reload the DNS records after you edit them
#   scripts/drill.sh answers     print the faults (only after you have tried)
# The faults are stored base64-encoded at the end of this file, so you don't see them while copying.
set -u
SUDO=""
if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi
D=/tmp/netlab-drill
NSS="client router dns web"

stop_ns() {
  for ns in $NSS; do
    if $SUDO ip netns list | grep -qw "$ns"; then
      pids=$($SUDO ip netns pids "$ns")
      if [ -n "$pids" ]; then $SUDO kill $pids 2>/dev/null; fi
      sleep 0.2
      $SUDO ip netns delete "$ns"
    fi
  done
}

build() {
  command -v dnsmasq >/dev/null 2>&1 || $SUDO apt-get install -y -q dnsmasq-base >/dev/null
  stop_ns
  $SUDO rm -rf "$D"; mkdir -p "$D/www"
  echo "drill ok: the web page answers" > "$D/www/index.html"
  head -c 300000 /dev/zero | tr '\0' 'x' > "$D/www/big.txt"

  for ns in $NSS; do $SUDO ip netns add "$ns"; $SUDO ip -n "$ns" link set lo up; done
  $SUDO ip link add eth0 netns client type veth peer name eth1 netns router
  $SUDO ip link add eth2 netns router type veth peer name eth0 netns web
  $SUDO ip link add eth3 netns router type veth peer name eth0 netns dns
  $SUDO ip -n client addr add 10.0.1.10/24 dev eth0
  $SUDO ip -n router addr add 10.0.1.1/24 dev eth1
  $SUDO ip -n router addr add 10.0.2.1/24 dev eth2
  $SUDO ip -n router addr add 10.0.3.1/24 dev eth3
  $SUDO ip -n web addr add 10.0.2.10/24 dev eth0
  $SUDO ip -n dns addr add 10.0.3.53/24 dev eth0
  for pair in client:eth0 router:eth1 router:eth2 router:eth3 web:eth0 dns:eth0; do
    $SUDO ip -n "${pair%%:*}" link set "${pair##*:}" up
  done
  $SUDO ip -n client route add default via 10.0.1.1
  $SUDO ip -n web route add default via 10.0.2.1
  $SUDO ip -n dns route add default via 10.0.3.1
  $SUDO ip netns exec router sysctl -qw net.ipv4.ip_forward=1
  $SUDO mkdir -p /etc/netns/client
  echo "nameserver 10.0.3.53" | $SUDO tee /etc/netns/client/resolv.conf >/dev/null

  eval "$(faults)"

  $SUDO ip netns exec dns dnsmasq --no-resolv --no-hosts --addn-hosts="$D/hosts" \
    --listen-address=10.0.3.53 --bind-interfaces --user=root --pid-file="$D/dnsmasq.pid"
  sleep 2
  cat <<'TXT'
Drill network ready.
  client 10.0.1.10  ->  router 10.0.1.1 | 10.0.2.1 | 10.0.3.1
  web    10.0.2.10  (python3 http.server on port 80, files in /tmp/netlab-drill/www)
  dns    10.0.3.53  (dnsmasq; records in /tmp/netlab-drill/hosts; after editing: scripts/drill.sh reload-dns)
  client uses 10.0.3.53 as its resolver.
The goal: from client, both of these work:
  sudo ip netns exec client curl -sS -m 10 http://web.lab.internal/
  sudo ip netns exec client curl -sS -m 10 -o /dev/null -w '%{size_download}\n' http://web.lab.internal/big.txt
Run scripts/drill.sh check at any time.
TXT
}

reload_dns() {
  $SUDO kill -HUP "$(cat "$D/dnsmasq.pid")" && echo "DNS records reloaded."
}

result() {
  if [ "$2" = ok ]; then printf "  [fixed]     %s\n" "$1"; fixed=$((fixed + 1)); else printf "  [not fixed] %s\n" "$1"; fi
}

check() {
  fixed=0
  if ! $SUDO ip netns list | grep -qw web; then echo "No drill network. Run scripts/drill.sh first."; exit 1; fi
  echo "Drill check:"
  ans=$($SUDO ip netns exec client dig +short +time=2 +tries=1 web.lab.internal 2>/dev/null | head -1)
  real=$($SUDO ip -n web -4 -o addr show dev eth0 | awk '{print $4}' | cut -d/ -f1)
  if [ -n "$ans" ] && [ "$ans" = "$real" ]; then r=ok; else r=no; fi
  result "1 name: web.lab.internal resolves to the web server's address" "$r"
  $SUDO ip netns exec client ping -c 1 -W 2 10.0.2.10 >/dev/null 2>&1 && r=ok || r=no
  result "2 route: client and web can reach each other (both directions)" "$r"
  route_ok=$r
  if [ "$route_ok" = ok ]; then
    $SUDO ip netns exec client curl -s -o /dev/null --connect-timeout 3 http://10.0.2.10/; rc=$?
    { [ $rc -eq 0 ] || [ $rc -eq 7 ]; } && r=ok || r=no
    result "3 filter: TCP port 80 is not dropped on the way to web" "$r"
  else
    echo "  [waiting]   3 filter: fix the route first"
  fi
  $SUDO ip netns exec web ss -Hltn 'sport = :80' | awk '{print $4}' | grep -qvE '^127\.' && r=ok || r=no
  result "4 listener: the web server listens on an address other machines can reach" "$r"
  if [ "$route_ok" = ok ]; then
    $SUDO ip netns exec client ip route flush cache
    $SUDO ip netns exec client ping -c 1 -W 2 -M do -s 1472 10.0.2.10 >/dev/null 2>&1 && r=ok || r=no
    result "5 path: full-size 1500-byte packets travel between client and web" "$r"
  else
    echo "  [waiting]   5 path: fix the route first"
  fi
  echo "$fixed of 5 faults fixed."
}

faults() {
  base64 -d <<'B64'
cHJpbnRmICIxMC4wLjIuMTEgd2ViLmxhYi5pbnRlcm5hbFxuMTAuMC4zLjUzIGRucy5sYWIuaW50
ZXJuYWxcbiIgPiAiJEQvaG9zdHMiCmNobW9kIDY0NCAiJEQvaG9zdHMiCiRTVURPIGlwIC1uIHdl
YiByb3V0ZSBkZWwgZGVmYXVsdAokU1VETyBpcCAtbiByb3V0ZXIgbGluayBzZXQgZXRoMSBtdHUg
MTQwMAokU1VETyBpcCBuZXRucyBleGVjIHJvdXRlciBuZnQgLWYgLSA8PCdORlQnCnRhYmxlIGlu
ZXQgbGFiLWRyaWxsIHsKICAgIGNoYWluIGZvcndhcmQgewogICAgICAgIHR5cGUgZmlsdGVyIGhv
b2sgZm9yd2FyZCBwcmlvcml0eSBmaWx0ZXI7IHBvbGljeSBhY2NlcHQ7CiAgICAgICAgaXAgZGFk
ZHIgMTAuMC4yLjEwIHRjcCBkcG9ydCA4MCBjb3VudGVyIGRyb3AKICAgIH0KICAgIGNoYWluIG91
dHB1dCB7CiAgICAgICAgdHlwZSBmaWx0ZXIgaG9vayBvdXRwdXQgcHJpb3JpdHkgZmlsdGVyOyBw
b2xpY3kgYWNjZXB0OwogICAgICAgIGljbXAgdHlwZSBkZXN0aW5hdGlvbi11bnJlYWNoYWJsZSBp
Y21wIGNvZGUgZnJhZy1uZWVkZWQgZHJvcAogICAgfQp9Ck5GVAokU1VETyBpcCBuZXRucyBleGVj
IHdlYiBub2h1cCBweXRob24zIC1tIGh0dHAuc2VydmVyIDgwIC0tYmluZCAxMjcuMC4wLjEgLS1k
aXJlY3RvcnkgIiREL3d3dyIgPiIkRC93ZWIubG9nIiAyPiYxICYK
B64
}

case "${1:-build}" in
  build) build ;;
  check) check ;;
  reload-dns) reload_dns ;;
  answers) faults ;;
  *) echo "usage: $0 [build|check|reload-dns|answers]"; exit 1 ;;
esac
DRILL
chmod +x scripts/drill.sh
```

## Build the drill network

1. Run the script:

```bash
scripts/drill.sh
```

It prints the map: `client` (10.0.1.10) behind a `router`, a `web` server at 10.0.2.10 and a `dns` server at 10.0.3.53 that `client` uses as its resolver. It also prints the goal: from `client`, both commands below must work.

```bash
sudo ip netns exec client curl -sS -m 10 http://web.lab.internal/
sudo ip netns exec client curl -sS -m 10 -o /dev/null -w '%{size_download}\n' http://web.lab.internal/big.txt
```

The first should print `drill ok: the web page answers`; the second should print `300000`. `-m 10` makes curl give up after 10 seconds instead of waiting for minutes.

2. Run `scripts/drill.sh check`. It reports `0 of 5 faults fixed`. The faults show up one at a time: fixing one usually reveals the next symptom further along the path.

## Walk the ladder for each fault

1. **Define the failing flow** before touching anything: source, destination name, address, port and protocol. For example "client to web.lab.internal, TCP 80".
2. Climb the ladder from the bottom of the stack to the top, and stop at the first rung that fails:

| Rung | Question | Checks |
|---|---|---|
| Name | Does the name resolve to the right address? | `sudo ip netns exec client dig web.lab.internal`, compared with `sudo ip -n web addr` |
| Route | Can packets get there and back? | `ping`, `ip route get` in each namespace, `tcpdump` on both ends |
| Filter | Is something dropping the traffic? | `sudo ip netns exec router nft list ruleset` (look at the counters), `curl -v` (timeout or refused) |
| Listener | Is the service listening on a reachable address? | `sudo ip netns exec web ss -ltnp` |
| Application | Does the whole response arrive? | `curl` the large file, `ping -M do -s 1472` for full-size packets |

3. Write the check that found the fault in your notes, then make the **smallest change** that fixes it, and run the same check again to prove it. Run `scripts/drill.sh check` after each fix.

A few commands you will need:

- The DNS records live in `/tmp/netlab-drill/hosts` (one `address name` per line). After you edit the file, run `scripts/drill.sh reload-dns`.
- To delete one nftables rule, list the chain with handles and delete by number: `sudo ip netns exec router nft -a list ruleset`, then `sudo ip netns exec router nft delete rule inet lab-drill forward handle <number>`.
- To restart the web server, stop the old process (`sudo ip netns exec web ss -ltnp` shows its PID; `sudo kill <PID>`) and start it again with the options you want: `sudo ip netns exec web python3 -m http.server 80 --directory /tmp/netlab-drill/www > /tmp/netlab-drill/web.log 2>&1 &`.

## Compare a failing and a fixed flow

1. For one fault (the route fault works well), capture on `web` while the flow fails, and again after the fix:

```bash
sudo ip netns exec web timeout 8 tcpdump -n -i eth0 'icmp or tcp port 80' &
sleep 1
sudo ip netns exec client ping -c 2 -W 1 10.0.2.10
```

Note what the two captures show: which packets arrive, which leave, and what is missing in the failing one. A capture on both ends of a link turns "it doesn't work" into "packets arrive and no reply leaves", which points straight at one rung of the ladder.

## Write a runbook entry

1. In your notes, write five lines for the fault you found hardest:
   - **Symptom**: what the user sees (the exact error).
   - **Check**: the one command that confirms this cause.
   - **Cause**: what was wrong.
   - **Fix**: the smallest change.
   - **Prevent**: what would catch it earlier (a test, an alert, a review rule).

## Check your work

- `scripts/drill.sh check` reports `5 of 5 faults fixed`.
- Both goal commands work from `client`.
- Your notes name the failing check and the fix for each fault.

## Answers (read after trying)

1. **Name**: `dig` returns `10.0.2.11`, but `web` has `10.0.2.10`; `curl` fails with `Couldn't connect to server` after about 3 seconds (the router can't find `10.0.2.11`). Fix the line in `/tmp/netlab-drill/hosts` and run `scripts/drill.sh reload-dns`.
2. **Route**: `ping 10.0.2.10` gets no replies; `tcpdump` on `web` shows echo requests arriving and nothing leaving; `sudo ip -n web route` has no default route. Fix: `sudo ip -n web route add default via 10.0.2.1`.
3. **Filter**: ping works but `curl` times out; the router's ruleset has `ip daddr 10.0.2.10 tcp dport 80 counter ... drop` with a growing counter. Fix: delete that rule by its handle.
4. **Listener**: `curl` fails at once with `Couldn't connect to server` (a reset, not a timeout); `ss -ltnp` in `web` shows `127.0.0.1:80`. Fix: restart the server without `--bind 127.0.0.1`.
5. **Path MTU**: the small page works but `big.txt` stalls, and curl gives up after 10 seconds with `Operation timed out ... with 0 out of 300000 bytes received`; `ping -M do -s 1472 10.0.2.10` fails, while `-s 1372` works. `sudo ip -n router link` shows `mtu 1400` on `eth1`, while `client` uses 1500, and the router's `output` chain drops the ICMP "fragmentation needed" messages that would have told the sender. Fix: `sudo ip -n router link set eth1 mtu 1500`.

## Clean up

Run `scripts/reset.sh`. It stops the web and DNS servers, deletes the four namespaces and removes `/tmp/netlab-drill`. Keep `scripts/drill.sh`; you can run the drill again at any time. Stop the Codespace when you take a break; `scripts/reset.sh` removes every namespace and container the labs made.
