# Lab: Filter, redirect and NAT with nftables

**Goal**

On node2, write a persistent nftables ruleset in `/etc/nftables.conf`: an `inet filter` table that accepts established traffic, SSH (ports 22 and 2222), ICMP and TCP port 8080 and drops all other input, and an `inet nat` table that sends TCP port 80 to the web container. Then prove from node1 that `curl http://node2` works and port 9000 is blocked.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Continue on node2 from the SSH lab: SSH listens on ports 22 and 2222.
- The Podman container `web` from the containers lab answers on port 8080. Check from node1: `curl -s http://node2:8080 | head -3` prints the start of your page.
- **Multipass has no console.** It reaches node2 only over SSH, so a firewall that blocks port 22 locks you out for good. This lab keeps SSH open and adds an automatic undo in case something goes wrong.

## Check what is already there

1. Open a shell on node2 and become root:

   ```bash
   multipass shell node2
   sudo -i
   ```

2. Make sure only one firewall manager runs:

   ```bash
   ufw status
   ```

   It should print `Status: inactive`. If ufw is active, run `ufw disable` first: two managers on one host fight over the same packets.

3. Install the nftables tools (already present on most Ubuntu servers) and look at the current ruleset:

   ```bash
   apt-get install -y nftables
   nft list ruleset
   ```

   You may see tables that Podman created for the container's port 8080, such as `table inet netavark` or `table ip nat` with `NETAVARK` chains. Leave them alone. Your file will replace only its own two tables, never the whole ruleset, which is why it does not start with `flush ruleset` like Ubuntu's sample file.

4. Check the container. It is the rootful container from the containers lab, started by the Quadlet file `/etc/containers/systemd/web.container`:

   ```bash
   podman ps --format '{{.Names}} {{.Ports}}'
   ```

   It lists `web` with `0.0.0.0:8080->80/tcp`.

5. Give the container a fixed address. Podman reaches a rootful container through its own DNAT rule for port 8080, and a connection gets only one destination NAT: a `redirect` from port 80 to 8080 would stop Podman's rule from ever applying. So your port 80 rule sends traffic straight to the container's address, and that address must not change when the container restarts. Add an `IP=` line to the Quadlet file and restart the service:

   ```bash
   sed -i '/^PublishPort=/a IP=10.88.0.10' /etc/containers/systemd/web.container
   grep -E '^(PublishPort|IP)=' /etc/containers/systemd/web.container
   systemctl daemon-reload
   systemctl restart web
   podman inspect -f '{{.NetworkSettings.IPAddress}}' web
   curl -s http://10.88.0.10 | head -3
   ```

   `grep` shows `PublishPort=8080:80` and `IP=10.88.0.10`, `podman inspect` prints `10.88.0.10` (an address in Podman's default network, `10.88.0.0/16`), and `curl` prints the start of your page.

   (With a rootless container, Podman's helper listens on host port 8080 itself, so `tcp dport 80 redirect to :8080` would be the rule instead.)

## Write the rules file

1. Write `/etc/nftables.conf`. Each table is declared, deleted and defined again, so loading the file twice gives the same result:

   ```bash
   cat > /etc/nftables.conf <<'EOF'
   #!/usr/sbin/nft -f
   # LFCS lab rules for node2. Replaces only these two tables.

   table inet filter
   delete table inet filter
   table inet filter {
       chain input {
           type filter hook input priority 0; policy drop;
           ct state established,related accept
           ct state invalid drop
           iif "lo" accept
           meta l4proto { icmp, ipv6-icmp } accept
           udp dport { 68, 546 } accept comment "DHCP replies"
           tcp dport { 22, 2222 } accept comment "SSH, never remove"
           tcp dport 8080 counter accept comment "web container"
       }
   }

   table inet nat
   delete table inet nat
   table inet nat {
       chain prerouting {
           type nat hook prerouting priority dstnat; policy accept;
           tcp dport 80 counter dnat ip to 10.88.0.10:80 comment "to the web container"
       }
   }
   EOF
   ```

   Read it from the top: replies to connections node2 started are accepted, then loopback, ICMP and ICMPv6 (IPv6 needs it for neighbour discovery on the fd00:99:: addresses), DHCP replies (node2 gets its main address from DHCP), both SSH ports and port 8080. Everything else meets `policy drop`.

   The `nat` table sends port 80 to the container at `10.88.0.10:80`, DNAT to another host as the lesson describes. After DNAT the packet is no longer for node2 itself, so it is routed to the container through the forward hook, not the input hook. Your file has no forward chain, so forwarding is left to Podman's own rules and the forward policy, which is accept on Ubuntu; Podman also turned on IPv4 forwarding when it created its network. The same is true of port 8080: Podman's DNAT sends it to the container before your input chain sees it. The 8080 rule is still worth keeping, for a rootless container or a service on the host itself.

2. Check the syntax without loading anything:

   ```bash
   nft -c -f /etc/nftables.conf && echo syntax ok
   ```

   It prints `syntax ok`.

## Load it safely, then enable the service

1. Schedule an automatic undo in five minutes. If you lose access, the undo removes your two tables and SSH works again:

   ```bash
   systemd-run --on-active=5min --unit=nft-undo /bin/sh -c 'nft delete table inet filter; nft delete table inet nat'
   ```

   It prints `Running timer as unit: nft-undo.timer`.

2. Load the rules:

   ```bash
   nft -f /etc/nftables.conf
   nft list ruleset | grep -E '^table|policy'
   ```

   You see `table inet filter` and `table inet nat` among the tables, and `policy drop` on the input chain.

3. Test new SSH connections while your shell stays open. From your computer: `multipass exec node2 -- hostname`. From node1: `ssh node2 hostname` and `ssh lab2 hostname`. All three print node2's name.

4. Everything works, so cancel the undo and make the rules load at boot:

   ```bash
   systemctl stop nft-undo.timer
   systemctl enable nftables
   systemctl is-enabled nftables
   ```

   The last command prints `enabled`. The `nftables` service runs `nft -f /etc/nftables.conf` at boot. After a later edit, load the file again with `nft -f /etc/nftables.conf` (or `systemctl reload nftables`), not `systemctl restart nftables`: Ubuntu's unit runs `nft flush ruleset` when it stops, which would also remove Podman's rules. If you could not connect in step 3, wait five minutes, let the undo run, then fix the file.

## Test from node1

1. Open a shell on node1 (`multipass shell node1`) and request port 80 on node2:

   ```bash
   curl -s http://node2 | head -3
   ```

   It prints the start of the container's page, the same as on port 8080. Test this from node1, not on node2: a `curl` on node2 itself goes through the output hook and never meets the prerouting rule.

2. Try a port that is not allowed:

   ```bash
   nc -zv -w 3 node2 9000
   ```

   After three seconds it fails with `timed out`. The packet was dropped, so nothing answered at all.

3. Back on node2, see the counter on the port 80 rule grow with each request: `nft list chain inet nat prerouting`.

4. Reboot node2 to prove persistence. From your computer:

   ```bash
   multipass restart node2
   ```

**Check your work**

- On node2 after the reboot, `sudo nft list ruleset` shows both `table inet filter` and `table inet nat`.
- From node1, `curl -s http://node2` returns the container's page. Right after the reboot, give the container 30 seconds to start before you test.
- From node1, `nc -zv -w 3 node2 9000` fails.
- `ssh node2 hostname` and `ssh lab2 hostname` from node1 still work.

**Clean up**

Leave the rules: they keep SSH open, and the load balancer lab and the final mock exam build on them. If you want them gone, run on node2 as root:

```bash
nft flush ruleset
systemctl disable nftables
```

`nft flush ruleset` also removes Podman's own rules, so restart the container's unit (or reboot node2) afterwards to let Podman put them back. On a RHEL-family server the same file lives in `/etc/sysconfig/nftables.conf`, or you would use firewalld with `--permanent` rules instead.
