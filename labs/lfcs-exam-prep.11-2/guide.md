# Lab: Free a full disk and fix a slow service

**Goal**

Run a script that breaks node1 in two ways an exam task might describe: `/data` is almost full and the numbers do not add up, and the server is slow. You will find the deleted log that a process still holds open, free its space without rebooting, find the CPU-hungry service and cap it at 20% CPU with a systemd drop-in.

**Where and cost**

- **Environment:** your lab server node1 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- `/data` is the XFS filesystem from the storage lab. Check it on node1 with `findmnt /data`: it should show `/data` with `xfs`. The script needs about 1.4 GB free there and stops with a message if there is less.
- If `/data` is not mounted (for example, you rebuilt node1), the script uses the folder `/var/lfcs-data` on the root filesystem instead and says so. In that case, read `/var/lfcs-data` wherever this guide says `/data`.
- `lsof` is installed on Ubuntu Server. If `lsof` is not found, run `sudo apt install -y lsof`.

## Run the practice script

1. Open a shell on node1 and become root:

   ```bash
   multipass shell node1
   sudo -i
   ```

2. Create the script. Copy the whole block, from `cat` to the final `SCRIPT` line:

   ```bash
   cat > /root/make-trouble.sh <<'SCRIPT'
   #!/bin/bash
   # Practice problems: fills /data, leaks a deleted 300 MB log, starts a CPU-hungry service.
   set -euo pipefail
   DATA=/data
   if ! findmnt "$DATA" >/dev/null; then
     DATA=/var/lfcs-data
     echo "/data is not mounted: using $DATA instead."
   fi
   mkdir -p "$DATA/archive" "$DATA/app"
   avail=$(df --output=avail -m "$DATA" | tail -n 1 | tr -d ' ')
   if [ "$avail" -lt 1400 ]; then
     echo "Only ${avail} MB free in $DATA; this lab needs about 1400 MB." >&2
     exit 1
   fi
   # 1. Ordinary files that du can see (leaves about 120 MB free, at most 1500 MB).
   big=$(( avail - 420 ))
   [ "$big" -gt 1500 ] && big=1500
   fallocate -l "${big}M" "$DATA/archive/backup-full.img"
   for i in $(seq 1 20); do head -c 1M /dev/urandom > "$DATA/archive/report-$i.dat"; done
   # 2. A service that writes a 300 MB log, deletes it and keeps it open.
   cat > /usr/local/bin/lfcs-logger.sh <<EOF
   #!/bin/bash
   exec 3>"$DATA/app/app.log"
   head -c 300M /dev/zero >&3
   rm -f "$DATA/app/app.log"
   exec sleep infinity
   EOF
   chmod 755 /usr/local/bin/lfcs-logger.sh
   cat > /etc/systemd/system/lfcs-logger.service <<'EOF'
   [Unit]
   Description=LFCS practice app that leaks a deleted log

   [Service]
   ExecStart=/usr/local/bin/lfcs-logger.sh
   EOF
   # 3. A CPU-hungry service.
   cat > /etc/systemd/system/lfcs-cruncher.service <<'EOF'
   [Unit]
   Description=LFCS practice report cruncher

   [Service]
   ExecStart=/usr/bin/sha256sum /dev/zero
   EOF
   systemctl daemon-reload
   systemctl start lfcs-logger.service lfcs-cruncher.service
   sleep 5
   echo "Done. The trouble has started in $DATA."
   SCRIPT
   ```

3. Run it:

   ```bash
   bash /root/make-trouble.sh
   ```

   It takes a few seconds and ends with `Done. The trouble has started in /data.` From here on, pretend you did not read the script: work from the symptoms, as in the exam.

## Find what fills /data

1. Check how full the filesystem is:

   ```bash
   df -h /data
   ```

   `Use%` is in the 90s. Note the `Used` value.

2. Add up the files you can see:

   ```bash
   du -xh --max-depth=1 /data | sort -h
   du -sh /data
   ```

   `archive` holds almost everything and `app` is nearly empty. The `du -sh` total is about **300 MB less** than `Used` in `df`. Something is using space that has no file name.

   In a real task you would now decide whether the archive can go. Here, treat it as a backup you must keep.

3. Look for files that are deleted but still open:

   ```bash
   lsof +L1 | grep -E 'COMMAND|/data'
   ```

   One line shows `sleep`, its PID, `FD` `3w`, a `SIZE/OFF` of `314572800` (300 MB), `NLINK` `0` and the name `/data/app/app.log (deleted)`. On a mounted filesystem, `lsof +aL1 /data` gives the same result.

4. Find out which service owns that process. Replace `1234` with the PID from `lsof`:

   ```bash
   systemctl status 1234
   ```

   The first line names `lfcs-logger.service`.

## Free the space without rebooting

1. Stop the process through its service:

   ```bash
   systemctl stop lfcs-logger.service
   df -h /data
   ```

   `Used` drops by about 300 MB, and `du -sh /data` and `df` now agree. With a real application, `systemctl restart` is the usual fix, because the process reopens a fresh log. This practice service writes a new 300 MB file every time it starts, so stop it instead.

2. Know the other way. When a process must not stop, empty the open file through `/proc` with its PID and FD number (here `3`):

   ```bash
   truncate -s 0 /proc/1234/fd/3
   ```

   You don't need it now, since the process is gone.

## Find the slow service and cap its CPU

1. Find the busiest process:

   ```bash
   uptime
   nproc
   top -b -n 1 | head -12
   ```

   The load average is around 1 or higher, and `sha256sum` is at the top with `%CPU` near 100. In a narrow terminal `top` shortens the name to `sha256s+`. In interactive `top`, press **P** to sort by CPU and **q** to quit.

2. Tie it to its service:

   ```bash
   systemctl status $(pgrep -o sha256sum)
   ```

   It names `lfcs-cruncher.service`. `systemd-cgtop` shows the same service at the top of the CPU column (press **q** to quit).

3. Add a drop-in that caps the service at 20% of one CPU. `systemctl edit lfcs-cruncher.service` opens an editor for this; the commands below write the same file without an editor:

   ```bash
   mkdir -p /etc/systemd/system/lfcs-cruncher.service.d
   cat > /etc/systemd/system/lfcs-cruncher.service.d/cpu-limit.conf <<'EOF'
   [Service]
   CPUQuota=20%
   EOF
   systemctl daemon-reload
   systemctl restart lfcs-cruncher.service
   ```

4. Verify the limit:

   ```bash
   systemctl cat lfcs-cruncher.service
   systemctl show -p CPUQuotaPerSecUSec lfcs-cruncher.service
   top -b -n 2 -d 2 | grep sha256
   ```

   `systemctl cat` lists the drop-in under the unit. `systemctl show` prints `CPUQuotaPerSecUSec=200ms`: 200 ms of CPU time per second, which is 20%. The last `top` line shows the same process at about 20% CPU.

   As an alternative, `systemctl set-property lfcs-cruncher.service CPUQuota=20%` applies the limit at once and also saves it as a drop-in.

**Check your work**

```bash
df -h /data
systemctl show -p CPUQuotaPerSecUSec lfcs-cruncher.service
```

The lab is done when `df -h /data` shows the 300 MB back (used space now matches `du -sh /data`) and `systemctl show` prints `CPUQuotaPerSecUSec=200ms`.

**Clean up**

Stop and remove both practice services, the drop-in, the script and the practice files (use `/var/lfcs-data` instead of `/data` if the script used the fallback):

```bash
systemctl stop lfcs-cruncher.service lfcs-logger.service
rm -rf /etc/systemd/system/lfcs-cruncher.service.d
rm -f /etc/systemd/system/lfcs-cruncher.service /etc/systemd/system/lfcs-logger.service
rm -f /usr/local/bin/lfcs-logger.sh /root/make-trouble.sh
systemctl daemon-reload
rm -rf /data/archive /data/app
df -h /data
exit
```

`df -h /data` is back to where it was before the lab. Keep the `/data` filesystem and its fstab entry: later labs use it. `exit` takes you back to the `ubuntu` user.
