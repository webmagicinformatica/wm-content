# Bridges and bonds: join and combine network interfaces

A server has two network cables, and a task says: "If one link fails, the server must stay reachable on 10.50.0.10." Another says: "Virtual machines on this host must sit on the same network as the host." The first is a **bond**, the second a **bridge**. Both are virtual interfaces built from real ones, and both are set up the same way you set an address: in Netplan on Ubuntu, with `nmcli` on the RHEL family.

## Two different jobs

- A **bridge** is a software switch. You attach interfaces to it as ports, and frames pass between them. Virtual machines and containers plug their virtual interfaces into a bridge, so they appear on the host's network. The IP address goes on the bridge, not on the ports.
- A **bond** combines several links into one logical interface, for failover, more bandwidth, or both. The other side sees one interface with one MAC address. The IP address goes on the bond.

## Bond modes

| Mode | Number | What it does | What the switch needs |
|---|---|---|---|
| `balance-rr` | 0 | Sends packets on each link in turn | Ports grouped as a static link aggregation |
| `active-backup` | 1 | One link carries traffic; another takes over if it fails | Nothing special |
| `802.3ad` | 4 | LACP: links negotiated with the switch and used together | LACP configured on the switch ports |

There are other modes (`balance-xor`, `broadcast`, `balance-tlb`, `balance-alb`), but these three are the ones to know. If a task does not mention the switch, `active-backup` is the safe choice because it works with any switch.

**MII monitoring** checks each link's carrier at an interval in milliseconds (`miimon=100`). With monitoring off, the bond does not notice a dead link, so always set it.

## Netplan

Netplan has `bonds:` and `bridges:` sections next to `ethernets:`. The member interfaces are listed under `ethernets:` with no addresses of their own.

```yaml
network:
  version: 2
  ethernets:
    eth1: {}
    eth2: {}
  bonds:
    bond0:
      interfaces: [eth1, eth2]
      addresses: [10.50.0.10/24]
      parameters:
        mode: active-backup
        primary: eth1
        mii-monitor-interval: 100
```

A bridge looks the same, with its own parameters:

```yaml
  bridges:
    br0:
      interfaces: [eth1]
      dhcp4: true
      parameters:
        stp: false
```

Save the file in `/etc/netplan/` with mode 600, then run `sudo netplan try`. If the change cuts your connection, it rolls back by itself after the timeout. Press Enter to keep it, or run `sudo netplan apply` afterwards.

## nmcli on the RHEL family

NetworkManager builds a bond from a bond connection plus one connection per member port:

```bash
sudo nmcli con add type bond con-name bond0 ifname bond0 bond.options "mode=active-backup,miimon=100"
sudo nmcli con add type ethernet slave-type bond con-name bond0-p1 ifname eth1 master bond0
sudo nmcli con add type ethernet slave-type bond con-name bond0-p2 ifname eth2 master bond0
sudo nmcli con mod bond0 ipv4.method manual ipv4.addresses 10.50.0.10/24
sudo nmcli con up bond0
```

A bridge is the same pattern with `type bridge` and `slave-type bridge`. Older guides use `type bond-slave` and `type bridge-slave` for the ports, and newer NetworkManager versions call the same ideas "controller" and "port". Check `man nmcli-examples` on the system in front of you for the exact spelling it accepts. NetworkManager saves the connections, so they come back after a reboot.

## Checking the state

```bash
cat /proc/net/bonding/bond0     # mode, active link, MII status of each member
ip -d link show bond0           # -d shows the bond mode and options
ip -br link show master br0     # the ports of a bridge
bridge link                     # every bridge port and its state
```

In `/proc/net/bonding/bond0`, look for `Bonding Mode: fault-tolerance (active-backup)`, the `Currently Active Slave` line and `MII Status: up` for each member.

## Worked example: practise with dummy interfaces

A lab server often has only one network interface, and that one carries your SSH session, so never put it into a bond or bridge just to practise. Use **dummy** interfaces instead. They are virtual interfaces that exist only in the kernel, and these runtime commands disappear at the next reboot:

```bash
sudo modprobe dummy
sudo ip link add d1 type dummy
sudo ip link add d2 type dummy
sudo ip link add bond0 type bond mode active-backup miimon 100
sudo ip link set d1 down
sudo ip link set d2 down
sudo ip link set d1 master bond0
sudo ip link set d2 master bond0
sudo ip link set bond0 up
cat /proc/net/bonding/bond0
```

The output shows both members and which one is active. Take the active one down with `sudo ip link set d1 down`, and read the file again: the `Currently Active Slave` line now names `d2`. That is failover.

The same works for a bridge: `sudo ip link add br0 type bridge`, then `sudo ip link set d1 master br0`, and `bridge link` lists `d1` as a port of `br0`.

## Try it

1. Run the dummy bond commands above and read `/proc/net/bonding/bond0`.
2. Take the active member down and confirm the other one takes over.
3. Run `ip -d link show bond0` and find the mode in the output.
4. Clean up: `sudo ip link del bond0`, `sudo ip link del d1` and `sudo ip link del d2`.

## Exam tips

- Read which mode the task asks for, and check it in `/proc/net/bonding/bond0` before moving on.
- Make it persistent: a bond made with `ip link` is gone after a reboot. Use Netplan or `nmcli`.
- Put the address on the bond or bridge, never on its member ports.
- Use `netplan try`, and never move the interface carrying your SSH session without a way back.
- Netplan's syntax is in `man netplan` and its examples in `/usr/share/doc/netplan*`; NetworkManager's are in `man nmcli-examples`.

## Key terms

- **Bridge**: a software switch that joins interfaces at layer 2.
- **Bond**: one logical interface made from several links.
- **active-backup**: a bond mode with one active link and the others on standby.
- **802.3ad (LACP)**: a bond mode negotiated with the switch, using all links together.
- **MII monitoring**: periodic carrier checks that let a bond notice a failed link.
- **Dummy interface**: a kernel-only virtual interface, useful for practice.
