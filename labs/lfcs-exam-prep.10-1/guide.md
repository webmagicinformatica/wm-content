# Lab: Share over NFS and mount on demand with autofs

**Goal**

Export `/srv/share` from node1 to node2 only, mount it once by hand on node2, then set up autofs on node2 so that `/mnt/nfs/share` mounts the share on first access and unmounts it after 60 idle seconds. Finish by writing a file through the automount and finding it on node1.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Both servers are running, and each can reach the other by name: `ping -c1 node2` on node1 and `ping -c1 node1` on node2 both get a reply (the names are in `/etc/hosts` from the first lab).
- ufw is inactive on the Multipass images (`sudo ufw status` says `Status: inactive`). If you turned it on, allow NFS from node2 on node1 first: `sudo ufw allow from <node2-ip> to any port 2049 proto tcp`, with node2's address from `getent hosts node2`.

## Export /srv/share on node1

1. Open a shell on node1 and become root:

   ```bash
   multipass shell node1
   sudo -i
   ```

2. Install the NFS server and create the folder. Root on node2 will be squashed to the user `nobody`, so give the folder to `nobody`:

   ```bash
   apt install -y nfs-kernel-server
   mkdir -p /srv/share
   chown nobody:nogroup /srv/share
   systemctl is-active nfs-server
   ```

   The last command prints `active`.

3. Export the folder read-write to node2 only. Note: no space between `node2` and the bracket:

   ```bash
   echo "/srv/share node2(rw,sync,no_subtree_check)" >> /etc/exports
   exportfs -rav
   exportfs -v
   showmount -e localhost
   ```

   `exportfs -rav` prints `exporting node2:/srv/share`. `exportfs -v` shows the export with its options, including `rw`, `sync` and `root_squash`. `showmount -e` prints `Export list for localhost:` and `/srv/share node2`.

   On a RHEL-family server the steps are the same with `dnf install -y nfs-utils`, `systemctl enable --now nfs-server`, the group `nobody` instead of `nogroup`, and `firewall-cmd --permanent --add-service=nfs` plus `--add-service=rpc-bind --add-service=mountd`, then `firewall-cmd --reload`.

4. Go back to your computer: `exit` twice.

## Mount it once by hand on node2

1. Connect to node2, become root and install the client:

   ```bash
   multipass shell node2
   sudo -i
   apt install -y nfs-common
   showmount -e node1
   ```

   `showmount` lists `/srv/share node2`.

2. Mount the export on `/mnt`, check it, and unmount it again:

   ```bash
   mount -t nfs node1:/srv/share /mnt
   findmnt /mnt
   umount /mnt
   findmnt /mnt
   ```

   The first `findmnt` shows `node1:/srv/share` with the type `nfs4`. After `umount`, the second `findmnt` prints nothing. If the mount says `access denied by server`, check the export line on node1 and that node1 resolves the name `node2` to node2's address (`getent hosts node2`).

## Set up autofs on node2

1. Install autofs:

   ```bash
   apt install -y autofs
   ```

2. Add a master map entry for `/mnt/nfs` with a 60-second timeout, and a map file with the key `share`:

   ```bash
   mkdir -p /etc/auto.master.d
   echo "/mnt/nfs /etc/auto.nfs --timeout=60" > /etc/auto.master.d/nfs.autofs
   echo "share -rw,sync node1:/srv/share" > /etc/auto.nfs
   grep auto.master.d /etc/auto.master
   ```

   `grep` shows the line `+dir:/etc/auto.master.d`, which makes autofs read the new file. The file name must end in `.autofs`.

3. Restart and enable the service:

   ```bash
   systemctl enable autofs
   systemctl restart autofs
   systemctl is-active autofs
   ```

   It prints `active`.

4. Trigger the mount by opening the full path:

   ```bash
   ls /mnt/nfs
   ls /mnt/nfs/share
   mount | grep /mnt/nfs
   ```

   `ls /mnt/nfs` is empty: autofs doesn't list keys until they are used. `ls /mnt/nfs/share` works (the share is still empty). `mount | grep` now shows two lines: `/etc/auto.nfs on /mnt/nfs type autofs` with `timeout=60` in its options, and `node1:/srv/share on /mnt/nfs/share type nfs4`.

## Write a file through the automount

1. On node2, still as root, write a test file:

   ```bash
   echo "written from node2" > /mnt/nfs/share/from-node2.txt
   ```

2. Leave node2 (`exit` twice), connect to node1 and look:

   ```bash
   multipass shell node1
   ls -l /srv/share
   cat /srv/share/from-node2.txt
   ```

   The file is there, owned by `nobody nogroup`: root on node2 was squashed. `cat` prints `written from node2`.

3. Optional: back on node2, wait just over a minute without using the share, then run `mount | grep nfs4`. The `nfs4` line is gone because of the 60-second timeout; `ls /mnt/nfs/share` mounts it again.

## Check your work

- On node2: `ls /mnt/nfs/share` lists `from-node2.txt`, and `mount | grep /mnt/nfs/share` shows the type `nfs4` (an NFS mount made by autofs).
- On node1: `ls /srv/share` shows the same test file.

Both together are the done-when check for this lab.

## Clean up

Nothing to remove: keep the export on node1 and the autofs setup on node2 for the final mock exam. Type `exit` to leave node1.
