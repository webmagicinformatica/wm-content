# Partitions with fdisk, gdisk and parted: MBR and GPT

A task says: "Create a 500 MB partition on the second disk of node1 for a new filesystem." You run `lsblk`, see a disk with no partitions, and now you have to pick a tool, a partition table type and a partition type, and make the kernel see the result without a reboot. Each of these steps takes a minute once you know the commands.

## Block devices and their names

A **block device** is a disk-like device that the kernel reads and writes in blocks. Linux names it after the driver that found it:

| Name | What it usually is |
|---|---|
| `/dev/sda`, `/dev/sdb` | SATA, SAS, USB or SCSI disks; partitions are `sda1`, `sda2` |
| `/dev/vda`, `/dev/vdb` | virtio disks in many virtual machines; partitions are `vda1` |
| `/dev/nvme0n1` | the first NVMe disk; partitions add `p`: `nvme0n1p1` |
| `/dev/loop0` | a **loop device**: a file used as if it were a disk; partitions are `loop0p1` |

`lsblk` shows them as a tree with sizes, types and mount points. Always run it first, so you change the right disk.

## Practise safely with a loop device

You don't need a spare disk to practise. A file can act as one:

```bash
sudo mkdir -p /var/lib/lfcs-disks
sudo truncate -s 2G /var/lib/lfcs-disks/disk1.img
sudo losetup -fP --show /var/lib/lfcs-disks/disk1.img
```

`truncate -s 2G` makes a 2 GB **sparse** file: it uses almost no real space until you write to it. `losetup -f` picks the first free loop device, `-P` tells the kernel to scan it for partitions, and `--show` prints the name it chose, for example `/dev/loop3`. `losetup -l` lists attached files, and `losetup -d /dev/loop3` detaches one. A loop device is gone after a reboot unless something attaches it again.

## MBR or GPT

The **partition table** at the start of the disk records where each partition begins and ends. There are two kinds.

| | MBR (also called msdos or dos) | GPT |
|---|---|---|
| Disk size | up to 2 TiB with 512-byte sectors | far beyond any current disk |
| Partitions | 4 primary, or 3 primary plus 1 extended holding logical partitions | 128 by default, all equal |
| Safety | one copy of the table | a backup table at the end of the disk, and checksums |
| Boot | legacy BIOS | UEFI firmware (and BIOS with a small boot partition) |

Choose **GPT** for new disks unless a task asks for MBR, or the machine boots with a legacy BIOS from that disk.

## fdisk: the interactive tool

`fdisk` (from util-linux) handles both MBR and GPT. Start it with the disk, not a partition: `sudo fdisk /dev/loop3`. Nothing is written until you press `w`, so `q` always lets you leave safely.

| Key | Action |
|---|---|
| `m` | help |
| `p` | print the current table |
| `g` / `o` | create a new empty GPT / MBR table |
| `n` | new partition (number, first sector, last sector or `+500M`) |
| `t` | change a partition's type |
| `d` | delete a partition |
| `w` / `q` | write and quit / quit without saving |

The **partition type** is a label that tells tools what the partition holds. On MBR it is a hex code: `83` Linux, `8e` Linux LVM, `82` Linux swap. On GPT it is a long GUID, but current fdisk accepts aliases such as `linux`, `lvm` and `swap`; press `L` at the prompt to list them all.

## gdisk: GPT only

`gdisk` looks and feels like fdisk but works only with GPT. Its type codes are four hex digits: `8300` Linux filesystem, `8e00` Linux LVM and `8200` Linux swap. It uses the same keys (`n`, `p`, `t`, `d`, `w`). Install the `gdisk` package if it is missing.

## parted: one command, no questions

`parted` can be interactive, but with `-s` (script mode) it runs a whole job from one command line, which is handy in scripts and quick in an exam:

```bash
sudo parted -s /dev/loop3 mklabel gpt
sudo parted -s /dev/loop3 mkpart data ext4 1MiB 1GiB
sudo parted -s /dev/loop3 mkpart pool 1GiB 100%
sudo parted -s /dev/loop3 set 2 lvm on
sudo parted -s /dev/loop3 print
```

On GPT the first word after `mkpart` is the partition's **name**; on an MBR (`msdos`) table it is `primary`, `extended` or `logical` instead. Starting at `1MiB` keeps the partition aligned. Be careful: unlike fdisk, **parted writes each change at once**, and `mklabel` wipes the existing table straight away.

## Seeing the new partitions

The kernel keeps its own copy of the partition table. fdisk and parted ask it to re-read the table when they finish, but if the disk is in use the kernel may keep the old view. Then run:

```bash
sudo partprobe /dev/loop3
lsblk /dev/loop3
```

`partprobe` asks the kernel to read the table again, and `lsblk` should now show the new partitions. A reboot is not needed.

## Worked example: two partitions with fdisk

On the loop device from above, make a 500 MB Linux partition and an LVM partition on the rest:

```text
$ sudo fdisk /dev/loop3
Command (m for help): g
Command (m for help): n
Partition number (1-128, default 1): <Enter>
First sector (2048-4194270, default 2048): <Enter>
Last sector, +/-sectors or +/-size{K,M,G,T,P} ...: +500M
Command (m for help): n
Partition number (2-128, default 2): <Enter>
First sector ...: <Enter>
Last sector ...: <Enter>
Command (m for help): t
Partition number (1,2, default 2): 2
Partition type or alias (type L to list all): lvm
Command (m for help): w
```

`lsblk /dev/loop3` now shows `loop3p1` at 500M and `loop3p2` at about 1.5G. `sudo fdisk -l /dev/loop3` shows the types: "Linux filesystem" and "Linux LVM".

## Try it

1. Create and attach a practice disk: `sudo truncate -s 2G /tmp/p.img` and `sudo losetup -fP --show /tmp/p.img`. Note the device name.
2. Run `lsblk` and find the new loop device with no partitions.
3. Use `fdisk` as in the worked example to create a GPT table and two partitions.
4. Run `sudo partprobe` on the device and `lsblk` again to see both partitions.
5. Wipe it and repeat with parted: `sudo parted -s` on the device with `mklabel msdos`, then `mkpart primary 1MiB 50%`, then `print`.
6. Clean up: `sudo losetup -d` on the device, then `sudo rm /tmp/p.img`.

## Exam tips (STO)

- Run `lsblk` before and after every change, and read the disk name in the task twice. Partitioning the wrong disk is the most expensive mistake you can make.
- Remember the fdisk flow: `n`, accept defaults, give the size as `+500M`, set the type with `t`, then `w`. Without `w`, nothing happened.
- If the task names a partition type (LVM or swap), set it: the grader may check it with `lsblk -o NAME,PARTTYPENAME` or `fdisk -l`.
- When a new partition does not appear, run `partprobe` before anything else.
- The syntax is in `man fdisk`, `man parted` and `man gdisk`, all available during the exam.

## Key terms

- **Block device**: a disk-like device read and written in blocks, such as `/dev/sda` or `/dev/loop0`.
- **Partition table**: the map at the start of a disk that lists its partitions, either MBR or GPT.
- **Partition type**: a code or GUID that says what a partition holds, such as Linux, Linux LVM or swap.
- **Loop device**: a block device backed by a file, attached with `losetup`.
- **Sparse file**: a file whose empty parts use no disk space until written.
