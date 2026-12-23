# Configure IPv4 and IPv6 for good: Netplan and NetworkManager

A task says: give this server the address 192.168.64.50/24, a gateway, two DNS servers and an IPv6 address, and make sure it all survives a reboot. `ip addr add` does the first part in one line, and the reboot quietly undoes it. Persistent network settings live in configuration that the network service reads at boot: Netplan on Ubuntu, NetworkManager on the RHEL family.

## Runtime versus persistent

```bash
sudo ip addr add 192.168.64.50/24 dev ens3     # works now
sudo ip addr del 192.168.64.50/24 dev ens3     # remove it again
```

The `ip` command changes the kernel's live settings only. Nothing is written to disk, so after a reboot (or a restart of the network service) the address is gone. Use `ip` to test or to fix something right now, and the configuration files for anything that must last. In an exam, a task that asks for a persistent address is checked against the configuration, often after a reboot, so a runtime-only change scores nothing. The interface name differs between machines (`ens3`, `enp0s1`, `eth0`), so always check it first with `ip -br a`.

## Ubuntu: Netplan

Netplan reads YAML files in `/etc/netplan/` in name order and hands the result to the network back end (systemd-networkd on servers). A cloud server usually has `50-cloud-init.yaml`. A static setup looks like this:

```yaml
network:
  version: 2
  ethernets:
    ens3:
      dhcp4: false
      addresses:
        - 192.168.64.50/24
        - "2001:db8:10::50/64"
      routes:
        - to: default
          via: 192.168.64.1
        - to: default
          via: "2001:db8:10::1"
      nameservers:
        addresses: [192.168.64.1, "2001:db8:10::1"]
        search: [lab.example]
```

- Indent with spaces only. YAML treats indentation as structure.
- `routes` with `to: default` sets the default gateway (the older `gateway4` key is deprecated).
- Quoting IPv6 addresses keeps the colons from confusing YAML readers.
- If two files define the same interface, later files add to or override earlier ones: a value replaces the earlier value, and a list is appended to.
- Keep the file readable by root only: `sudo chmod 600 /etc/netplan/*.yaml`. Netplan warns when the permissions are too open.
- cloud-init writes `50-cloud-init.yaml`. To stop it rewriting the network settings, create `/etc/cloud/cloud.cfg.d/99-disable-network-config.cfg` with the line `network: {config: disabled}`.

Apply it safely:

```bash
sudo netplan generate        # syntax check, writes nothing live
sudo netplan try             # apply, then roll back after 120 seconds unless you press Enter
sudo netplan apply           # apply for real
```

`netplan try` is your safety net over SSH: if the new settings cut you off, you just wait, and the old settings come back.

## RHEL family: NetworkManager and nmcli

NetworkManager stores each **connection profile** as a file in `/etc/NetworkManager/system-connections/`. Change profiles with `nmcli`, not by editing those files.

```bash
nmcli con show                          # profile names and their devices
sudo nmcli con mod ens3 \
  ipv4.method manual \
  ipv4.addresses 192.168.64.50/24 \
  ipv4.gateway 192.168.64.1 \
  ipv4.dns "192.168.64.1 192.168.64.2" \
  ipv6.method manual \
  ipv6.addresses 2001:db8:10::50/64 \
  ipv6.gateway 2001:db8:10::1
sudo nmcli con up ens3                  # activate the changed profile
```

Replace `ens3` with the profile name from `nmcli con show` (it may differ from the device name). `con mod` saves the change in the profile; `con up` applies it. Use `+ipv4.addresses` to add an address instead of replacing the list. `nmtui` gives the same settings in a text menu if you prefer.

## IPv6 basics

- Every IPv6 interface has a **link-local** address in `fe80::/10` (in practice `fe80::` followed by the interface part, `/64`). It works only on the local link, so you must name the interface: `ping -6 fe80::1%ens3`.
- **Global** addresses are routable; `2001:db8::/32` is reserved for documentation, and `fd00::/8` is for private use.
- LANs use **/64** prefixes.
- An address can come from **SLAAC** (the host builds it from router advertisements), from DHCPv6, or from static configuration as above.
- `ping -6 ADDRESS` tests IPv6, and `ip -6 route` shows IPv6 routes.

## Verifying

```bash
ip -br a                 # every interface and address, one line each
ip route                 # IPv4 routes, including "default via"
ip -6 route              # IPv6 routes
resolvectl status        # Ubuntu: DNS servers per interface
nmcli dev show ens3      # RHEL family: addresses, gateway and DNS
```

## Keep your SSH session

Changing the address you are connected through can cut you off. Add the new address before you remove the old one, use `netplan try` on Ubuntu, and on a remote RHEL-family host make sure you have a console or a second way in before running `nmcli con up`.

## Worked example

On an Ubuntu node you add a second IPv4 address and an IPv6 address without touching DHCP:

```bash
sudo tee /etc/netplan/60-extra.yaml <<'EOF'
network:
  version: 2
  ethernets:
    ens3:
      addresses: [10.99.0.2/24, "fd00:99::2/64"]
EOF
sudo chmod 600 /etc/netplan/60-extra.yaml
sudo netplan try
ip -br a show ens3
```

`ip -br a` now shows the DHCP address, `10.99.0.2/24` and `fd00:99::2/64` on the same interface. Here `ens3` must be the same name used under `ethernets:` in `50-cloud-init.yaml`, so that the two files merge.

## Try it

1. Run `ip -br a` and note your interface.
2. Run `sudo ip addr add 10.123.0.1/24 dev IFACE` and check with `ip -br a`.
3. Remove it with `sudo ip addr del 10.123.0.1/24 dev IFACE`.
4. On Ubuntu, read your Netplan files with `sudo cat /etc/netplan/*.yaml` and run `sudo netplan get`.
5. On a RHEL-family VM, run `nmcli con show` and `nmcli -f ipv4 con show PROFILE`.
6. Clean up: nothing remains, because the test address was runtime only.

## Exam tips

- A task that says "persistent" is graded on the end state, which may be checked after a reboot. Use Netplan or `nmcli con mod`, not `ip addr add`.
- On Netplan, run `netplan try` (or at least `netplan generate`) before `netplan apply`, and fix file permissions to 600.
- With `nmcli`, remember `ipv4.method manual` and `nmcli con up`; without them the profile changes but the interface does not.
- Verify both families: `ip -br a`, `ip route`, `ip -6 route` and a `ping -6`.
- `man netplan` (or `/usr/share/doc/netplan*`) and `man nmcli-examples` are available in the exam.

## Key terms

- **Netplan**: Ubuntu's YAML network configuration, applied by a back end such as systemd-networkd.
- **Connection profile**: a saved set of NetworkManager settings for a device.
- **Link-local address**: an IPv6 address in `fe80::/10`, valid only on the local link.
- **SLAAC**: stateless address autoconfiguration, where a host builds its own IPv6 address.
