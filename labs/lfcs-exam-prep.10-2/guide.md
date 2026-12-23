# Lab: Attach a remote disk with NBD and measure its I/O

**Goal**

Export a 500 MB file on node1 as a network block device named `disk1`, connect it on node2 as `/dev/nbd0`, format and mount it on `/mnt/nbd`, then write 200 MB to it while `iostat` watches, and record the device's `%util` and await figures in `/root/io.txt`.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Both servers are running and reach each other by name.
- You will need **two terminals on node2** for one step: open a second terminal window on your computer when you get there.
- The NBD packages come from Ubuntu's universe repository, which the Multipass images enable by default. NBD uses TCP port 10809; ufw is inactive on the Multipass images, so nothing blocks it.

## Export disk1 on node1

1. Connect to node1, become root and install the server:

   ```bash
   multipass shell node1
   sudo -i
   apt install -y nbd-server
   ```

2. Create the 500 MB image and give it to the `nbd` user that the package created (the server runs as that user):

   ```bash
   mkdir -p /srv/nbd
   truncate -s 500M /srv/nbd/disk1.img
   chown nbd:nbd /srv/nbd/disk1.img
   ls -l /srv/nbd
   ```

   `ls -l` shows `disk1.img`, owned by `nbd nbd`, size `524288000`.

3. Write the server configuration. The `[generic]` section configures the server; each other section is one export, and its name is the export name:

   ```bash
   cat > /etc/nbd-server/config <<'EOF'
   [generic]
       user = nbd
       group = nbd
       allowlist = true

   [disk1]
       exportname = /srv/nbd/disk1.img
   EOF
   ```

   `allowlist = true` lets clients list the exports. The options are described in `man 5 nbd-server`.

4. Restart the server and check that it listens:

   ```bash
   systemctl restart nbd-server
   ss -tlnp | grep 10809
   ```

   `ss` shows `nbd-server` listening on port 10809. If it shows nothing, `journalctl -u nbd-server -n 20` names the problem in the configuration.

5. `exit` twice to leave node1.

## Connect, format and mount on node2

1. Connect to node2, become root, install the client tools and `sysstat` (for `iostat`), and load the kernel module:

   ```bash
   multipass shell node2
   sudo -i
   DEBIAN_FRONTEND=noninteractive apt install -y nbd-client sysstat
   modprobe nbd
   ls /dev/nbd0
   ```

   `ls` prints `/dev/nbd0`. If `modprobe` says `Module nbd not found`, install the extra kernel modules for your running kernel with `apt install -y linux-modules-extra-$(uname -r)` and run `modprobe nbd` again.

2. List node1's exports, then connect `/dev/nbd0` to `disk1`:

   ```bash
   nbd-client -l node1
   nbd-client node1 /dev/nbd0 -N disk1
   lsblk /dev/nbd0
   ```

   `nbd-client -l` lists `disk1`. The connect command reports the export's size and that it connected. `lsblk` shows `nbd0` as a `disk` of `500M`. (`-N` names the export; `man nbd-client` shows it can also come before the host.)

3. Make ext4 on the new disk and mount it:

   ```bash
   mkfs.ext4 /dev/nbd0
   mkdir -p /mnt/nbd
   mount /dev/nbd0 /mnt/nbd
   df -h /mnt/nbd
   ```

   `df -h` shows `/dev/nbd0`, a little smaller than 500M after the filesystem overhead, mounted on `/mnt/nbd`. Every block of it lives in `/srv/nbd/disk1.img` on node1.

## Write 200 MB and watch iostat

1. In this first node2 terminal, start `iostat` for the NBD device only, one report per second for 30 seconds, and save its output in `/root/io.txt`:

   ```bash
   iostat -dxz nbd0 1 30 | tee /root/io.txt
   ```

   `-d` shows only devices, `-x` the extended columns and `-z` hides intervals with no activity. Leave it running.

2. Open a **second terminal** on your computer, connect to node2 and run the write test. `oflag=direct` skips the page cache, so the writes go straight to the device:

   ```bash
   multipass shell node2
   sudo dd if=/dev/zero of=/mnt/nbd/test.bin bs=1M count=200 oflag=direct status=progress
   ```

   `dd` ends with `209715200 bytes (210 MB, 200 MiB) copied`, the time taken and the speed.

3. Watch the first terminal while `dd` runs. The `nbd0` lines show `w/s` and `wkB/s` well above zero, a `w_await` in milliseconds and a high `%util`. When `iostat` finishes, close the second terminal with `exit`.

## Note the figures in /root/io.txt

1. In the first terminal, find the busiest interval in the saved output:

   ```bash
   grep nbd0 /root/io.txt
   ```

   Each line is one second. Current sysstat versions show the write await as `w_await` (older guides call the column `await`) and the busy time as `%util`, the last column.

2. Add a one-line summary with your own numbers (the values below are only an example):

   ```bash
   echo "nbd0 during dd: %util 98.5, w_await 9.6 ms" >> /root/io.txt
   tail -n 1 /root/io.txt
   ```

   A `%util` near 100 means the device was busy for the whole interval. A high `w_await` shows that each write had to wait for its round trip over the network to node1.

## Check your work

On node2 as root:

```bash
lsblk /dev/nbd0
cat /root/io.txt
```

- `lsblk` shows `nbd0` with `/mnt/nbd` as its mount point.
- `/root/io.txt` holds the `iostat` reports for `nbd0` and your summary line with `%util` and `w_await`.

That is the lab's done-when check.

## Clean up

1. On node2, unmount first, then disconnect the device:

   ```bash
   umount /mnt/nbd
   nbd-client -d /dev/nbd0
   lsblk /dev/nbd0
   ```

   After the disconnect, `lsblk` shows `nbd0` with size `0B` or no mount point. Keep `/root/io.txt`. `exit` twice.

2. On node1, stop the server, keep it from starting at boot without its image, and delete the image file:

   ```bash
   multipass shell node1
   sudo systemctl stop nbd-server
   sudo systemctl disable nbd-server
   sudo rm /srv/nbd/disk1.img
   ```

   `systemctl is-active nbd-server` now prints `inactive`. The export, autofs setup and LVM volumes from earlier labs stay in place.
