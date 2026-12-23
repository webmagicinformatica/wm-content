# Lab: Build, grow and snapshot LVM, and add swap

**Goal**

On node1, turn the second practice disk into LVM storage: a volume group `vgdata` with a 1 GB logical volume `lvweb` mounted on `/web` as ext4, grow it by 500 MB together with its filesystem, take a snapshot and read an old file from it, and add a permanent 512 MB swap file `/swapfile`.

**Where and cost**

- **Environment:** your lab server node1 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes, including one reboot.
- **Cost:** free.

**Before you start**

- Continue on node1 from the practice disks lab: `disk2.img` in `/var/lib/lfcs-disks` is still unused, and `lfcs-loop.service` attaches both disks at boot.
- Check it: `losetup -l | grep disk2` shows one loop device. If it shows nothing, run `sudo systemctl start lfcs-loop.service` and check again.

## Build the volume group and the logical volume

1. Connect, become root and find the second disk's device:

   ```bash
   multipass shell node1
   sudo -i
   D2=$(losetup -j /var/lib/lfcs-disks/disk2.img | cut -d: -f1)
   echo $D2
   ```

   `echo` prints a device such as `/dev/loop4`.

2. Create the physical volume, the volume group and a 1 GB logical volume:

   ```bash
   pvcreate $D2
   vgcreate vgdata $D2
   lvcreate -n lvweb -L 1G vgdata
   lvs vgdata
   ```

   Each command reports success, for example `Logical volume "lvweb" created.` `lvs` shows `lvweb` in `vgdata` with `LSize` `1.00g`. `vgs vgdata` shows a `VSize` just under 2g.

3. Make ext4 on it, mount it on `/web` by UUID, and test the fstab line:

   ```bash
   mkfs.ext4 /dev/vgdata/lvweb
   mkdir -p /web
   echo "UUID=$(blkid -s UUID -o value /dev/vgdata/lvweb) /web ext4 defaults,nofail 0 2" >> /etc/fstab
   findmnt --verify
   systemctl daemon-reload
   mount -a
   df -h /web
   ```

   `findmnt --verify` reports `0 errors`, and `df -h /web` shows a filesystem of a little under 1G (about 970M) mounted on `/web`.

4. Make sure the volume group is activated at boot, right after the loop devices are attached. Add one line to the script that `lfcs-loop.service` runs, and check the end of the file:

   ```bash
   echo 'vgchange -ay vgdata || true' >> /usr/local/sbin/lfcs-loop-attach
   tail -n 3 /usr/local/sbin/lfcs-loop-attach
   ```

   The last line is `vgchange -ay vgdata || true`. LVM usually activates volume groups by itself when their disks appear, but this line makes the order certain: disks first, then the volume group, then the mounts.

## Grow lvweb by 500 MB in one command

1. Extend the volume and resize the filesystem together, while it stays mounted:

   ```bash
   lvextend -L +500M -r /dev/vgdata/lvweb
   ```

   The output says the size of `vgdata/lvweb` changed from 1.00 GiB to about 1.49 GiB, and shows `resize2fs` resizing the filesystem online.

2. Check both layers:

   ```bash
   lvs vgdata
   df -h /web
   ```

   `lvs` shows `lvweb` at `<1.49g` (1 GiB + 500 MiB = 1524 MiB; the `<` means "just under"). `df -h /web` now shows about 1.5G instead of about 970M.

## Take a snapshot and read an old file

1. Write a file, flush it to disk, take a 200 MB snapshot, then change the file:

   ```bash
   echo "version 1" > /web/page.txt
   sync
   lvcreate -s -L 200M -n websnap /dev/vgdata/lvweb
   echo "version 2" > /web/page.txt
   ```

   `lvcreate` prints `Logical volume "websnap" created.`

2. Mount the snapshot read-only and compare:

   ```bash
   mkdir -p /mnt/snap
   mount -o ro /dev/vgdata/websnap /mnt/snap
   cat /mnt/snap/page.txt
   cat /web/page.txt
   lvs vgdata
   ```

   The snapshot prints `version 1`; `/web` prints `version 2`. `lvs` lists `websnap` with `lvweb` in the `Origin` column and a small value in `Data%`, the share of the snapshot's 200 MB used by changed blocks.

3. Unmount the snapshot (the volume itself stays):

   ```bash
   umount /mnt/snap
   ```

## Add a 512 MB swap file

1. Create it, protect it, format it as swap and add it to fstab:

   ```bash
   fallocate -l 512M /swapfile
   chmod 600 /swapfile
   mkswap /swapfile
   echo "/swapfile none swap defaults 0 0" >> /etc/fstab
   ```

   `mkswap` prints `Setting up swapspace version 1, size = 512 MiB` and a UUID.

2. Turn it on through fstab, which also tests the line:

   ```bash
   findmnt --verify
   swapon -a
   swapon --show
   free -h
   ```

   `swapon --show` lists `/swapfile` of type `file` and size `512M`; `free -h` shows `Swap:` with a total of about 512M (shown as 511Mi).

3. Reboot to prove that everything comes back:

   ```bash
   systemctl reboot
   ```

   Wait about 30 seconds, then `multipass shell node1` and `sudo -i` again.

## Check your work

On node1 as root, after the reboot:

```bash
lvs vgdata
df -h /web
swapon --show
```

- `lvs` shows `lvweb` at `<1.49g` (the 1.5 GB volume) and the snapshot `websnap` with `lvweb` as its origin.
- `df -h /web` shows the bigger size, about 1.5G, mounted on `/web`.
- `swapon --show` lists `/swapfile`.

If `/web` is missing, run `systemctl status lfcs-loop.service --no-pager` and `lvs`: when the volume is listed without the `a` (active) flag in its attributes, run `vgchange -ay vgdata` and `mount -a`, then check the line you added to the script.

## Clean up

Remove only the snapshot:

```bash
lvremove -y /dev/vgdata/websnap
lvs vgdata
```

`lvs` now lists only `lvweb`. Keep `vgdata`, `lvweb` on `/web`, `/data`, `/swapfile` and the `lfcs-loop` service for the next section. Type `exit` twice to leave node1.
