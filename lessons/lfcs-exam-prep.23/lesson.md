# Static routes that survive a reboot

Your server reaches the internet through its default gateway, but a second office network, 10.20.0.0/16, sits behind a different router on the same LAN. Traffic for it goes to the default gateway and disappears. One static route fixes that: it tells the kernel "for this network, use that next hop". The exam checks that the route is there after a reboot, so you need the runtime command, the persistent configuration and the checks.

## Reading the routing table

```bash
ip route
# default via 192.168.64.1 dev ens3 proto dhcp src 192.168.64.5 metric 100
# 192.168.64.0/24 dev ens3 proto kernel scope link src 192.168.64.5 metric 100
```

- The **connected** route (`192.168.64.0/24 ... scope link`) is added automatically for the network the interface is on. Hosts on it are reached directly.
- The **default** route sends everything else to a gateway.
- `proto` says where the route came from (`kernel`, `dhcp`, `static`), and `metric` is a cost: when two routes for the same destination exist, the lower metric wins.

The kernel always picks the **most specific** matching route (the longest prefix) first, and only uses the metric to choose between routes of the same length. So a route for `10.20.0.0/16` beats the default route (`0.0.0.0/0`) for any address in `10.20.x.x`.

Ask the kernel directly which route a packet would take:

```bash
ip route get 10.20.0.5
# 10.20.0.5 via 192.168.64.1 dev ens3 src 192.168.64.5 uid 1000
```

`ip route get` is the fastest proof that a route works as intended: it shows the next hop, the interface and the source address the kernel would use.

## Adding a route at runtime

```bash
sudo ip route add 10.20.0.0/16 via 192.168.64.254 dev ens3
ip route get 10.20.0.5          # ... via 192.168.64.254 dev ens3 ...
sudo ip route del 10.20.0.0/16
```

The gateway (`via`) must be reachable directly, on a connected network; otherwise the kernel refuses the route. Like `ip addr add`, this lasts only until the next reboot or network restart.

## Choosing between runtime and persistent

Use the runtime command first whenever you are unsure of the gateway or the prefix. If the route is wrong, nothing has been saved, and `ip route del` or a reboot puts things back. Once `ip route get` shows the right next hop, delete the test route and write the persistent version, so you know the configuration, not a leftover runtime route, is what you are seeing. In the exam the grader looks at the end state, often after a reboot, so the configuration is what earns the marks.

## Persistent routes on Ubuntu: Netplan

Add a `routes` list under the interface in a Netplan file:

```yaml
network:
  version: 2
  ethernets:
    ens3:
      routes:
        - to: 10.20.0.0/16
          via: 192.168.64.254
          metric: 100
```

Then `sudo chmod 600` the file, run `sudo netplan try`, and `sudo netplan apply`. If the interface is already defined in another file (such as `50-cloud-init.yaml`), use the same name under `ethernets:`: Netplan merges the files and appends your route to the interface's settings. `metric` is optional.

## Persistent routes on the RHEL family: nmcli

```bash
sudo nmcli con mod ens3 +ipv4.routes "10.20.0.0/16 192.168.64.254"
sudo nmcli con up ens3
nmcli -g ipv4.routes con show ens3
```

The `+` adds a route to the profile's list (without it, the list is replaced). A metric can follow the gateway: `"10.20.0.0/16 192.168.64.254 100"`. Remove a route with `-ipv4.routes` and the same text. `nmcli con up` applies the profile, so do it from a console if this is the connection you are logged in through.

## IPv6 routes

IPv6 works the same way:

```bash
sudo ip -6 route add 2001:db8:20::/64 via 2001:db8:10::1
ip -6 route
```

In Netplan, the same `routes:` list takes IPv6 entries (`to: "2001:db8:20::/64"`, `via: "2001:db8:10::1"`). With nmcli, use `+ipv6.routes "2001:db8:20::/64 2001:db8:10::1"`. Test with `ip -6 route get ADDRESS` and `ping -6`.

## A Linux machine as the router

The gateway in a static route can itself be a Linux server with two networks. It forwards packets between them only when IP forwarding is on, a kernel parameter you set persistently in `/etc/sysctl.d/`:

```bash
echo 'net.ipv4.ip_forward = 1' | sudo tee /etc/sysctl.d/90-forward.conf
sudo sysctl --system
sysctl net.ipv4.ip_forward     # net.ipv4.ip_forward = 1
```

For IPv6 the parameter is `net.ipv6.conf.all.forwarding`. Remember the way back too: hosts on the far network need a route to your network, or replies never return.

## Worked example

node1 must reach 10.98.0.0/24 through node2, which has the address 10.99.0.2 on the same LAN as node1.

```bash
# on node1, runtime test first
sudo ip route add 10.98.0.0/24 via 10.99.0.2
ip route get 10.98.0.5          # 10.98.0.5 via 10.99.0.2 dev ens3 src 10.99.0.1 ...
sudo ip route del 10.98.0.0/24
```

Then add the route to node1's Netplan file under the interface, run `sudo netplan try` and `sudo netplan apply`, and check `ip route` again. After a reboot, `ip route` still shows `10.98.0.0/24 via 10.99.0.2`.

## Try it

1. Run `ip route` and find your default gateway and connected network.
2. Run `ip route get 1.1.1.1` and note the next hop.
3. Add a test route through your gateway: `sudo ip route add 10.123.0.0/24 via GATEWAY`.
4. Run `ip route get 10.123.0.7` and check it uses your route.
5. Clean up: `sudo ip route del 10.123.0.0/24`.

## Exam tips

- A "persistent" route belongs in Netplan or the NetworkManager profile. Verify with `ip route` and, if allowed, after a reboot.
- Use `ip route get` to prove which route a packet takes; it is faster than guessing from the table.
- In nmcli, remember the `+` in `+ipv4.routes`, or you replace existing routes.
- A router also needs `net.ipv4.ip_forward = 1` in `/etc/sysctl.d/`, and the far side needs a return route.
- `man ip-route` and `man nmcli-examples` show the syntax.

## Key terms

- **Static route**: a route you configure by hand, for one destination network through one next hop.
- **Next hop (gateway)**: the router a packet is sent to for that destination.
- **Longest prefix match**: the rule that the most specific matching route wins.
- **Metric**: a route's cost; lower wins among routes of the same length.
