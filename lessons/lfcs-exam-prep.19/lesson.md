# Repair filesystems and a broken fstab

You add a disk to `/etc/fstab`, reboot, and the server never comes back. On the console it says "You are in emergency mode". One character in one line of `/etc/fstab` is enough to cause this, and the same few steps fix it every time. Filesystem damage after a crash or a failing disk is the other common cause, and it has its own tools.

## Why the boot stops

At boot, systemd turns every line of `/etc/fstab` into a mount unit, and `local-fs.target` waits for all of them. If a line names a device that never appears (a wrong UUID, a typo in a label, a disk that was removed), systemd waits for it (90 seconds by default), the mount fails, and the boot drops into **emergency mode**: a root shell with the root filesystem read-only and nothing else mounted.

A typical message on the console is a line like `Dependency failed for Local File Systems`, followed by the emergency-mode prompt asking for the root password.

## Fixing fstab from emergency mode

```bash
mount -o remount,rw /          # the root filesystem starts read-only
blkid                          # the real UUIDs and labels
vi /etc/fstab                  # correct or comment out the bad line
systemctl daemon-reload        # regenerate the mount units from fstab
mount -a                       # mount everything in fstab now
findmnt --verify               # check the whole file
systemctl default              # continue to the normal target (or reboot)
```

`systemctl daemon-reload` matters: systemd works from units generated from `/etc/fstab`, and it keeps the old ones until it reloads. `mount -a` mounts every line that is not already mounted and not marked `noauto`, so any remaining error shows up straight away.

## Protecting the boot: nofail and a shorter timeout

For any disk the system can boot without (a data disk, a USB disk, a network share), add two mount options:

```text
UUID=3f1c...  /data  xfs  defaults,nofail,x-systemd.device-timeout=10s  0  0
```

- `nofail` means the boot does not wait for, or fail because of, this mount.
- `x-systemd.device-timeout=10s` shortens the wait for the device from the default to 10 seconds.

Use `UUID=` or `LABEL=` rather than names such as `/dev/sdb1`, which can change between boots. `man 5 fstab` and `man systemd.mount` describe every field and option.

## Always test before you reboot

These two commands catch almost every fstab mistake while you still have a working shell:

```bash
sudo findmnt --verify          # parses fstab and checks sources, targets and types
sudo mount -a                  # really mounts everything
```

`findmnt --verify` reports problems such as a source it cannot find, a missing mount point or an unknown filesystem type, and ends with a count of errors and warnings. Fix every error before rebooting. On a server with no console, such as a Multipass VM or many cloud servers, this is the difference between a quick fix and a rebuild.

## Checking and repairing a filesystem

Never repair a mounted filesystem. Unmount it first, or for the root filesystem work from a rescue system.

| Filesystem | Check only | Repair |
|---|---|---|
| ext4 | `e2fsck -fn /dev/sdb1` | `e2fsck -f /dev/sdb1` (add `-y` to answer yes to every fix) |
| XFS | `xfs_repair -n /dev/sdb1` | `xfs_repair /dev/sdb1` |

- `fsck` is a front end that runs the right checker for the type (`fsck /dev/sdb1` calls `e2fsck` for ext4). `-f` forces a full check even when the filesystem says it is clean.
- For XFS, `fsck.xfs` does nothing. Use `xfs_repair`.
- If `xfs_repair` refuses because the log has unwritten changes, mount and unmount the filesystem once so the log is replayed, then run it again. Only if it cannot be mounted, `xfs_repair -L` zeroes the log. This is a last resort: the most recent changes in the log are lost.
- Ubuntu's root filesystem is usually ext4, and RHEL-family systems use XFS by default. Check with `findmnt -no FSTYPE /` or `lsblk -f`.

## Read-only remounts and dmesg

When the kernel meets I/O errors or on-disk corruption, it protects your data. An ext4 filesystem mounted with `errors=remount-ro` switches to read-only, and XFS shuts the filesystem down. Programs then fail with "Read-only file system".

```bash
sudo dmesg -T | grep -iE 'error|ext4|xfs'
findmnt -no OPTIONS /data      # look for ro
```

`dmesg` shows whether the cause is the disk (`I/O error, dev sdb, sector ...`) or the filesystem. If the disk is failing, copy the data off first; repairing a filesystem on a dying disk can make things worse. Otherwise unmount, repair, and mount again.

## Worked example

After adding a data disk, a Rocky Linux server boots into emergency mode. You log in with the root password and look:

```bash
journalctl -xb | grep -i 'dependency failed'
grep data /etc/fstab           # UUID=3f1c...a9 /data xfs defaults 0 0
blkid | grep 3f1c              # no match: the UUID has a typo
```

You remount `/` read-write, copy the right UUID from `blkid`, add `nofail`, run `systemctl daemon-reload`, `mount -a` and `findmnt --verify` (no errors), then `systemctl default`. The server finishes booting with `/data` mounted.

## Try it

On a test VM, with a practice disk you can lose (a loop device is enough):

1. `sudo truncate -s 200M /root/try.img`, then `sudo losetup -f --show /root/try.img`. It prints a device such as `/dev/loop3`; the steps below use that name, so replace it with yours.
2. `sudo mkfs.ext4 /dev/loop3` and `sudo e2fsck -fn /dev/loop3`: no errors.
3. `sudo mkdir /mnt/try` and add `/dev/loop3 /mnt/try ext4 defaults,nofail 0 0` to `/etc/fstab`; run `sudo systemctl daemon-reload`, `sudo findmnt --verify` and `sudo mount -a`.
4. Change the device to `/dev/loop99` and run `sudo findmnt --verify` again. It reports `[W] unreachable source`: only a warning, because `nofail` tells the boot it can do without this mount. Without `nofail` the same line is an `[E]` error.
5. Clean up: `sudo umount /mnt/try`, remove the line, `sudo systemctl daemon-reload`, `sudo losetup -d /dev/loop3`, `sudo rm /root/try.img`.

## Exam tips

- After any fstab change: `systemctl daemon-reload`, `findmnt --verify`, `mount -a`. Reboot only when all three are clean.
- Use `UUID=` or `LABEL=` in fstab, and `nofail` for anything that is not needed to boot.
- Match the tool to the filesystem: `e2fsck` for ext4, `xfs_repair` for XFS, always on an unmounted device.
- In emergency mode, remount `/` read-write before editing, or your changes cannot be saved.

## Key terms

- **Emergency mode**: a minimal root shell with `/` read-only, used when the boot cannot mount its filesystems.
- **nofail**: an fstab option that lets the boot continue if a device is missing.
- **e2fsck / xfs_repair**: the check and repair tools for ext4 and XFS.
- **Journal (log)**: the record of pending metadata changes that ext4 and XFS replay after a crash.
