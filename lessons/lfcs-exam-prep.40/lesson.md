# Out of disk space: du, df, inodes and deleted files still open

A deploy fails with "No space left on device". You delete a large old log, run `df -h` again, and the disk is still 100% full. Or `df -h` says there is plenty of space, and the error keeps coming. Both happen, and both have clear causes. This is the order to work through them.

## Space and inodes: `df -h` and `df -i`

```bash
df -h          # space per filesystem
df -i          # inodes per filesystem
```

`df -h` shows size, used and available space for each mounted filesystem, and `Use%`. A file needs two things: **blocks** for its data and an **inode**, the record that holds its owner, permissions and where its blocks are. ext4 creates a fixed number of inodes when the filesystem is made. If a program writes millions of tiny files, `df -i` can reach `IUse% 100%` while `df -h` still shows free space, and every new file fails with "No space left on device". XFS allocates inodes as it needs them, so this is rarer there.

To find the directory with the most files, count inodes with `du`:

```bash
sudo du --inodes -x --max-depth=1 /var | sort -n | tail -5
```

Then remove what is not needed (old sessions, cache files, mail queues) or fix the program that creates them.

## Finding the big directories: `du`

`df` tells you **which** filesystem is full. `du` walks the directories to find **what** fills it:

```bash
sudo du -xh --max-depth=1 / 2>/dev/null | sort -h
```

- `-x` stays on one filesystem, so other mounts such as `/data` or `/proc` are not counted.
- `--max-depth=1` gives one line per top-level directory.
- `sort -h` sorts human-readable sizes, so the biggest comes last.

Repeat on the biggest directory until you reach the files. `ncdu -x /` (install the `ncdu` package) does the same in an interactive screen where you can browse with the arrow keys.

## The usual suspects: logs, journals and caches

```bash
journalctl --disk-usage
sudo journalctl --vacuum-size=200M
```

`--vacuum-size` deletes the oldest archived journal files until the journal is under the given size; `--vacuum-time=2weeks` works by age. To keep it small for good, set `SystemMaxUse=` in `/etc/systemd/journald.conf` (or a drop-in in `/etc/systemd/journald.conf.d/`) and restart `systemd-journald`.

Classic log files are rotated by **logrotate**, configured in `/etc/logrotate.conf` and `/etc/logrotate.d/`. `logrotate -d /etc/logrotate.d/nginx` shows what it would do without doing it. A log that grows without limit usually has no rule there.

Package caches are safe to clear: `apt clean` on Ubuntu, `dnf clean all` on RHEL-family systems.

## Deleted but still open

If a process has a file open, deleting the file removes only its name. The data stays on disk until the last process closes it. That is why `df` can show 100% while `du`, which only sees names, adds up to much less.

```bash
sudo lsof +L1
```

`+L1` lists open files with a link count below 1, that is, files with no name left. The output shows the command, the PID, the file descriptor (`FD`, such as `3w`), the size and the old path followed by `(deleted)`. `sudo lsof | grep deleted` finds the same files more slowly.

To get the space back:

- **Restart or stop the process**, usually through its service: `systemctl restart nginx`. The process closes the file and the kernel frees the blocks.
- If you cannot restart it, **truncate** the open file through `/proc`, using the PID and the FD number from `lsof`:

```bash
sudo truncate -s 0 /proc/2345/fd/3
```

The lesson for next time: to empty a busy log, truncate it (`truncate -s 0 file` or `: > file`) instead of deleting it.

## Reserved blocks on ext4

ext4 keeps a share of each filesystem (5% by default) for root, so the system can still write logs when users fill the disk. That is why `Used` plus `Avail` can be less than `Size`. See it with `sudo tune2fs -l /dev/vdb1 | grep -i reserved`. On a large data disk you can lower it with `sudo tune2fs -m 1 /dev/vdb1`. XFS has no such setting.

## Files hidden under a mount point

If files were written into `/data` while nothing was mounted there, and a disk was mounted on top later, those files still use space on the root filesystem, but `du /data` cannot see them. To look underneath, bind-mount the root filesystem somewhere else:

```bash
sudo mkdir -p /mnt/rootfs
sudo mount --bind / /mnt/rootfs
sudo du -sh /mnt/rootfs/data
sudo umount /mnt/rootfs
```

## Worked example

`df -h /data` shows 95% used, but `du -sh /data` reports 300 MB less than `df`. `sudo lsof +L1` shows `sleep` with PID 2345 holding `/data/app/app.log (deleted)` with a size of 300 MB. `systemctl status 2345` names the service. After `systemctl restart` of that service, `df -h /data` drops by 300 MB.

## Try it

1. Run `df -h` and `df -i` and note the fullest filesystem for each.
2. Run `sudo du -xh --max-depth=1 /var 2>/dev/null | sort -h`.
3. Create an open, deleted file: `bash -c 'exec 3>/tmp/held.log; head -c 50M /dev/zero >&3; rm /tmp/held.log; sleep 600' &`
4. Find it with `sudo lsof +L1 | grep held`.
5. Clean up: `pkill -f "sleep 600"`, then check that `lsof +L1` no longer lists it.

## Exam tips

- When `df` and `du` disagree, check `lsof +L1` before deleting anything else. (EC)
- "No space left" with free space in `df -h` means checking `df -i`. (EC)
- Use `du -x` so other mounted filesystems do not confuse the totals. (EC)
- Make the fix last: a logrotate rule or `SystemMaxUse=`, not only a one-off clean-up. (EC)

## Key terms

- **Inode**: the record that holds a file's metadata; each file needs one.
- **Link count**: how many names point to an inode; a deleted file has 0.
- **Deleted open file**: a file with no name whose blocks stay in use until the last process closes it.
- **Reserved blocks**: the share of an ext4 filesystem kept for root.
- **logrotate**: the tool that rotates, compresses and removes old log files.
