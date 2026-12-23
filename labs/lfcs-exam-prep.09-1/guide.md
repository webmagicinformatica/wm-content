# Lab: Practice disks, partitions and permanent mounts

**Goal**

On node1, create two 2 GB practice disks from files, partition the first with GPT, put an XFS filesystem labelled `DATA` on it, and mount it on `/data` by UUID with `noatime` so that it comes back by itself after a reboot.

**Where and cost**

- **Environment:** your lab server node1 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes, including one reboot.
- **Cost:** free. The two image files are sparse, so they use almost no disk space until you write to them.

**Before you start**

- node1 is running (`multipass list` shows it as `Running`).
- A loop device is a file used as a disk. It is attached with `losetup` and is **gone after a reboot**, so this lab also adds a small systemd service that attaches the disks at boot, before the filesystems in `/etc/fstab` are mounted. Later storage labs reuse the disks and the service.
- Multipass has no console. Never reboot with an untested fstab line: you test it first with `findmnt --verify` and `mount -a`, and every extra disk gets `nofail`.

## Create the practice disks

1. Open a shell on node1 and become root, as in the exam:

   ```bash
   multipass shell node1
   sudo -i
   ```

2. Create the folder and two sparse 2 GB files:

   ```bash
   mkdir -p /var/lib/lfcs-disks
   truncate -s 2G /var/lib/lfcs-disks/disk1.img
   truncate -s 2G /var/lib/lfcs-disks/disk2.img
   ls -lsh /var/lib/lfcs-disks
   ```

   `ls -lsh` shows each file as `2.0G` in size, while the first column (space really used) is `0`.

3. Attach both as loop devices with partition scanning (`-P`), and keep the first device's name in a variable:

   ```bash
   losetup -fP /var/lib/lfcs-disks/disk1.img
   losetup -fP /var/lib/lfcs-disks/disk2.img
   losetup -l | grep lfcs-disks
   D1=$(losetup -j /var/lib/lfcs-disks/disk1.img | cut -d: -f1)
   echo $D1
   ```

   `losetup -l` lists two loop devices with their backing files. Ubuntu already uses some loop devices for snap packages, so your numbers may be higher than you expect, for example `/dev/loop3`. `echo $D1` prints the device for `disk1.img`.

**Using a real extra disk instead.** If you practise on a VM that can have a second virtual disk (for example rocky1: with the VM powered off, open its settings in VirtualBox or UTM and add a new 2 GB disk to its storage controller), the disk appears as `/dev/sdb` or `/dev/vdb` after boot. Use that name instead of `$D1` below and skip the service step: a real disk is present at boot by itself.

## Partition the first disk and make XFS

1. Create a GPT label and one partition that fills the disk, then check it:

   ```bash
   parted -s $D1 mklabel gpt mkpart data xfs 1MiB 100%
   parted -s $D1 print
   lsblk $D1
   ```

   `parted print` shows `Partition Table: gpt` and one partition named `data`. `lsblk` shows the loop device with one child, for example `loop3p1`, of about 2G. If the partition does not appear, run `partprobe $D1`.

2. Make the XFS filesystem with the label `DATA` and read its UUID:

   ```bash
   apt install -y xfsprogs        # usually already installed
   mkfs.xfs -L DATA ${D1}p1
   blkid ${D1}p1
   ```

   `blkid` prints `LABEL="DATA"`, a `UUID="..."` and `TYPE="xfs"`.

## Attach the disks at boot with a systemd service

1. Write a small script that attaches each image once (it skips an image that is already attached):

   ```bash
   cat > /usr/local/sbin/lfcs-loop-attach <<'EOF'
   #!/bin/sh
   # Attach the LFCS practice disk images as loop devices, with partition scanning.
   for img in /var/lib/lfcs-disks/disk1.img /var/lib/lfcs-disks/disk2.img; do
       [ -f "$img" ] || continue
       if [ -z "$(losetup -j "$img")" ]; then
           losetup -fP "$img"
       fi
   done
   # Wait until udev has created the /dev/disk/by-uuid links
   udevadm settle || true
   EOF
   chmod 755 /usr/local/sbin/lfcs-loop-attach
   ```

2. Create the service. It runs once early in the boot, after the root filesystem is writable and udev is running, and before the local filesystems are mounted:

   ```bash
   cat > /etc/systemd/system/lfcs-loop.service <<'EOF'
   [Unit]
   Description=Attach the LFCS practice disks as loop devices
   DefaultDependencies=no
   After=systemd-udevd.service systemd-remount-fs.service
   Before=local-fs-pre.target
   Wants=local-fs-pre.target

   [Service]
   Type=oneshot
   RemainAfterExit=yes
   ExecStart=/usr/local/sbin/lfcs-loop-attach

   [Install]
   WantedBy=local-fs.target
   EOF
   ```

   - `DefaultDependencies=no` lets it run this early; normal services wait until the filesystems are mounted.
   - `Before=local-fs-pre.target` is the key line: systemd mounts local fstab entries only after `local-fs-pre.target`, so the loop devices exist by then.
   - `Type=oneshot` with `RemainAfterExit=yes` means "run the script once, then show the service as active".

3. Check the unit file, then enable and start it:

   ```bash
   systemd-analyze verify /etc/systemd/system/lfcs-loop.service
   systemctl daemon-reload
   systemctl enable --now lfcs-loop.service
   systemctl status lfcs-loop.service --no-pager
   ```

   `systemd-analyze verify` prints nothing about `lfcs-loop.service` when the file is fine (it may mention other units; ignore those). `enable` reports a link created in `local-fs.target.wants`. `status` shows `active (exited)`. Starting it now changes nothing, because the disks are already attached: `losetup -l` still lists each image once.

## Mount /data permanently and test

1. Create the mount point and add the fstab line, using the UUID from `blkid`:

   ```bash
   mkdir -p /data
   UUID=$(blkid -s UUID -o value ${D1}p1)
   echo "UUID=$UUID /data xfs noatime,nofail 0 0" >> /etc/fstab
   tail -n 1 /etc/fstab
   ```

   The last line of `/etc/fstab` is `UUID=<your uuid> /data xfs noatime,nofail 0 0`. XFS checks itself at mount time, so the last field is `0`.

2. Test before any reboot:

   ```bash
   findmnt --verify
   systemctl daemon-reload
   mount -a
   findmnt /data
   ```

   `findmnt --verify` ends with `0 parse errors, 0 errors`. Fix any error before you go on. `findmnt /data` shows the source `/dev/loopNp1`, the type `xfs` and options that start `rw,noatime`.

3. Write a test file, then reboot:

   ```bash
   echo "survives reboot" > /data/hello.txt
   systemctl reboot
   ```

   Your shell closes. Wait about 30 seconds, then reconnect with `multipass shell node1` and run `sudo -i`.

## Check your work

After the reboot, on node1 as root:

```bash
findmnt /data
cat /data/hello.txt
systemctl status lfcs-loop.service --no-pager
losetup -l | grep lfcs-disks
```

- `findmnt /data` shows the XFS filesystem on `/dev/loopNp1` with `noatime` in its options. This is the lab's done-when check.
- `cat` prints `survives reboot`.
- The service is `active (exited)`, and both images are attached again (the loop numbers may differ from before; that is why fstab uses the UUID).

If `/data` is missing: check `journalctl -b -u lfcs-loop.service` for errors from the script, and `systemctl status data.mount` for the mount. Thanks to `nofail`, the server still booted, so you can fix it and run `mount -a`.

## Clean up

Keep `/data`, the two practice disks, the script and `lfcs-loop.service`: the LVM lab uses the second disk (`disk2.img`), and later labs rely on the service. Type `exit` twice to leave node1, or stop it with `multipass stop node1` if you are finished for the day.
