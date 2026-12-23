# Swap: partitions, swap files and priority

A small server with 2 GB of memory runs a database and a build job at the same time. Memory runs out, and the kernel's out-of-memory killer stops the database. A little **swap** space would have given the system room to breathe. Adding swap is a short, common exam task: create it, turn it on, make it permanent and prove it.

## What swap is for

**Swap** is disk space the kernel uses as overflow for memory. When memory is short, it moves pages that haven't been used for a while out to swap, and brings them back when they are needed. Disk is far slower than memory, so swap is a safety margin, not extra speed. A server that swaps constantly needs more memory.

Check what you have:

```text
$ swapon --show
NAME      TYPE  SIZE USED PRIO
/dev/dm-2 partition 1G   0B   -2

$ free -h
               total        used        free      shared  buff/cache   available
Mem:           1.9Gi       410Mi       1.1Gi       1.0Mi       520Mi       1.5Gi
Swap:          1.0Gi          0B       1.0Gi
```

`swapon --show` lists each swap area with its type, size, use and priority. No output means no swap. `free -h` shows the totals for memory and swap.

## Swap on a partition or a logical volume

Swap can live on a partition (type Linux swap: `82` on MBR, `swap` in fdisk on GPT) or on a logical volume:

```bash
sudo lvcreate -n lvswap -L 1G vgdata
sudo mkswap /dev/vgdata/lvswap
sudo swapon /dev/vgdata/lvswap
swapon --show
```

`mkswap` writes a swap signature (and a UUID) to the device, the way `mkfs` writes a filesystem. `swapon` starts using it now, but only until the next reboot.

## Swap in a file

A swap file needs no free partition or volume group, which makes it the quickest option:

```bash
sudo fallocate -l 1G /swapfile      # or: sudo dd if=/dev/zero of=/swapfile bs=1M count=1024
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

- `fallocate` reserves the space instantly. `dd` writes real zeros, which is slower but works on every filesystem.
- `chmod 600` lets only root read the file. Swap can contain any memory, including passwords, and `swapon` warns about insecure permissions.
- The file must not be sparse, so don't create it with `truncate`.

## Make it permanent in /etc/fstab

Swap lines use `none` (or `swap`) as the mount point and `swap` as the type:

```text
/swapfile                                  none  swap  defaults        0 0
UUID=0c2e5a7f-3b91-4d8e-a6f4-91d2b7c4e310  none  swap  defaults,pri=10 0 0
```

- A swap file is named by its path. A partition or LV is best named by the UUID that `mkswap` printed (or `blkid` shows).
- `pri=` sets the **priority**, up to 32767. The kernel uses higher-priority swap first, and spreads pages across areas that share the same priority. Swap without `pri=` gets a negative priority, so it is used last.

Test the line without a reboot:

```bash
sudo findmnt --verify
sudo swapon -a           # turns on every swap line in fstab
swapon --show
```

`swapon -a` gives an error for a bad line, which is much better than finding out at boot.

## How eager the kernel is: vm.swappiness

The kernel setting `vm.swappiness` (0 to 200; the kernel default is 60, though tuning tools may change it) controls how readily the kernel swaps compared with dropping file cache. Lower values keep more application memory in RAM.

```bash
sysctl vm.swappiness                     # read it
sudo sysctl -w vm.swappiness=10          # change it now
echo "vm.swappiness = 10" | sudo tee /etc/sysctl.d/90-swappiness.conf
sudo sysctl --system                     # load the files, as at boot
```

`sysctl -w` lasts until a reboot. The file in `/etc/sysctl.d/` makes it permanent.

## Which kind to choose

| Kind | Good for | Note |
|---|---|---|
| Partition | a fixed layout planned at install time | can't be resized easily |
| Logical volume | servers that use LVM | can be grown with `swapoff`, `lvextend`, `mkswap`, `swapon` |
| Swap file | adding swap quickly to a running server | needs no free disk space outside a filesystem |

All three behave the same once they are on, and you can mix them.

## Removing swap

Turn it off before you delete anything:

```bash
sudo swapoff /swapfile
sudo sed -i '\|^/swapfile |d' /etc/fstab
sudo rm /swapfile
```

`swapoff` moves the pages in that area back into memory, so it needs enough free memory and can take a moment. Deleting the fstab line matters: a missing swap file in fstab gives errors at boot.

## Worked example

Add a 1 GB swap file with priority 10 and check it:

```bash
free -h                                  # Swap: 0B
sudo fallocate -l 1G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
echo "/swapfile none swap defaults,pri=10 0 0" | sudo tee -a /etc/fstab
sudo swapon -a
swapon --show                            # /swapfile file 1024M 0B 10
free -h                                  # Swap: 1.0Gi
```

Because the line went into fstab first, `swapon -a` both turns the swap on and proves the fstab line works.

## Try it

1. Run `swapon --show` and `free -h` and note your swap.
2. Create a 256 MB swap file `/swaptest` with `fallocate`, `chmod 600` and `mkswap`.
3. Add `/swaptest none swap defaults,pri=5 0 0` to `/etc/fstab`, then run `sudo swapon -a` and `swapon --show`.
4. Read `vm.swappiness` with `sysctl`.
5. Clean up: `sudo swapoff /swaptest`, delete its line from `/etc/fstab`, and `sudo rm /swaptest`.

## Exam tips (STO)

- A swap task is checked after a reboot: always add the fstab line and test it with `swapon -a`.
- Remember the order for a file: `fallocate`, `chmod 600`, `mkswap`, then `swapon`.
- If the task gives a priority, put `pri=` in the fstab options and check the `PRIO` column.
- `swapoff` before removing swap, then delete the fstab line.
- The syntax is in `man swapon`, `man mkswap` and `man 5 fstab`.

## Key terms

- **Swap**: disk space used as overflow for memory.
- **mkswap**: the command that prepares a device or file as swap.
- **Swap priority**: a number that decides which swap area the kernel uses first.
- **vm.swappiness**: the kernel setting for how readily it swaps.
- **Out-of-memory killer**: the kernel feature that stops a process when memory runs out.
