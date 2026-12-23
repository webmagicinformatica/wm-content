# Lab: Add a second address and IPv6 to node2 with Netplan

**Goal**

Give node2 an extra IPv4 address, `10.99.0.2/24`, and an IPv6 address, `fd00:99::2/64`, in a new Netplan file, without touching its existing DHCP address. Give node1 the matching `10.99.0.1/24` and `fd00:99::1/64`, then prove both addresses work and survive a reboot.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes.
- **Cost:** free. `10.99.0.0/24` and `fd00:99::/64` are private ranges that exist only inside your lab network.

**Before you start**

- Multipass has no console, so you must not lose your SSH or shell connection. You will only **add** addresses: the DHCP address that Multipass uses stays as it is. You will also use `netplan try`, which rolls a change back unless you confirm it.
- Open two terminals on your computer: one with `multipass shell node2`, one with `multipass shell node1`.

## Read node2's current settings

1. On node2, find the interface name and its address:

   ```bash
   ip -br a
   ```

   You see `lo` and one more interface, such as `ens3` or `enp0s1`, with a `192.168.x.x/24` (or similar) address. Note the name.

2. Read the file cloud-init wrote:

   ```bash
   sudo cat /etc/netplan/50-cloud-init.yaml
   ```

   Under `ethernets:` there is one key with `dhcp4: true` below it. That key is the Netplan name of the interface. It is usually the interface name itself; if the file uses `match:` and a different key, use that key in the next step. Don't edit this file.

## Add the new addresses on node2

1. Create a new file. Replace `ens3` with the key you noted:

   ```bash
   sudo tee /etc/netplan/60-lab.yaml <<'EOF'
   network:
     version: 2
     ethernets:
       ens3:
         addresses:
           - 10.99.0.2/24
           - "fd00:99::2/64"
   EOF
   ```

   Because the key matches the one in `50-cloud-init.yaml`, Netplan merges the two files: your `addresses` list is added to the interface, and `dhcp4: true` stays.

2. Make the file readable by root only, then check it:

   ```bash
   sudo chmod 600 /etc/netplan/60-lab.yaml
   sudo netplan generate
   ```

   `netplan generate` prints nothing when the YAML is valid, and no warning about permissions. If it reports an error, read the line and column it names; YAML indentation must use spaces.

3. Try it:

   ```bash
   sudo netplan try
   ```

   Netplan applies the change and counts down from 120 seconds. Your shell stays responsive. Press **Enter** to accept it. If you lost the connection, you would simply wait, and the old settings would come back.

4. Apply it for good and check:

   ```bash
   sudo netplan apply
   ip -br a
   ```

   The interface line now shows the DHCP address, `10.99.0.2/24` and `fd00:99::2/64`, plus a `fe80::` link-local address. The IPv6 address may show as `tentative` for a second or two while the system checks that no other machine uses it.

## Do the same on node1

In the node1 terminal, repeat the steps above with node1's interface key and these addresses:

```bash
sudo tee /etc/netplan/60-lab.yaml <<'EOF'
network:
  version: 2
  ethernets:
    ens3:
      addresses:
        - 10.99.0.1/24
        - "fd00:99::1/64"
EOF
sudo chmod 600 /etc/netplan/60-lab.yaml
sudo netplan generate
sudo netplan try
```

Press **Enter** to accept, then run `sudo netplan apply` and `ip -br a`. node1 now shows `10.99.0.1/24` and `fd00:99::1/64`.

## Test from node2

1. In the node2 terminal:

   ```bash
   ping -c1 10.99.0.1
   ping -6 -c1 fd00:99::1
   ```

   Each prints `1 packets transmitted, 1 received, 0% packet loss`. Both nodes sit on the same Multipass network, so the new addresses reach each other directly.

2. Look at the routes the addresses created:

   ```bash
   ip route | grep 10.99
   ip -6 route | grep fd00
   ```

   You see `10.99.0.0/24 dev ens3 proto kernel scope link src 10.99.0.2` and `fd00:99::/64 dev ens3 proto kernel ...`: connected routes, added automatically.

## Reboot and check again

1. Reboot node2 from inside it:

   ```bash
   sudo reboot
   ```

2. After about a minute, reconnect with `multipass shell node2` and check:

   ```bash
   ip -br a
   ping -c1 10.99.0.1
   ping -6 -c1 fd00:99::1
   ```

   The addresses are still there, and both pings succeed. If you also want to prove node1's file, reboot node1 the same way.

**Check your work**

After the reboot, on node2:

- `ip -br a` shows `10.99.0.2/24` and `fd00:99::2/64` on the interface, next to the DHCP address.
- `ping -c1 10.99.0.1` and `ping -6 -c1 fd00:99::1` both succeed.

**Clean up**

Keep the addresses and both `/etc/netplan/60-lab.yaml` files: the routing and bonding labs use them. Type `exit` to leave each node. If you stop for the day, run `multipass stop node1 node2` on your computer.
