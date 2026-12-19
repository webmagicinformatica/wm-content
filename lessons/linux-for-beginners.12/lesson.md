# Linux networking: IP addresses, routes, ports and DNS settings

A web page on your server will not load from your laptop. Before you change anything, you need four facts about the server: which address it has, where it sends traffic that leaves its own network, which programs are listening for connections, and which DNS server it asks to turn names into addresses. Linux shows each of these with one short command.

Think of an **IP address** as a building's street address and a **port** as the flat number inside it. The address gets a visitor to the right building; the port gets them to the right door.

## Interfaces and addresses: `ip a`

`ip a` is short for `ip addr`. It lists every network **interface** (a network connection, real or virtual) and the addresses on it. Here is a shortened example:

```text
1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000
    inet 127.0.0.1/8 scope host lo
    inet6 ::1/128 scope host noprefixroute
2: ens3: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default qlen 1000
    link/ether 52:54:00:3a:7c:01 brd ff:ff:ff:ff:ff:ff
    inet 192.168.64.5/24 metric 100 brd 192.168.64.255 scope global dynamic ens3
    inet6 fe80::5054:ff:fe3a:7c01/64 scope link
```

- `lo` is the **loopback** interface. Its address, `127.0.0.1`, always means "this machine". Traffic to it never leaves the server.
- `ens3` is the real network card here. The name depends on the hardware: you may see `eth0`, `ens3`, `enp0s1` or similar.
- `state UP` means the interface is working.
- `inet` lines are **IPv4** addresses. `192.168.64.5/24` is the address, and `/24` is the size of the local network: every address starting `192.168.64.` is on the same network.
- `inet6` lines are **IPv6** addresses. An address starting `fe80::` is link-local: it only works on the local network.
- `dynamic` means the address came from DHCP, a service that hands out addresses automatically. It can change after a restart.

`ip -br a` prints the same information as one line per interface, which is easier to scan.

## Routes and the default gateway: `ip r`

`ip r` (`ip route`) shows where the server sends traffic.

```text
default via 192.168.64.1 dev ens3 proto dhcp src 192.168.64.5 metric 100
192.168.64.0/24 dev ens3 proto kernel scope link src 192.168.64.5 metric 100
```

The second line says: addresses in `192.168.64.0/24` are on the local network, so send to them directly through `ens3`. The first line is the **default route**: everything else goes to `192.168.64.1`, the **default gateway**, usually a router. If the default route is missing, the server can talk to its neighbours but not to the internet.

## Listening ports: `ss -tlnp`

A **listening** program waits for connections on a port. `ss` shows sockets, the connection points programs use. The options mean: `-t` TCP only, `-l` listening sockets only, `-n` show numbers instead of names, and `-p` show the process. Run it with `sudo`, or you will not see the names of programs that other users own.

```text
$ sudo ss -tlnp
State   Recv-Q  Send-Q  Local Address:Port  Peer Address:Port  Process
LISTEN  0       4096    127.0.0.53%lo:53         0.0.0.0:*      users:(("systemd-resolve",pid=512,fd=15))
LISTEN  0       511           0.0.0.0:80         0.0.0.0:*      users:(("nginx",pid=1203,fd=5),("nginx",pid=1202,fd=5))
LISTEN  0       4096          0.0.0.0:22         0.0.0.0:*      users:(("sshd",pid=1350,fd=3),("systemd",pid=1,fd=104))
LISTEN  0       5           127.0.0.1:8000       0.0.0.0:*      users:(("python3",pid=2210,fd=3))
LISTEN  0       511              [::]:80            [::]:*      users:(("nginx",pid=1203,fd=6),("nginx",pid=1202,fd=6))
```

Read the **Local Address** column carefully:

- `0.0.0.0:80` means nginx listens on port 80 on **every** IPv4 address, so other machines can reach it. `[::]:80` is the same for IPv6.
- `127.0.0.1:8000` means this Python program listens **only on loopback**. It works from the server itself, but no other machine can connect, whatever the firewall says. This is the most common reason "it works on the server but not from my laptop". The fix is in the program's own settings: make it listen on `0.0.0.0` or on the server's address.
- On recent Ubuntu, `systemd` itself may appear next to `sshd` on port 22, because systemd opens the SSH port and starts the SSH service when someone connects.

## How names are looked up

When a program needs the address for a name, Linux checks the sources listed on the `hosts:` line of `/etc/nsswitch.conf`. On a server that is usually the file `/etc/hosts` first, then DNS.

- **`/etc/hosts`** is a plain list of addresses and names. An entry here wins over DNS, which is useful for testing and easy to forget.
- **DNS settings**: on Ubuntu, a service called systemd-resolved handles DNS. `/etc/resolv.conf` points to a local stub resolver at `127.0.0.53`, which forwards questions to the real DNS servers. To see those real servers, run `resolvectl status` and look for the `DNS Servers` line under your interface.
- **`getent hosts example.com`** asks the system exactly the way programs do, checking `/etc/hosts` and then DNS, and prints the address it gets.

## The host name

`hostnamectl` shows the machine's name, the operating system and the kernel. `sudo hostnamectl set-hostname web01` changes the name. The short command `hostname` prints just the name.

## Where network settings live

**Ubuntu uses netplan.** You describe the network in YAML files in `/etc/netplan/` (a cloud server usually has `50-cloud-init.yaml`, which asks DHCP for an address). Netplan turns these files into settings for the service that runs the network. After an edit, `sudo netplan try` applies the change and rolls it back after a timeout unless you confirm it, which protects you from cutting off your own connection. `sudo netplan apply` applies it straight away.

**The RHEL family (Rocky Linux, AlmaLinux, Fedora) uses NetworkManager.** You manage it with `nmcli`: `nmcli device status` lists interfaces and whether they are connected, and `nmcli connection show` lists the saved connection profiles. On current versions those profiles are stored as files in `/etc/NetworkManager/system-connections/`. Change them with `nmcli connection modify` rather than by hand.

## Worked example

Someone reports that a small Ubuntu web server cannot be reached. You log in and collect the facts:

```bash
ip -br a
ip r
sudo ss -tlnp
resolvectl status
getent hosts example.com
```

`ip -br a` shows `ens3 UP 192.168.64.5/24`, so the server has an address. `ip r` shows `default via 192.168.64.1`, so it has a gateway. `sudo ss -tlnp` shows nginx on `0.0.0.0:80`, so the web server is listening for everyone. `resolvectl status` names the DNS server, and `getent hosts example.com` returns an address, so name lookups work. With all four facts correct on the server, the next place to look is outside it.

## Try it

You need a Linux machine with a terminal. A Linux server or virtual machine is best.

1. Run `ip -br a` and write down your main interface and its IPv4 address.
2. Run `ip r` and find the address after `default via`.
3. Run `sudo ss -tlnp` and list each port and the program behind it. Note which ones use `127.0.0.1`.
4. Start a test listener that only accepts local connections:

   ```bash
   python3 -m http.server 8000 --bind 127.0.0.1 &
   sudo ss -tlnp | grep 8000
   ```

   You should see `127.0.0.1:8000` and `python3`.
5. Run `getent hosts localhost`, then `resolvectl status` if your system uses systemd-resolved.
6. Clean up: stop the listener with `kill %1`.

## Common mistakes

- Reading `127.0.0.1` in `ss` output as "listening everywhere". It means local connections only.
- Forgetting `sudo` with `ss -p`, then wondering why the Process column is empty.
- Trusting `cat /etc/resolv.conf` on Ubuntu to show the DNS server. It shows the local stub `127.0.0.53`; use `resolvectl status`.
- Leaving an old entry in `/etc/hosts`, so a name keeps going to the wrong address.
- Editing a netplan file over SSH and using `netplan apply` without testing. Use `netplan try`.

## Key terms

- **Interface**: a network connection on a machine, such as `lo` or `ens3`.
- **Loopback**: the interface and address (`127.0.0.1`) that always mean "this machine".
- **Default gateway**: the router that receives all traffic for other networks.
- **Port**: a number that picks one program on a machine, such as 22 for SSH or 80 for HTTP.
- **Listening socket**: a program waiting for connections on an address and port.
- **Stub resolver**: a local DNS helper (`127.0.0.53` on Ubuntu) that forwards questions to real DNS servers.
