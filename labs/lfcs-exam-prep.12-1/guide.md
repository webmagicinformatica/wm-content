# Lab: A timed mini mock exam across node1 and node2

**Goal**

Solve eight exam-style tasks in 45 minutes, each on the host it names, the way the LFCS exam works: connect, `sudo -i`, change, make it persistent, verify, `exit`. Then reboot both servers, run the check commands, and score yourself one point per task that is still correct. Aim for at least 6 of 8, and leave with a list of the tasks to revise.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** 45 minutes for the tasks, plus about 10 minutes for the reboot and the checks.
- **Cost:** free.

**Before you start**

The tasks build only on what earlier labs set up. Spend two minutes checking it before you start the timer. On node1:

```bash
sudo vgs vgdata                      # the volume group from the LVM lab
sudo exportfs -v | grep /srv/share   # the NFS export from the NFS lab
```

`vgs` should show `VFree` of at least 200 MiB. If a snapshot from the LVM lab is still there and uses the space, remove it with `sudo lvremove` first. `exportfs -v` should list `/srv/share`. On node2, `sudo nft list ruleset | grep 'policy drop'` should show the firewall from the nftables lab. If any of these is missing, redo that lab first.

Rules for the next 45 minutes:

- Work from node1 as your base system. For a node2 task, `ssh node2`, then `sudo -i`, and `exit` twice when you are done. For a node1 task, `sudo -i` in your node1 shell.
- Only man pages and `/usr/share/doc`. No web search, no notes, and do not look at the earlier labs.
- If a task takes more than about six minutes, write its number down, move on and come back later.
- Don't reboot until the timer ends.

## The tasks

Start a 45-minute timer now.

1. **Users (node2).** Create group `ops` with GID 4000 and user `carol` with UID 4001, a home directory, the shell `/bin/bash` and `ops` as a supplementary group. Carol's password must expire every 90 days. Members of `ops` may run any command with `sudo`.
2. **A service (node1).** Create `/srv/mock/index.html` containing the word `mock`. Create a systemd service named `mockweb` that runs `/usr/bin/python3 -m http.server 9090 --directory /srv/mock` as user `nobody`, restarts on failure and starts at boot.
3. **A cron job (node1).** Every 5 minutes, as root, append the output of `date` to `/var/log/mock-cron.log`. Use a file in `/etc/cron.d` named `mock-cron`.
4. **A static route (node2).** Traffic for `10.97.0.0/24` must go via `10.99.0.1`, persistently.
5. **A firewall rule (node2).** TCP port 5432 must be reachable only from `10.99.0.1`. Keep every rule that is already there.
6. **An LVM volume (node1).** In volume group `vgdata`, create a 200 MiB logical volume `lvmock` with an ext4 filesystem, mounted on `/mock` at boot.
7. **An NFS mount (node2).** Mount `node1:/srv/share` on `/mnt/mock-nfs` at every boot, using `/etc/fstab`.
8. **A certificate (node1).** Create a private key `/etc/ssl/mock/mock.key` (readable only by root) and a self-signed certificate `/etc/ssl/mock/mock.crt` for `mock.lab.example`, with that name as a subjectAltName, valid for 90 days.

When the timer ends, stop typing changes.

## Reboot both servers

Reboot node1 first so its NFS export is up when node2 starts. From your computer:

```bash
multipass restart node1
multipass restart node2
```

Wait until `multipass list` shows both as `Running`, then wait five more minutes so the cron job has had a chance to run. Open a shell on node1 with `multipass shell node1`.

## Check your work

Run each block and give yourself one point only if every check in it passes. Write the result down, for example `3: 1` or `5: 0`.

**Task 1, from node1:**

```bash
ssh node2 'getent group ops; id carol; getent passwd carol; sudo chage -l carol | grep Maximum; sudo -l -U carol'
```

`ops:x:4000:carol`, `uid=4001(carol)` with `4000(ops)` among the groups, a home of `/home/carol` and shell `/bin/bash`, `Maximum number of days between password change : 90`, and `(ALL) ALL` in the `sudo -l` output.

**Task 2, on node1:**

```bash
systemctl is-enabled mockweb; systemctl is-active mockweb
systemctl show -p User,Restart mockweb
curl -s http://localhost:9090/
```

`enabled`, `active`, `User=nobody`, `Restart=on-failure`, and curl prints `mock`.

**Task 3, on node1:**

```bash
cat /etc/cron.d/mock-cron
tail -3 /var/log/mock-cron.log
```

A line such as `*/5 * * * * root date >> /var/log/mock-cron.log`, and the log has entries from after the reboot.

**Task 4, from node1:**

```bash
ssh node2 'ip route get 10.97.0.5'
```

The output contains `via 10.99.0.1`.

**Task 5, on node1:**

```bash
nc -zv -w 3 10.99.0.2 5432
nc -zv -w 3 node2 5432
ssh node2 'sudo nft list ruleset | grep 5432'
```

The first connection comes from node1's address 10.99.0.1 and fails at once with `Connection refused`: the firewall let it through and no program listens on the port. The second comes from node1's main address and `timed out`: the firewall dropped it. The last command shows your rule.

**Task 6, on node1:**

```bash
sudo lvs vgdata/lvmock
findmnt /mock
grep -E 'lvmock|/mock' /etc/fstab
```

`lvmock` at 200.00m, `findmnt` shows `/mock` as `ext4`, and fstab mounts it by UUID.

**Task 7, from node1:**

```bash
ssh node2 'findmnt /mnt/mock-nfs; grep mock-nfs /etc/fstab'
```

`findmnt` shows `node1:/srv/share` with type `nfs4`, and the fstab line has `_netdev`.

**Task 8, on node1:**

```bash
sudo openssl x509 -in /etc/ssl/mock/mock.crt -noout -subject -enddate -ext subjectAltName
sudo stat -c '%a %U' /etc/ssl/mock/mock.key
```

`CN = mock.lab.example` (or `CN=mock.lab.example`), an end date about 90 days ahead, `DNS:mock.lab.example`, and `600 root`.

**Your score**

Add up the points. 6 or more of 8 is the goal, close to the exam's pass mark. Write every task that lost its point, or took you longer than six minutes, into a file on node1:

```bash
nano ~/revise.txt
```

That file is your revision list. For each entry, note why: syntax you didn't know, a missing persistence step, or the wrong host.

## Model answers

Read these after scoring, and redo any task you missed without looking.

1. On node2: `groupadd -g 4000 ops`, `useradd -m -s /bin/bash -u 4001 -G ops carol`, `chage -M 90 carol`, and `echo '%ops ALL=(ALL) ALL' > /etc/sudoers.d/ops`, then `chmod 440 /etc/sudoers.d/ops` and `visudo -c`.
2. On node1: `mkdir -p /srv/mock && echo mock > /srv/mock/index.html`. Write `/etc/systemd/system/mockweb.service`:

   ```ini
   [Unit]
   Description=Mock web server
   After=network.target

   [Service]
   User=nobody
   ExecStart=/usr/bin/python3 -m http.server 9090 --directory /srv/mock
   Restart=on-failure

   [Install]
   WantedBy=multi-user.target
   ```

   Then `systemctl daemon-reload` and `systemctl enable --now mockweb`.
3. On node1: `echo '*/5 * * * * root date >> /var/log/mock-cron.log' > /etc/cron.d/mock-cron` and `chmod 644 /etc/cron.d/mock-cron`. Files in `/etc/cron.d` have a user field, and their names must not contain dots.
4. On node2: write `/etc/netplan/70-mock-route.yaml` with mode 600, using the same interface key as in `/etc/netplan/60-lab.yaml` in place of `ens3` (Netplan merges the files), run `netplan generate`, and run `netplan try`, pressing Enter to keep it:

   ```yaml
   network:
     version: 2
     ethernets:
       ens3:
         routes:
           - to: 10.97.0.0/24
             via: 10.99.0.1
   ```

5. On node2: add `ip saddr 10.99.0.1 tcp dport 5432 accept` to the `input` chain in `/etc/nftables.conf`, then `nft -c -f /etc/nftables.conf` and `nft -f /etc/nftables.conf`. The `nftables` service is already enabled from the nftables lab.
6. On node1: `lvcreate -L 200M -n lvmock vgdata`, `mkfs.ext4 /dev/vgdata/lvmock`, `mkdir /mock`, then add `UUID=<from blkid /dev/vgdata/lvmock> /mock ext4 defaults,nofail 0 2` to `/etc/fstab`, and run `findmnt --verify` and `mount -a`.
7. On node2: `mkdir -p /mnt/mock-nfs`, add `node1:/srv/share /mnt/mock-nfs nfs defaults,_netdev,nofail 0 0` to `/etc/fstab`, then `findmnt --verify` and `mount -a`.
8. On node1: `mkdir -p /etc/ssl/mock`, then:

   ```bash
   openssl req -x509 -newkey rsa:2048 -nodes -days 90 \
     -keyout /etc/ssl/mock/mock.key -out /etc/ssl/mock/mock.crt \
     -subj "/CN=mock.lab.example" -addext "subjectAltName=DNS:mock.lab.example"
   chmod 600 /etc/ssl/mock/mock.key
   ```

**Clean up**

Nothing to remove: the mock exam's changes do no harm on your lab servers. If you want a clean start for another attempt or for new practice, rebuild the lab from your computer with `multipass delete --purge node1 node2` and launch the servers again as the first lab describes.
