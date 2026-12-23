# Grow, shrink and snapshot LVM volumes

`df -h /web` shows 98% used, and the application writing there will fail soon. With plain partitions you would plan downtime. With LVM you add space while the filesystem stays mounted and in use, often with one command. The same tools let you shrink an ext4 volume, empty a disk before you remove it, and take a snapshot before a risky change.

## Grow: add a disk, then extend

First make sure the volume group has free space. `sudo vgs` shows it in the `VFree` column. If it is empty, add a disk to the group:

```bash
sudo pvcreate /dev/loop6
sudo vgextend vgdata /dev/loop6
sudo vgs vgdata          # VFree is now bigger
```

Then grow the logical volume **and its filesystem** together:

```bash
sudo lvextend -L +1G -r /dev/vgdata/lvweb      # add 1 GB
sudo lvextend -l +100%FREE -r /dev/vgdata/lvweb  # or take all free space
df -h /web
```

- `-L +1G` adds 1 GB; `-L 3G` (no plus) sets the total size to 3 GB.
- `-r` (`--resizefs`) resizes the filesystem after the volume grows. It calls the right tool for you: `resize2fs` for ext4, `xfs_growfs` for XFS. Both can grow while mounted.

Without `-r`, the volume grows but the filesystem does not, and `df -h` still shows the old size. You can fix that afterwards with `resize2fs /dev/vgdata/lvweb` or `xfs_growfs /web`, but `-r` is one step and harder to forget.

## Shrink: ext4 only, and carefully

Shrinking removes space from the end of the volume, so the filesystem must be made smaller **first**, or data at the end is lost.

- **XFS cannot be shrunk.** To make one smaller you back up, create a new, smaller filesystem and restore.
- **ext4** can shrink, but only while unmounted.

```bash
sudo umount /web
sudo lvreduce -r -L 800M /dev/vgdata/lvweb
sudo mount -a
df -h /web
```

With `-r`, `lvreduce` checks the filesystem and shrinks it with `resize2fs` before it shrinks the volume, so the two stay in step. If the data no longer fits in the new size, it stops with an error and changes nothing. Take a backup first all the same.

## Empty a disk: pvmove and vgreduce

To take a disk out of a volume group without losing data, move its extents to the other disks, then remove it:

```bash
sudo pvmove /dev/loop4          # move all data off loop4
sudo vgreduce vgdata /dev/loop4 # remove it from the group
sudo pvremove /dev/loop4        # wipe its LVM label
```

`pvmove` works while the volumes are mounted, and it needs enough free space on the other PVs. `pvs` shows `PFree` equal to `PSize` on the emptied disk when it is done.

## Snapshots

A **snapshot** is a point-in-time view of a logical volume. It starts almost empty: before a block of the original volume (the **origin**) is changed, LVM copies the old block into the snapshot. This is called copy-on-write.

```bash
sudo lvcreate -s -L 200M -n websnap /dev/vgdata/lvweb
sudo mkdir -p /mnt/snap
sudo mount -o ro /dev/vgdata/websnap /mnt/snap
```

- `-s` makes a snapshot, `-L` is the space set aside for changed blocks, and `-n` names it.
- The size only needs to hold the blocks that change while the snapshot exists. `sudo lvs` shows how full it is in the `Data%` column. If it reaches 100%, the snapshot becomes invalid and is useless.
- Mount it read-only to read old versions of files. An XFS snapshot has the same UUID as its origin, so mount it with `-o ro,nouuid`.

When you are done, `sudo umount /mnt/snap` and `sudo lvremove /dev/vgdata/websnap`. To **roll back** instead, merge the snapshot into the origin:

```bash
sudo umount /mnt/snap
sudo umount /web
sudo lvconvert --merge /dev/vgdata/websnap
sudo mount -a
```

If the origin is still in use, the merge waits until the next time the volume is activated, for example after a reboot. The snapshot disappears once the merge is finished.

## Rename volumes and groups

```bash
sudo lvrename vgdata lvweb lvsite
sudo vgrename vgdata vgstore
```

A rename changes the device paths (`/dev/vgstore/lvsite`), but not the filesystem UUID. Update any fstab line that uses the old path, then run `findmnt --verify` and `systemctl daemon-reload`. Lines that use `UUID=` keep working.

## Worked example

`/web` is full. The VG has no free space, so you add a practice disk and grow online:

```bash
df -h /web                 # 974M size, 98% used
sudo pvcreate /dev/loop6
sudo vgextend vgdata /dev/loop6
sudo lvextend -L +1G -r /dev/vgdata/lvweb
df -h /web                 # about 2G size, under 50% used
```

The filesystem stayed mounted the whole time, and the application never stopped.

## Try it

1. Continue with a practice VG that has a mounted ext4 volume (for example `vgtry/lvtry` on `/mnt/try`).
2. Attach another practice disk with `losetup`, run `pvcreate` and `vgextend` with it.
3. Run `sudo lvextend -L +500M -r` on the volume and check `df -h`.
4. Create a snapshot with `sudo lvcreate -s -L 100M -n trysnap /dev/vgtry/lvtry`, change a file in `/mnt/try`, mount the snapshot read-only on `/mnt/snap` and read the old version.
5. Clean up: unmount `/mnt/snap`, `lvremove` the snapshot, and remove the rest in order (`umount`, `lvremove`, `vgremove`, `pvremove`, `losetup -d`, delete the image files).

## Exam tips (STO)

- Use `-r` with `lvextend`. A task that says "grow the volume to 2 GB" is checked with `df`, so the filesystem must grow too.
- Watch the plus sign: `-L +1G` adds 1 GB, `-L 1G` sets the size to 1 GB.
- If a task asks you to shrink XFS, the only answer is back up, recreate and restore.
- Before removing a disk from a VG, `pvmove` it, then `vgreduce`.
- `man lvextend`, `man lvreduce` and `man lvcreate` (snapshots) have examples.

## Key terms

- **Online resize**: changing a volume's size while its filesystem stays mounted.
- **Snapshot**: a copy-on-write, point-in-time view of a logical volume.
- **Origin**: the logical volume a snapshot was taken from.
- **Merge**: rolling the origin back to the snapshot with `lvconvert --merge`.
- **pvmove**: the command that moves extents off one physical volume onto others.
