# Filesystems: mkfs, labels, UUIDs, mount options and /etc/fstab

You have a new partition. A task asks for an XFS filesystem labelled `DATA`, mounted on `/data` at every boot, with access times turned off. Three things decide whether you get the marks: the right filesystem, the right line in `/etc/fstab`, and proof that the mount comes back after a reboot.

## Make a filesystem

A **filesystem** is the structure on a partition that stores files and folders. `mkfs.<type>` creates one, and wipes what was there.

```bash
sudo mkfs.ext4 -L WEB /dev/loop3p1     # ext4 with the label WEB
sudo mkfs.xfs  -L DATA /dev/loop3p1    # XFS with the label DATA
```

- **ext4** is the default on Ubuntu and Debian. It can grow while mounted and shrink while unmounted.
- **XFS** is the default on RHEL, Rocky and AlmaLinux. It grows while mounted but **cannot shrink**.
- `-L` sets a **label**, a short name you choose. ext4 labels can be up to 16 characters, XFS labels up to 12.
- `mkfs.xfs` refuses to overwrite an existing filesystem unless you add `-f`. Use it only when you are sure.

## Find the UUID

Every filesystem gets a **UUID** (universally unique identifier) when it is made. `blkid` and `lsblk -f` show it:

```text
$ sudo blkid /dev/loop3p1
/dev/loop3p1: LABEL="DATA" UUID="5b1f0c3e-8d0a-4f61-9a43-2c7e1d9b6a10" BLOCK_SIZE="512" TYPE="xfs" PARTLABEL="data" PARTUUID="..."
```

Device names such as `/dev/sdb1` can change when you add or remove a disk. The UUID belongs to the filesystem and stays the same, so `/etc/fstab` should use `UUID=` (or `LABEL=`, if you keep labels unique).

## Mount options

`mount` attaches a filesystem to a folder (its **mount point**) and `-o` sets options:

| Option | Meaning |
|---|---|
| `defaults` | `rw`, `suid`, `dev`, `exec`, `auto`, `nouser`, `async` |
| `noatime` | don't update the access time on every read; less writing |
| `ro` / `rw` | read-only / read-write |
| `noexec` | programs on this filesystem can't be run |
| `nosuid` | set-user-ID bits are ignored |
| `nofail` | at boot, a missing device is not an error |

To change options on a mounted filesystem without unmounting it, use remount: `sudo mount -o remount,ro /data`. `findmnt /data` shows the options in use.

## The six fields of /etc/fstab

Each line of `/etc/fstab` describes one mount. `man 5 fstab` names the fields:

```text
UUID=5b1f0c3e-8d0a-4f61-9a43-2c7e1d9b6a10  /data  xfs  noatime,nofail  0  0
```

1. **What** to mount (`fs_spec`): `UUID=...`, `LABEL=...` or a device path.
2. **Where** (`fs_file`): the mount point, which must exist.
3. **Type** (`fs_vfstype`): `xfs`, `ext4`, `swap`, `nfs`...
4. **Options** (`fs_mntops`): comma-separated, no spaces.
5. **Dump** (`fs_freq`): almost always `0`.
6. **Check order** (`fs_passno`): `1` for the root filesystem, `2` for other ext4 filesystems, `0` to skip. XFS checks itself when it is mounted, so use `0`.

Add `nofail` to every disk that the system can boot without. Without it, a missing disk can stop the boot in emergency mode.

## Test before you reboot

A broken fstab line can make a server unbootable. Always test:

```bash
sudo findmnt --verify          # checks every line: syntax, devices, types
sudo systemctl daemon-reload   # systemd rebuilds its mount units from fstab
sudo mount -a                  # mounts everything not yet mounted
findmnt /data                  # proves it is mounted, with its options
```

`findmnt --verify` should end with "0 parse errors, 0 errors". systemd turns each fstab line into a **mount unit**, so after editing the file run `systemctl daemon-reload`; otherwise `mount` warns that systemd still uses the old version.

## Grow a filesystem

When the partition or logical volume under a filesystem gets bigger, grow the filesystem to match:

- **ext4**: `sudo resize2fs /dev/loop3p1`. It can grow while mounted.
- **XFS**: `sudo xfs_growfs /data`. It takes the **mount point** and works only while mounted.
- XFS cannot be shrunk at all. To make an XFS filesystem smaller, back it up, recreate it smaller and restore.

## Change labels and settings later

- ext4: `sudo tune2fs -L NEWNAME /dev/loop3p1` changes the label, and `sudo tune2fs -l /dev/loop3p1` lists its settings. `e2label` also reads and sets labels.
- XFS: `sudo xfs_admin -L NEWNAME /dev/loop3p1` changes the label (unmount first), and `xfs_admin -l` prints it.

## Worked example

Build the fstab line from `blkid` output, one field at a time:

```bash
sudo mkfs.xfs -L DATA /dev/loop3p1
sudo mkdir -p /data
UUID=$(sudo blkid -s UUID -o value /dev/loop3p1)
echo "UUID=$UUID /data xfs noatime,nofail 0 0" | sudo tee -a /etc/fstab
sudo findmnt --verify
sudo systemctl daemon-reload
sudo mount -a
findmnt /data
```

`findmnt /data` prints one line: the target `/data`, the source `/dev/loop3p1`, the type `xfs` and options that include `noatime`. `blkid -s UUID -o value` prints only the UUID, which avoids copy mistakes.

## Try it

1. Attach a practice disk: `sudo truncate -s 1G /tmp/fs.img`, then `sudo losetup -f --show /tmp/fs.img`, and note the device.
2. Run `sudo mkfs.ext4 -L TRY` on that device, then `sudo blkid` on it and read the UUID.
3. Create `/mnt/try`, add a line with `UUID=...`, `/mnt/try`, `ext4`, `noatime,nofail`, `0 2` to `/etc/fstab`.
4. Run `sudo findmnt --verify`, `sudo systemctl daemon-reload` and `sudo mount -a`, then `findmnt /mnt/try`.
5. Remount it read-only with `sudo mount -o remount,ro /mnt/try` and check that `touch /mnt/try/x` fails.
6. Clean up: `sudo umount /mnt/try`, delete the line from `/etc/fstab`, run `sudo systemctl daemon-reload`, detach the loop device with `sudo losetup -d`, and remove `/tmp/fs.img`.

## Exam tips (STO)

- Use `UUID=` in fstab and copy it with `blkid -s UUID -o value` rather than by hand.
- Never reboot to test fstab. `findmnt --verify` and `mount -a` show the same errors without the risk.
- Check the exact option the task asks for (`noatime`, `ro`, `noexec`) with `findmnt` after mounting.
- Know the growing commands by type: `resize2fs` takes the device, `xfs_growfs` takes the mount point.
- The field order is in `man 5 fstab`, and the options in `man 8 mount`.

## Key terms

- **Filesystem**: the structure on a partition that stores files, such as ext4 or XFS.
- **UUID**: a unique ID written into a filesystem when it is created.
- **Label**: a short, human-chosen name for a filesystem.
- **Mount point**: the folder where a filesystem appears.
- **Mount unit**: the systemd unit generated from each fstab line.
