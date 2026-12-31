# Lab: Catch a broken fstab before it stops the boot

**Goal**

On node2, mount a small practice disk by UUID through `/etc/fstab`, break the entry on purpose, and catch the mistake with `findmnt --verify` and `mount -a` while you still have a shell. Then fix it, add `nofail`, and prove it survives a reboot.

**Where and cost**

- **Environment:** your lab server node2 (Ubuntu, Multipass on your computer). The optional last step uses rocky1.
- **Time:** about 15 minutes.
- **Cost:** free. The practice disk is a 200 MB file.

**Before you start**

- Multipass has no console. If node2 stopped in emergency mode, you could not log in to fix it. That is why every change here is tested before the reboot, and why you never reboot while `findmnt --verify` reports an error.
- From your computer, open a shell: `multipass shell node2`, then `sudo -i`.

## Make a practice disk and mount it by UUID

1. Create a 200 MB file and attach it as a loop device:

   ```bash
   mkdir -p /var/lib/lfcs-disks
   truncate -s 200M /var/lib/lfcs-disks/practice.img
   LOOP=$(losetup -f --show /var/lib/lfcs-disks/practice.img)
   echo $LOOP
   ```

   It prints a free loop device, such as `/dev/loop3`.

2. Put ext4 on it and read its UUID:

   ```bash
   mkfs.ext4 -L practice $LOOP
   UUID=$(blkid -s UUID -o value $LOOP)
   echo $UUID
   ```

   It prints a UUID such as `0b5c...-...`.

3. A loop device does not come back by itself after a reboot. Add a small service that attaches the file early in the boot, before local filesystems are mounted:

   ```bash
   cat > /etc/systemd/system/lfcs-practice-disk.service <<'EOF'
   [Unit]
   Description=Attach the practice disk image as a loop device
   DefaultDependencies=no
   After=systemd-remount-fs.service
   Wants=local-fs-pre.target
   Before=local-fs-pre.target

   [Service]
   Type=oneshot
   RemainAfterExit=yes
   ExecStart=/usr/sbin/losetup -f /var/lib/lfcs-disks/practice.img

   [Install]
   WantedBy=local-fs.target
   EOF
   systemctl daemon-reload
   systemctl enable lfcs-practice-disk.service
   ```

   `enable` prints a `Created symlink` line. Don't start it now: the file is already attached.

4. Add the fstab line, then test it:

   ```bash
   mkdir -p /mnt/practice
   echo "UUID=$UUID /mnt/practice ext4 defaults 0 2" >> /etc/fstab
   systemctl daemon-reload
   findmnt --verify
   mount -a
   findmnt /mnt/practice
   ```

   `findmnt --verify` ends with `Success, no errors or warnings detected` (if it lists warnings, check that the summary still counts `0 errors`). `findmnt /mnt/practice` shows your loop device mounted as `ext4`.

## Break it on purpose, without rebooting

1. Unmount the disk and replace the UUID in fstab with a wrong one:

   ```bash
   umount /mnt/practice
   sed -i "s/UUID=$UUID/UUID=00000000-0000-0000-0000-000000000000/" /etc/fstab
   systemctl daemon-reload
   grep practice /etc/fstab
   ```

2. Ask both tools:

   ```bash
   findmnt --verify
   mount -a
   ```

   `findmnt --verify` prints `/mnt/practice` with an `[E]` line saying the source `UUID=0000...` cannot be found, and its summary counts 1 error. `mount -a` reports that it can't find that UUID. Had you rebooted now, systemd would have waited for a device that never appears and stopped the boot in emergency mode.

## Fix it and protect the boot

1. Put the right UUID back and add `nofail`, so a missing disk can never stop the boot again:

   ```bash
   sed -i "s/UUID=00000000-0000-0000-0000-000000000000 \/mnt\/practice ext4 defaults/UUID=$UUID \/mnt\/practice ext4 defaults,nofail/" /etc/fstab
   grep practice /etc/fstab
   ```

   The line now reads `UUID=<your UUID> /mnt/practice ext4 defaults,nofail 0 2`. If your shell lost the `$UUID` variable, run `blkid` and edit the line with `nano /etc/fstab` instead.

2. Test again:

   ```bash
   systemctl daemon-reload
   findmnt --verify
   mount -a
   findmnt /mnt/practice
   ```

   `findmnt --verify` reports no errors, and `/mnt/practice` is mounted. Only now is a reboot safe.

## Reboot and check

1. Reboot node2 from inside it:

   ```bash
   systemctl reboot
   ```

2. Wait about a minute, then from your computer run `multipass shell node2` and check:

   ```bash
   findmnt /mnt/practice
   systemctl status lfcs-practice-disk.service --no-pager
   ```

   `findmnt` shows the loop device on `/mnt/practice` as `ext4`, and the service is `active (exited)`.

## Optional: emergency mode on rocky1

rocky1 has a console, so you can see emergency mode safely there. Take a snapshot first. At the GRUB menu, press **e**, add `systemd.unit=emergency.target` to the end of the line that starts with `linux`, and press **Ctrl+X**. Log in with the root password (this needs a root password set on rocky1). Run `findmnt /` and note `ro`, then `mount -o remount,rw /` and `findmnt /` again (`rw`). Run `systemctl default` to continue to a normal boot.

**Check your work**

On node2:

- `sudo findmnt --verify` reports no errors.
- `grep practice /etc/fstab` shows the line with `nofail`.
- `findmnt /mnt/practice` shows the mount after the reboot.

**Clean up**

The next labs don't need this disk. On node2, as root:

```bash
sed -i '/\/mnt\/practice/d' /etc/fstab
systemctl daemon-reload
umount /mnt/practice
losetup -j /var/lib/lfcs-disks/practice.img       # shows the loop device, e.g. /dev/loop3
losetup -d /dev/loop3                              # use the device from the line above
systemctl disable lfcs-practice-disk.service
rm /etc/systemd/system/lfcs-practice-disk.service /var/lib/lfcs-disks/practice.img
systemctl daemon-reload
findmnt --verify
```

The last command should again report no errors. Keep the `/var/lib/lfcs-disks` folder: the storage labs use it. Type `exit` twice to leave node2.
