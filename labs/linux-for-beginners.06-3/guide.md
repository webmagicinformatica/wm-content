# Lab: Check disk, memory and load on your server

**Goal**

You will check `web01`'s free disk space and find its biggest folders, see how its disk is laid out and mounted, read its load, memory and logs, and save a five-command health check to `~/health.txt`.

**Where and cost**

- **Environment:** your Ubuntu server `web01` in Multipass, on your computer.
- **Time:** about 12 minutes.
- **Cost:** free.

**Before you start**

- Complete **Lab: Run nginx as a service and read its logs** first.
- Continue on `web01` from the previous lab. If it is stopped, run `multipass start web01`, then `multipass shell web01`.
- Nothing in this lab changes the server; you only read it.

## Free space and the biggest folders

1. Check free space on every filesystem:

   ```bash
   df -h
   ```

   Find the line whose **Mounted on** column is `/`. That is the root filesystem on your 10 GB disk. **Use%** is probably between 20% and 40%. You also see small `tmpfs` lines: these live in memory, not on the disk.
2. Check inodes on the root filesystem:

   ```bash
   df -i /
   ```

   **IUse%** is low, usually a few percent.
3. Find the biggest folders under `/var`, biggest at the bottom:

   ```bash
   sudo du -h --max-depth=1 /var | sort -h
   ```

   The last line is `/var` itself, the total. Just above it are the biggest folders, often `/var/lib` (package and snap data) and `/var/cache` or `/var/log`.
4. Step one level down into the biggest folder. If it was `/var/lib`, run:

   ```bash
   sudo du -h --max-depth=1 /var/lib | sort -h | tail -n 5
   ```

   You see the five biggest folders inside it. This is how you narrow down a full disk.
5. Check the size of the logs and the systemd journal:

   ```bash
   sudo du -sh /var/log
   sudo journalctl --disk-usage
   ```

   `du` prints one total, and `journalctl` says how much space the archived and active journal files take up.

## Disks and mounts

1. List the disks and partitions:

   ```bash
   lsblk
   ```

   You see one disk of about 10 GB. Its name depends on your computer: often `sda` or `vda`. Below it are its partitions (`TYPE` is `part`). The biggest one is mounted on `/`, and small ones on `/boot` or `/boot/efi`. You may also see `loop` devices: these are snap packages, each mounted from a file.
2. Show how the root filesystem is mounted:

   ```bash
   findmnt /
   ```

   It prints the **TARGET** `/`, the **SOURCE** partition, the **FSTYPE** (usually `ext4`) and the mount **OPTIONS**.
3. Read the boot-time mount list:

   ```bash
   cat /etc/fstab
   ```

   On an Ubuntu cloud image the lines usually start with `LABEL=`, such as `LABEL=cloudimg-rootfs`, instead of `UUID=`. Both are stable names that don't depend on the device name. Run `sudo blkid` to see each filesystem's UUID and label.

## Load, memory and logs

1. Compare the load with the number of CPUs:

   ```bash
   nproc
   uptime
   ```

   `nproc` prints `1` unless you gave the server more CPUs. The three load averages should be well below that number on an idle server, such as `0.05`.
2. Check memory:

   ```bash
   free -h
   ```

   **total** is a little under 2 GB. Find **available**: on a quiet server it is most of the total. **Swap** shows `0B`, because cloud images have no swap by default.
3. Watch the CPU for five seconds:

   ```bash
   vmstat 1 5
   ```

   Ignore the first line. In the others, `id` (idle) is high, often above 90, and `wa` (iowait) is close to 0.
4. Read the last lines of the system log:

   ```bash
   ls /var/log
   sudo journalctl -n 20 --no-pager
   ```

   `ls` shows the log files and folders, including `nginx/`. The journal shows the 20 most recent system messages. If `/var/log/syslog` exists on your server, `sudo tail -n 20 /var/log/syslog` shows similar lines.
5. Look for errors since the last boot:

   ```bash
   sudo journalctl -p err -b --no-pager | tail -n 10
   ```

   On a healthy new server there are few or none. If it prints `-- No entries --`, there were no errors.

## Save a five-command health check

1. Paste this whole block into the terminal and press Enter. It runs the five checks and writes everything to `~/health.txt`:

   ```bash
   {
     echo "== Health check: $(hostname) at $(date)"
     echo "-- 1. Load and CPUs"
     nproc
     uptime
     echo "-- 2. Memory"
     free -h
     echo "-- 3. Disk"
     df -h /
     echo "-- 4. CPU right now"
     vmstat 1 3
     echo "-- 5. Recent errors"
     sudo journalctl -p err -b --no-pager | tail -n 10
   } > ~/health.txt
   ```

   It takes about three seconds, because `vmstat` samples once per second, and prints nothing.
2. Read the result:

   ```bash
   cat ~/health.txt
   ```

   You see five sections, each with its heading. Write one line for yourself under each: is it healthy?

**Check your work**

`cat ~/health.txt` shows the load and CPU count, the memory table, the disk line for `/`, the `vmstat` lines and the recent errors (or `-- No entries --`).

**Clean up**

Nothing to clean up. Keep `~/health.txt` if you like: the scripting labs build a better report. Leave the server with `exit`, and stop it with `multipass stop web01` if you want to free your computer's memory.
