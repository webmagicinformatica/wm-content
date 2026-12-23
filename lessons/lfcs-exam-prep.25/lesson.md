# Packet filtering, port redirection and NAT with nftables

A task says: "On node2, accept only SSH, ping and TCP port 8080. Requests to port 80 must reach the service on 8080. The rules must survive a reboot." You could do parts of this with ufw or firewalld, but underneath both of them is the same engine, nftables, and the exam expects you to read and write its rules directly.

## nftables is the common layer

nftables is the packet filter in the current Linux kernel, driven by one command, `nft`.

- **firewalld** on the RHEL family uses nftables as its backend.
- **ufw** on Ubuntu calls `iptables`, and on current releases `iptables` is the `iptables-nft` variant, which writes nftables rules. `iptables -V` shows `(nf_tables)`.
- Container engines add their own tables too.

So `sudo nft list ruleset` shows everything that filters packets on the machine, whichever tool wrote it.

## Tables, chains and rules

Think of chains as checkpoints on a road. Each rule is a guard's instruction, read from the top until one matches.

- A **table** is a container with a family: `ip` (IPv4), `ip6`, `inet` (both IPv4 and IPv6), and a few others. Use `inet` unless you need one family only.
- A **base chain** is attached to a **hook**, a point on the packet's path. It has a type (`filter` or `nat`), a priority (lower runs first) and a **policy**, the verdict when no rule matches.
- A **rule** has matches and a verdict: `tcp dport 22 accept`. Add `counter` to count the packets it matched.

The hooks a packet passes:

| Packet | Path |
|---|---|
| Arriving for this host | prerouting, then input |
| Passing through (routed) | prerouting, forward, postrouting |
| Sent by this host | output, then postrouting |

Every base chain on a hook sees the packet. An `accept` in one table does not stop a `drop` in another table's chain on the same hook, so two firewall tools fighting over one host is a real problem. Run one manager, not two.

## A filter that allows only what you need

```text
table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;
        ct state established,related accept
        ct state invalid drop
        iif "lo" accept
        meta l4proto { icmp, ipv6-icmp } accept
        tcp dport { 22, 8080 } counter accept
    }
}
```

Read it from the top. Replies to connections the host started are accepted first, by connection tracking (`ct state`). Loopback traffic is always allowed. ICMP and ICMPv6 stay open: IPv6 needs ICMPv6 for neighbour discovery, so blocking it breaks IPv6. Then the open ports. Everything else hits the `drop` policy.

Useful commands at runtime:

```bash
sudo nft list ruleset
sudo nft add rule inet filter input tcp dport 9090 accept
sudo nft -a list chain inet filter input      # -a shows rule handles
sudo nft delete rule inet filter input handle 7
```

Runtime changes are lost at reboot unless you also put them in the rules file.

## Port redirection and DNAT

Destination NAT happens in a `nat` chain on the **prerouting** hook, before the routing decision:

```text
table inet nat {
    chain prerouting {
        type nat hook prerouting priority dstnat; policy accept;
        tcp dport 80 redirect to :8080
    }
}
```

- **redirect** keeps the packet on this host and changes the port: port 80 becomes 8080.
- **dnat** sends it to another address: `tcp dport 80 dnat ip to 10.99.0.1:8080`. The host then routes the packet, so it needs IP forwarding on and the forward hook must allow it.

Two details catch people. First, the input chain sees the packet after the translation, so the filter must allow 8080, not 80. Second, prerouting only sees packets that arrive from the network. A `curl` on the same host goes through the output hook instead, so test a redirect from another machine.

## Masquerade: NAT for a private network

When a host routes a private network to the outside, **masquerade** rewrites the source address to the host's own address on the way out:

```text
table inet nat {
    chain postrouting {
        type nat hook postrouting priority srcnat; policy accept;
        ip saddr 10.99.0.0/24 oifname "eth0" masquerade
    }
}
```

This only matters when the host forwards packets, so `net.ipv4.ip_forward` must be 1, set persistently in `/etc/sysctl.d/`. Without it, nothing is routed and there is nothing to masquerade.

## Making rules persistent

| Tool | Rules file | Service |
|---|---|---|
| nftables on Ubuntu | `/etc/nftables.conf` | `systemctl enable --now nftables` |
| nftables on RHEL family | `/etc/sysconfig/nftables.conf` (it can include files from `/etc/nftables/`) | `systemctl enable --now nftables` |
| firewalld | its own zone files | `firewall-cmd --permanent ...`, then `--reload` |
| ufw | `/etc/ufw/before.rules` for NAT | `ufw reload` |

The sample `/etc/nftables.conf` on Ubuntu starts with `flush ruleset`, which removes every table, including the ones a container engine created. On such a host, write a `table inet filter` line and a `delete table inet filter` line before your table definition: the file then replaces only your own table.

Check a file before loading it with `sudo nft -c -f /etc/nftables.conf`, then load it with `sudo nft -f /etc/nftables.conf`.

The firewalld equivalents:

```bash
sudo firewall-cmd --permanent --add-forward-port=port=80:proto=tcp:toport=8080
sudo firewall-cmd --permanent --add-masquerade
sudo firewall-cmd --reload
```

With ufw, NAT rules go in a `*nat` section at the top of `/etc/ufw/before.rules`, in iptables syntax, ending with `COMMIT`.

## Worked example

On node2, the whole task is one file. Put the filter table and the `prerouting` chain from above into `/etc/nftables.conf`, add port 2222 if SSH also listens there, then:

```bash
sudo nft -c -f /etc/nftables.conf
sudo nft -f /etc/nftables.conf
sudo systemctl enable nftables
sudo nft list ruleset
```

From node1, `curl http://node2` now reaches the service on 8080, and a connection to any other port times out. One exception: if the service on 8080 is a rootful container that Podman publishes with its own DNAT rule, a redirect to 8080 never reaches it, because a connection gets only one destination NAT. Then send port 80 straight to the container's address with `dnat`, as the lab does.

## Try it

1. On a test server, keep one SSH session open and run `sudo nft list ruleset` to see what is already there.
2. Write the filter table above into a file, check it with `nft -c -f`, and load it.
3. From another machine, connect to an allowed port and to a blocked one. Watch the counter grow with `sudo nft list ruleset`.
4. Clean up: `sudo nft delete table inet filter`.

## Exam tips

- Never block your own access: allow established traffic and SSH before setting `policy drop`, and never block the ports the exam tells you to keep open.
- A rule added with `nft add` is gone after a reboot. Put it in the rules file and enable the `nftables` service, or use `--permanent` with firewalld.
- Redirect stays on the host; DNAT goes to another host and needs forwarding. Masquerade needs `ip_forward` set to 1.
- Test a redirect from another machine, not with a local `curl`.
- The syntax and examples are in `man nft`, and the distribution's sample file is a good starting point.

## Key terms

- **Hook**: a point on the packet's path where a base chain runs (prerouting, input, forward, output, postrouting).
- **Policy**: what a base chain does with a packet no rule matched.
- **Connection tracking**: the kernel's record of connections, used by `ct state`.
- **Redirect**: destination NAT to a port on this host.
- **DNAT**: destination NAT to another address.
- **Masquerade**: source NAT to the address of the outgoing interface.
