# Hostnames and name resolution: hostnamectl, /etc/hosts and systemd-resolved

You add `10.99.0.1 db1` to `/etc/hosts`, and `ping db1` works. Then a colleague runs `dig db1` and gets no answer at all. Nothing is broken: the two commands ask different sources. Knowing which tool asks what, and in which order, makes name problems quick to solve.

## The hostname

`hostnamectl` shows and sets the machine's name. The **static** hostname is stored in `/etc/hostname` and used at every boot.

```bash
hostnamectl                                   # Static hostname, OS, kernel...
sudo hostnamectl set-hostname node2.lab.example
cat /etc/hostname                             # node2.lab.example
hostname -s                                   # node2 (the short name)
```

The change is immediate and persistent. Your shell prompt shows the new name only after you log in again.

The machine should also be able to resolve its own name. Add it to `/etc/hosts` with the machine's address, full name first and short name after:

```text
10.99.0.2   node2.lab.example   node2
```

On cloud images, cloud-init may manage the hostname and `/etc/hosts`. If a change does not survive a reboot, look at the comment at the top of `/etc/hosts`, and for the hostname set `preserve_hostname: true` in a file under `/etc/cloud/cloud.cfg.d/`.

## The resolution order: nsswitch.conf

Programs do not talk to DNS directly. They call the C library, which reads the `hosts:` line of `/etc/nsswitch.conf` and asks each source in turn:

```bash
grep '^hosts' /etc/nsswitch.conf
# hosts: files dns
```

- `files` means `/etc/hosts`.
- `dns` means the DNS servers in `/etc/resolv.conf`.
- Other entries may appear, such as `myhostname` (the machine's own name) or `mdns4_minimal` (local network discovery). Your file may differ from the example; read it.

The first source that knows the name answers. Because `files` comes first, an entry in `/etc/hosts` wins over DNS, which is useful for lab machines and easy to forget when it goes stale.

## /etc/hosts for lab machines

```text
127.0.0.1    localhost
10.99.0.1    node1.lab.example   node1
10.99.0.2    node2.lab.example   node2
```

One line per address: the IP address, then the canonical name, then any aliases. No DNS server is needed, but every machine needs its own copy.

## DNS on Ubuntu: systemd-resolved

On Ubuntu, `/etc/resolv.conf` is a link to a file that names a local **stub resolver** at `127.0.0.53`. That is systemd-resolved, which forwards queries to the real DNS servers and caches the answers.

```bash
ls -l /etc/resolv.conf          # -> ../run/systemd/resolve/stub-resolv.conf
resolvectl status               # real DNS servers and search domains, per link
resolvectl dns ens3             # the DNS servers for one link
resolvectl query node1.lab.example
```

Do not edit `/etc/resolv.conf` by hand: it is generated. Set DNS servers per interface where they are kept:

- **Ubuntu**: `nameservers:` (with `addresses:` and `search:`) in the Netplan file, then `sudo netplan apply`.
- **RHEL family**: `sudo nmcli con mod PROFILE ipv4.dns "192.168.64.1" ipv4.dns-search lab.example`, then `sudo nmcli con up PROFILE`. NetworkManager writes `/etc/resolv.conf` itself; systemd-resolved is not used by default there.

`resolvectl dns ens3 192.168.64.1` also works, but only until the next restart of the network configuration.

## Search domains

A **search domain** lets people use short names. With `search: [lab.example]` in Netplan (or `ipv4.dns-search lab.example` in nmcli), a DNS lookup for the short name `node1` is also tried as `node1.lab.example`. `resolvectl status` lists the search domains for each link next to the DNS servers. Search domains only affect DNS lookups; `/etc/hosts` matches the names and aliases it lists, exactly as written, so give each host both its full name and its short alias there.

## Which file to change

When a name resolves wrongly, work through the sources in the order `nsswitch.conf` gives them. First read `/etc/hosts`, because it is checked first and is the most common cause in a lab. Then check which DNS servers the machine uses and whether they know the name. Only then look at the DNS records themselves. Changing several things at once makes it hard to tell which change fixed the problem.

## Testing: getent versus dig

| Tool | Asks | Use it to |
|---|---|---|
| `getent hosts NAME` | every source in `nsswitch.conf`, in order | see what programs will really get |
| `dig NAME`, `host NAME` | a DNS server only | test DNS records and servers |

```bash
getent hosts node1            # 10.99.0.1  node1.lab.example node1   (from /etc/hosts)
dig +short node1              # nothing: DNS has no such name
dig +short example.com        # an address, straight from DNS
dig @192.168.64.1 example.com # ask one particular server
```

`dig` comes from the `bind9-dnsutils` package on Ubuntu and `bind-utils` on the RHEL family. If `getent` and `dig` disagree, the answer is usually in `/etc/hosts`.

## Worked example

`ping app1` reaches an old server, but the DNS team says `app1` moved.

```bash
getent hosts app1             # 10.0.5.20 app1   (the old address)
dig +short app1.lab.example   # 10.0.7.31        (the new address)
grep app1 /etc/hosts          # 10.0.5.20 app1   (a stale entry)
```

`nsswitch.conf` puts `files` before `dns`, so the stale line wins. Remove it, and `getent hosts app1` returns the DNS answer.

## Try it

1. Run `hostnamectl` and `grep '^hosts' /etc/nsswitch.conf`.
2. Add `10.123.0.9 tryname` to `/etc/hosts` with `echo '10.123.0.9 tryname' | sudo tee -a /etc/hosts`.
3. Compare `getent hosts tryname` with `dig +short tryname`.
4. Run `resolvectl status` on Ubuntu, or `nmcli dev show` on the RHEL family, and find your DNS servers.
5. Clean up: remove the `tryname` line with `sudo sed -i '/tryname/d' /etc/hosts`.

## Exam tips

- Set the hostname with `hostnamectl set-hostname` and add it to `/etc/hosts`; check with `hostnamectl` and `getent hosts`.
- Make DNS changes in Netplan or `nmcli`, not in `/etc/resolv.conf`, or they will be overwritten.
- Test what programs see with `getent hosts`, and test DNS itself with `dig`.
- `man nsswitch.conf`, `man hosts` and `man resolvectl` describe the formats.

## Key terms

- **Static hostname**: the name stored in `/etc/hostname` and set at boot.
- **nsswitch.conf**: the file that sets which sources are asked for names, and in which order.
- **Stub resolver**: systemd-resolved's local listener at `127.0.0.53`.
- **Search domain**: a domain added to short names, so `node1` can resolve as `node1.lab.example`.
