# LVM: physical volumes, volume groups and logical volumes

A server has two small disks, and an application needs one 3 GB filesystem. With plain partitions you can't join the disks, and when the filesystem fills up you can't easily make it bigger. The **Logical Volume Manager** (LVM) solves both problems, and it is the standard storage layer on RHEL-family servers and many Ubuntu installs.

## Why LVM

- **Pool disks**: several disks or partitions become one pool of space.
- **Resize online**: a volume can grow while it is mounted and in use.
- **Snapshots**: a frozen, point-in-time copy of a volume, useful before an upgrade or a backup.

## Three layers

Think of baking. **Physical volumes** are bags of flour, the **volume group** is the bowl you pour them into, and **logical volumes** are the loaves you bake from what is in the bowl.

| Layer | What it is | Create | List | Details |
|---|---|---|---|---|
| Physical volume (PV) | a disk or partition prepared for LVM | `pvcreate` | `pvs` | `pvdisplay` |
| Volume group (VG) | a pool made of one or more PVs | `vgcreate` | `vgs` | `vgdisplay` |
| Logical volume (LV) | a slice of the pool that you format and mount | `lvcreate` | `lvs` | `lvdisplay` |

A volume group divides its space into **extents**, equal-sized chunks (4 MiB by default). A logical volume is a set of extents, which is why it can grow by taking more of them from anywhere in the pool.

## Physical volumes

```bash
sudo pvcreate /dev/loop4 /dev/loop5p1
sudo pvs
```

A PV can be a whole disk (`/dev/sdb`) or a partition (`/dev/sdc1`). When you use a partition, set its type to Linux LVM (`8e` on MBR, `lvm` in fdisk on GPT). It is not required, but it tells the next administrator what the partition holds.

## A volume group

```bash
sudo vgcreate vgdata /dev/loop4 /dev/loop5p1
sudo vgcreate -s 8M vgbig /dev/sdd     # a VG with 8 MiB extents
sudo vgs
```

`vgs` shows each VG with its number of PVs and LVs, its size (`VSize`) and the free space (`VFree`). `-s` sets the extent size when the VG is created.

## Logical volumes

`lvcreate` takes a name (`-n`), a size and the VG. There are two ways to give the size:

| Option | Meaning | Example |
|---|---|---|
| `-L` | an exact size | `-L 1G`, `-L 500M` |
| `-l` | a number of extents | `-l 256` |
| `-l` with % | a share of the space | `-l 100%FREE`, `-l 50%VG` |

```bash
sudo lvcreate -n lvweb -L 1G vgdata
sudo lvcreate -n lvlogs -l 100%FREE vgdata
sudo lvs
```

`100%FREE` uses everything that is left in the VG; `50%VG` uses half of the VG's total size.

## Device paths

Each LV appears twice, as links to the same device-mapper device:

- `/dev/vgdata/lvweb`, which is easy to read and type;
- `/dev/mapper/vgdata-lvweb`, the name device-mapper uses. A hyphen inside a VG or LV name is doubled here, so `my-vg` becomes `my--vg`.

Both names are stable, so either works in commands and in `/etc/fstab`.

## Filesystem and fstab

An LV is used like a partition: make a filesystem, create the mount point, add a line to fstab and test it.

```bash
sudo mkfs.ext4 /dev/vgdata/lvweb
sudo mkdir -p /web
echo "/dev/vgdata/lvweb /web ext4 defaults,nofail 0 2" | sudo tee -a /etc/fstab
sudo findmnt --verify
sudo systemctl daemon-reload
sudo mount -a
df -h /web
```

The LV path never changes, so it is safe in fstab; `UUID=` from `blkid` works just as well.

## Removing LVM storage, in order

Take the layers down from the top:

1. `sudo umount /web`, and delete its line from `/etc/fstab`.
2. `sudo lvremove /dev/vgdata/lvweb` (it asks for confirmation; add `-y` to skip).
3. `sudo vgremove vgdata`, once it has no LVs.
4. `sudo pvremove /dev/loop4 /dev/loop5p1`.

Out of order, LVM stops you or asks first: `lvremove` and `vgremove` refuse a volume whose filesystem is still mounted, `vgremove` on a group that still holds volumes asks you to confirm removing each of them, and `pvremove` refuses a PV that still belongs to a VG.

## Worked example

Two 1 GB practice disks become one 2 GB pool with a 1.5 GB volume:

```bash
sudo pvcreate /dev/loop4 /dev/loop5
sudo vgcreate vgapp /dev/loop4 /dev/loop5
sudo lvcreate -n lvapp -L 1.5G vgapp
sudo mkfs.xfs /dev/vgapp/lvapp
```

`lvs` shows `lvapp` in `vgapp` with `LSize 1.50g`. A 1.5 GB volume can't fit on either 1 GB disk alone, so LVM spreads it across both.

## Try it

1. Make two practice disks: `sudo truncate -s 1G /tmp/a.img /tmp/b.img`, then run `sudo losetup -f --show` on each and note the names.
2. Run `pvcreate` on both, then `vgcreate vgtry` with both.
3. Create `lvtry` with `-l 100%FREE`, run `sudo lvs`, and compare `LSize` with `VSize` in `sudo vgs`.
4. Make ext4 on `/dev/vgtry/lvtry`, mount it on `/mnt/try` and check `df -h /mnt/try`.
5. Run `ls -l /dev/mapper/` and find `vgtry-lvtry`.
6. Clean up in order: `umount`, `lvremove`, `vgremove`, `pvremove`, then `losetup -d` both devices and delete the two image files.

## Exam tips (STO)

- Read the size unit in the task. `-L 1G` is an exact size; `-l 100%FREE` means "whatever is left", and a task may ask for either.
- Check the names twice: a VG or LV with the wrong name usually scores nothing, even if it works.
- After creating a volume, finish the job: filesystem, mount point, fstab line, `mount -a` and `df -h`.
- `man lvm` lists every command, and `man lvcreate` has examples of both size options.

## Key terms

- **Physical volume (PV)**: a disk or partition prepared for LVM with `pvcreate`.
- **Volume group (VG)**: a pool of space made from one or more PVs.
- **Logical volume (LV)**: a slice of a VG that holds a filesystem.
- **Extent**: the fixed-size chunk that a VG divides its space into.
- **Device mapper**: the kernel feature that presents each LV as a block device.
