# Disks and storage: df, du, lsblk and mount

Your web server stops saving uploads, the package manager refuses to install anything, and a log says `No space left on device`. Two questions follow at once: which disk is full, and what is filling it? Linux gives you a small set of tools that answer both, plus a few more that show how disks are attached to the single folder tree you already know.

## How disks join the tree

Linux has one tree that starts at `/`. A disk is split into **partitions**, each partition holds a **filesystem** (such as ext4 or xfs), and each filesystem is **mounted** on a folder, its **mount point**. A small server often has one disk with a big partition mounted on `/` and a few small ones for booting. A second disk might be mounted on `/data`. Once mounted, its files simply appear under that folder.

Disk names depend on the hardware: `sda` and `sdb` for SATA, SCSI or many virtual disks, `vda` for some virtual machines, and `nvme0n1` for NVMe drives. Partitions add a number: `sda1`, `vda1`, `nvme0n1p1`.

## How full is it: df

`df` (disk free) reports each mounted filesystem. Add `-h` for human-readable sizes:

```text
$ df -h /
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda1       9.6G  2.4G  7.2G  25% /
```

Look at **Use%** and **Mounted on**. Run `df -h` without a path to see every filesystem, or `df -h /var` to see the one that holds `/var`.

A filesystem can also run out of **inodes**, the small records that describe each file. Millions of tiny files can use them all while `df -h` still shows free space. `df -i` shows inode use the same way.

## What is filling it: du

`df` tells you how full the warehouse is; `du` (disk usage) walks the aisles to find what is taking the space.

- `du -sh /var/log` prints one total for a folder (`-s` summary, `-h` human-readable).
- `du -h --max-depth=1 /var | sort -h` lists each folder one level down, smallest first, so the biggest is at the bottom.

Use `sudo`, or `du` skips folders you can't read and prints `Permission denied` lines. Then step down into the biggest folder and run it again until you reach the files.

## Seeing disks: lsblk and blkid

`lsblk` draws the disks, their partitions and where each is mounted:

```text
NAME    MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
sda       8:0    0   10G  0 disk
├─sda1    8:1    0  9.9G  0 part /
└─sda15   8:15   0  106M  0 part /boot/efi
sdb       8:16   0   20G  0 disk
└─sdb1    8:17   0   20G  0 part /data
```

`TYPE` says `disk` or `part`. A partition with no mount point is not in the tree yet. You may also see `loop` devices: on Ubuntu, each snap package is mounted from one.

`sudo blkid` prints each filesystem's **UUID**, a unique ID written into the filesystem when it is created, and its type:

```text
/dev/sdb1: UUID="3f6c2a1e-8b4d-4c7a-9e2f-5a1b7c9d0e42" TYPE="ext4"
```

## Mounting: mount, findmnt and /etc/fstab

`sudo mount /dev/sdb1 /data` attaches a filesystem now, and `sudo umount /data` detaches it. A mount made this way is lost at the next reboot. `findmnt` shows every mount as a tree, and `findmnt /data` shows just one.

Mounts that should come back at boot go in `/etc/fstab`, one line each:

```text
UUID=3f6c2a1e-8b4d-4c7a-9e2f-5a1b7c9d0e42  /data  ext4  defaults,nofail  0  2
```

The six fields are: what to mount, where, the filesystem type, options, a dump flag (`0`) and the check order at boot (`2` for anything that is not `/`).

- **Use the UUID, not `/dev/sdb1`.** Device names can change when you add a disk or the order changes; the UUID stays with the filesystem.
- **Add `nofail` to extra disks.** Without it, a missing disk can stop the boot and drop the server into emergency mode.
- **Test before you reboot.** `sudo findmnt --verify` checks the file, and `sudo mount -a` mounts everything listed. If either complains, fix it now.

## Worked example: the disk is full

```text
$ df -h /
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda1       9.6G  9.1G  490M  95% /

$ sudo du -h --max-depth=1 /var | sort -h | tail -n 3
310M    /var/cache
1.2G    /var/lib
5.8G    /var/log

$ sudo du -h --max-depth=1 /var/log | sort -h | tail -n 2
1.1G    /var/log/journal
4.6G    /var/log/nginx
```

`df` found the full filesystem, and `du` narrowed it to `/var/log/nginx`. Now look at the files there with `ls -lh` before you delete anything.

## Safe clean-up

- **Old rotated logs** end in `.1`, `.2.gz` and so on. They are usually safe to delete once you have checked you don't need them.
- **The package cache**: `sudo apt clean` removes downloaded `.deb` files (`sudo dnf clean all` on the Red Hat family).
- **The journal**: `sudo journalctl --vacuum-size=200M` shrinks the systemd journal to about 200 MB.
- **Never** delete files under `/var/lib` or a log a service is writing just to make space. A deleted file that a program still holds open keeps using space until that program restarts.

## Try it

1. Run `df -h` and find the line for `/`. Note **Use%**.
2. Run `df -i /` and compare its **IUse%**.
3. Run `sudo du -h --max-depth=1 /var | sort -h` and find the biggest folder.
4. Run `lsblk` and match each mount point to a partition.
5. Run `findmnt /` and `cat /etc/fstab`. Your root filesystem may be listed by `UUID=` or by `LABEL=`, another stable name.

Nothing was created, so there is nothing to clean up.

## Common mistakes

- Using `du` on `/` when `df` already told you which filesystem is full. Start from the full mount point.
- Forgetting `sudo` with `du` and missing the folders that matter.
- Writing `/dev/sdb1` in `/etc/fstab` instead of the UUID.
- Leaving out `nofail` on an extra disk and then rebooting with it detached.
- Deleting a large open log and wondering why `df` doesn't change. Restart the program, or empty the file with `sudo truncate -s 0 <file>` instead.

## Key terms

- **Partition**: a slice of a disk that holds one filesystem.
- **Filesystem**: the structure that stores files on a partition, such as ext4 or xfs.
- **Mount point**: the folder where a filesystem joins the tree.
- **UUID**: a unique ID stored in a filesystem, used to mount it reliably.
- **Inode**: a record that describes one file; a filesystem has a fixed number of them.
- **`/etc/fstab`**: the file that lists the filesystems to mount at boot.
