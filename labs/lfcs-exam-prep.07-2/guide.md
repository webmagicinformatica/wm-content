# Lab: Hostname, names, time and a static route

**Goal**

Give node2 the full hostname `node2.lab.example`, add the lab names to `/etc/hosts`, set the time zone to Asia/Kolkata with chrony using `time.cloudflare.com`, and give node1 a persistent route to `10.98.0.0/24` through node2. Every change must survive a reboot.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes.
- **Cost:** free. node2 needs outbound internet access for NTP (UDP port 123), which Multipass gives by default.

**Before you start**

- Continue with the addresses from the previous lab: node1 has `10.99.0.1/24` and node2 has `10.99.0.2/24`, both in `/etc/netplan/60-lab.yaml`. Check with `ip -br a` on each node.
- Open two terminals on your computer: `multipass shell node2` and `multipass shell node1`.

## Hostname and names on node2

1. Set the hostname, then check it:

   ```bash
   sudo hostnamectl set-hostname node2.lab.example
   hostnamectl
   ```

   `Static hostname: node2.lab.example`. Your prompt still shows the old name until you log in again; that is normal.

2. Stop cloud-init from setting the hostname back at boot:

   ```bash
   echo 'preserve_hostname: true' | sudo tee /etc/cloud/cloud.cfg.d/99-lab-hostname.cfg
   ```

3. Add the lab names to `/etc/hosts`:

   ```bash
   echo '10.99.0.1  node1.lab.example' | sudo tee -a /etc/hosts
   echo '10.99.0.2  node2.lab.example' | sudo tee -a /etc/hosts
   ```

   Keep the `node1` and `node2` lines from the first lab as they are: ssh between the nodes uses them. If the top of `/etc/hosts` has a comment saying cloud-init manages the file (`manage_etc_hosts`), your lines would be lost at boot; follow that comment and add them to the template it names instead.

4. Test the names the way programs see them:

   ```bash
   getent hosts node1.lab.example
   getent hosts node2.lab.example
   ```

   Each prints its `10.99.0.x` address and the name. Add the same two lines to `/etc/hosts` on node1 if you want node1 to know them too.

## Time zone and chrony on node2

1. Set the time zone:

   ```bash
   sudo timedatectl set-timezone Asia/Kolkata
   timedatectl
   ```

   `Time zone: Asia/Kolkata (IST, +0530)`.

2. Install chrony. If it is already the time client, apt says so; if systemd-timesyncd was the client, apt replaces it, because only one client should run:

   ```bash
   sudo apt install -y chrony
   ```

3. Add the server and restart the service:

   ```bash
   echo 'server time.cloudflare.com iburst prefer' | sudo tee -a /etc/chrony/chrony.conf
   sudo systemctl restart chrony
   ```

   `iburst` makes the first synchronisation quick, and `prefer` asks chrony to choose this source when it is usable.

4. Wait about 30 seconds, then check:

   ```bash
   chronyc sources
   timedatectl
   ```

   `chronyc sources` lists `time.cloudflare.com`, usually with `^*` (the source in use). Other sources from Ubuntu's default configuration may be listed too; that is fine. `timedatectl` shows `System clock synchronized: yes` and `NTP service: active`. A `^?` means the server cannot be reached: check that `getent hosts time.cloudflare.com` returns addresses.

## A persistent route on node1

1. In the node1 terminal, test the route at runtime first:

   ```bash
   sudo ip route add 10.98.0.0/24 via 10.99.0.2
   ip route get 10.98.0.5
   sudo ip route del 10.98.0.0/24
   ```

   `ip route get` prints `10.98.0.5 via 10.99.0.2 dev ens3 src 10.99.0.1 ...` (your interface name may differ). Nothing needs to exist at `10.98.0.5`: the test only shows which way the kernel would send it.

2. Add the route to node1's Netplan file. Open it with `sudo nano /etc/netplan/60-lab.yaml` and add a `routes` list under the interface, at the same indentation as `addresses`:

   ```yaml
   network:
     version: 2
     ethernets:
       ens3:
         addresses:
           - 10.99.0.1/24
           - "fd00:99::1/64"
         routes:
           - to: 10.98.0.0/24
             via: 10.99.0.2
   ```

   Keep your own interface key in place of `ens3`. Save with **Ctrl+O**, **Enter**, then **Ctrl+X**.

3. Check, try and apply:

   ```bash
   sudo netplan generate
   sudo netplan try
   ```

   Press **Enter** to accept, then:

   ```bash
   sudo netplan apply
   ip route | grep 10.98
   ip route get 10.98.0.5
   ```

   `ip route` shows `10.98.0.0/24 via 10.99.0.2 dev ens3 proto static`, and `ip route get` uses `via 10.99.0.2`.

## Reboot both nodes

1. In each terminal, run `sudo reboot`. After about a minute, reconnect with `multipass shell node2` and `multipass shell node1`.
2. On node2: `hostnamectl`, `timedatectl` and `chronyc sources`.
3. On node1: `ip route | grep 10.98` and `ip route get 10.98.0.5`.

**Check your work**

After the reboot:

- On node2, `hostnamectl` shows `Static hostname: node2.lab.example`, and `chronyc sources` lists `time.cloudflare.com`.
- On node1, `ip route` shows `10.98.0.0/24 via 10.99.0.2`.

**Clean up**

Keep the hostname, the time settings and the route: later labs and the final mock exam build on this lab. If you rebuild the lab one day, remove the `routes` block from node1's `/etc/netplan/60-lab.yaml` and run `sudo netplan apply`. Type `exit` to leave each node, and `multipass stop node1 node2` if you are done for the day.
