# Domain review: Networking, Storage and Essential Commands

A task says: "On node2, add a 500 MB logical volume to vgdata, format it ext4 and mount it on /reports at boot." Can you type the first command at once, name the file that makes it last, and prove it worked? These three domains carry 65% of the exam between them: Networking 25%, Storage 20% and Essential Commands 20%. Here they are in the same three-column cheat sheet: **the command**, **the persistent file or step** and **the check**.

## Networking

| Task | Command | Persistent file or step | Check |
|---|---|---|---|
| Static address (Ubuntu) | edit `/etc/netplan/*.yaml` | `netplan try`, then `netplan apply` | `ip -br a` |
| Static address (RHEL family) | `nmcli con mod NAME ipv4.method manual ipv4.addresses ...` | `nmcli con up NAME` | `ip -br a`, `nmcli con show NAME` |
| Static route | `ip route add NET via GW` to test | `routes:` in Netplan, or `nmcli con mod NAME +ipv4.routes 'NET GW'` | `ip route get ADDRESS` |
| Hostname and names | `hostnamectl set-hostname NAME` | `/etc/hostname`, `/etc/hosts` | `hostnamectl`, `getent hosts NAME` |
| Time servers | `timedatectl set-timezone ZONE` | `server` lines in the chrony config, restart chrony | `chronyc sources` |
| SSH server | a drop-in in `/etc/ssh/sshd_config.d/` | `sshd -t`, then restart (Ubuntu with `ssh.socket`: `daemon-reload` and restart the socket after a port change) | `ss -tln`, a real login |
| SSH client | `~/.ssh/config` `Host` block | the file | `ssh SHORTNAME` |
| Firewall | `nft add rule ...` to test | `/etc/nftables.conf`, `systemctl enable nftables`; or `firewall-cmd --permanent` and `--reload` | `nft list ruleset` |
| Port redirect, NAT | a `nat` chain: `redirect`, `dnat`, `masquerade` | the same rules file; `ip_forward` in `/etc/sysctl.d/` | a test from another host |
| Bond or bridge | `bonds:` or `bridges:` in Netplan, or `nmcli con add type bond` | `netplan try` or `nmcli con up` | `cat /proc/net/bonding/bond0`, `bridge link` |
| Load balancer | an nginx `upstream` block or HAProxy `backend` | `nginx -t`, `systemctl enable --now nginx` | curl in a loop |

## Storage

| Task | Command | Persistent file or step | Check |
|---|---|---|---|
| Partition | `fdisk`, `gdisk` or `parted -s` | `partprobe` | `lsblk` |
| Filesystem | `mkfs.ext4 -L NAME` or `mkfs.xfs -L NAME` | an `/etc/fstab` line by UUID or LABEL | `blkid` |
| Mount at boot | `mount` to test | `/etc/fstab`, then `findmnt --verify` and `mount -a` | `findmnt /mnt/x` |
| LVM | `pvcreate`, `vgcreate`, `lvcreate -L 500M -n NAME VG` | `mkfs`, then fstab | `pvs`, `vgs`, `lvs` |
| Grow a volume | `lvextend -L +1G -r /dev/VG/LV` | already persistent | `df -h` |
| Swap | `mkswap`, `swapon` | `none swap defaults 0 0` in fstab | `swapon --show` |
| NFS export | a line in `/etc/exports` | `exportfs -rav`, server enabled | `showmount -e` |
| NFS mount | `mount -t nfs SERVER:/path /mnt` | fstab with `_netdev` | `findmnt -t nfs4` |
| Automount | `/etc/auto.master.d/*.autofs` and a map | `systemctl enable --now autofs` | `ls` the path, then `mount` |
| NBD | `modprobe nbd`, `nbd-client SERVER -N EXPORT /dev/nbd0` | `_netdev` and a client service | `lsblk` |
| tmpfs, bind mount | `mount -t tmpfs`, `mount --bind` | fstab with `tmpfs` or `bind` | `findmnt` |
| Slow disk | `iostat -xz 2` | none | `%util`, `await` |

The first command for most LVM tasks is a look, not a change: `lsblk`, then `pvs`, `vgs` and `lvs`, to see which disks and how much free space you have.

## Essential Commands

| Task | Command | Persistent file or step | Check |
|---|---|---|---|
| Git | `git clone`, `add`, `commit -m`, `push` | the remote repository | `git log --oneline`, `git status` |
| Find files | `find / -user alice -size +1M` | `> /root/list.txt` as asked | `cat` the file |
| Service problem | `systemctl status`, `journalctl -u NAME -b` | fix, `enable --now` | `is-active`, `is-enabled` |
| Slow system | `uptime`, `top`, `ps aux --sort=-%cpu` | a drop-in with `CPUQuota=` or `MemoryMax=` | `systemctl show -p CPUQuotaPerSecUSec NAME` |
| Disk full | `df -h`, `df -i`, `du -xh --max-depth=1 /`, sorted with `sort -h` | remove or rotate the cause | `df -h` |
| Deleted but open | `lsof +L1` | restart the process | `df -h` |
| Service constraints | `systemctl cat NAME`, `ss -tulpn` | config, firewall and SELinux together | a test request |
| Certificate | `openssl req -x509 -newkey rsa:2048 -nodes -keyout KEY -out CRT -days 365 -subj ... -addext subjectAltName=...` | key at mode 600 | `openssl x509 -in CRT -noout -text` |

## A rapid-fire drill

Say the first command before reading the answer.

1. "Add the address 10.99.0.5/24 to node2 for good." Edit a Netplan file, then `netplan try`.
2. "Packets for 10.20.0.0/16 must go via 10.99.0.1, persistently." A `routes:` entry in Netplan with `to` and `via`.
3. "SSH must also listen on port 2222." A drop-in with `Port 22` and `Port 2222`, then `sshd -t`.
4. "Forward port 80 to 8080." A `nat` prerouting chain with `tcp dport 80 redirect to :8080`.
5. "Create a 500 MB logical volume in vgdata." `vgs vgdata` first, then `lvcreate -L 500M -n NAME vgdata`.
6. "Mount node1:/srv/share on /mnt/share at boot." An fstab line with `nfs` and `_netdev`, then `mount -a`.
7. "Add a 1 GB swap file." `fallocate -l 1G /swapfile`, `chmod 600`, `mkswap`, `swapon`, and fstab.
8. "Which process holds space on a full /var?" `lsof +L1`.
9. "When does this certificate expire?" `openssl x509 -in CRT -noout -enddate`.
10. "Push your commit to the remote's main branch." `git push origin main`.

Every pause is a topic for your revision list.

## Try it

1. Write the three headings again: command, persistent file, check.
2. Fill one row for each topic in the three domains without looking.
3. Pick the three weakest rows and redo the matching lab tasks on node1 and node2.
4. Clean up: undo the test changes as each lab describes.

## Exam tips

- Networking: use `netplan try`, `sshd -t` and `nft -c -f` so a mistake never costs you access to the host.
- Storage: test every fstab change with `findmnt --verify` and `mount -a` before anything else, and use UUID or LABEL.
- Storage: look before you change. `lsblk`, `pvs`, `vgs` and `lvs` show what is free.
- Essential Commands: a service task is done only when it is active, enabled and answers a real request.
- The syntax lives in `man 5 fstab`, `man 5 exports`, `man lvcreate`, `man nft`, `man netplan` and `man openssl-req`.

## Key terms

- **UUID**: a filesystem's unique identifier, stable across device name changes.
- **_netdev**: an fstab option that waits for the network before mounting.
- **Logical volume**: a flexible block device carved from an LVM volume group.
- **SAN (subjectAltName)**: the certificate field listing the names it is valid for.
