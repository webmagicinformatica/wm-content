# Scenario: a server is slow, out of disk or out of memory

"A Linux server is slow and the app on it keeps failing. You can log in. What do you check?" Interviewers love this question because the answer is a sequence of standard commands, and they can hear at once whether you have used them. Most cases come down to four resources: **CPU**, **disk space**, **memory** and **disk I/O** (how fast the disk reads and writes).

## First look: load and the busiest processes

Start with two commands that take seconds.

```bash
uptime
nproc
```

`uptime` prints three **load averages**: the average number of processes running or waiting over the last 1, 5 and 15 minutes. On Linux this includes processes waiting for the disk. Compare the numbers with the CPU count from `nproc`. A load of 4 on a 4-CPU server is busy but coping; a load of 20 on the same server means work is queuing. The three numbers also show the trend: a 1-minute value far above the 15-minute value means the problem is new.

Then run `top` (or `htop` if it is installed). Press `P` to sort by CPU and `M` to sort by memory. You see which process uses the most, and the summary line at the top shows overall CPU use, including `wa`, which comes up again below.

## Disk full

Symptoms: writes fail, logs stop, databases refuse to start, errors say "No space left on device".

```bash
df -h
sudo du -sh /var/* | sort -h
```

- `df -h` shows each filesystem's size, used space and use percentage. Find the one at or near 100%.
- `du -sh` shows how much space each folder uses. Sort the output, then repeat one level deeper inside the biggest folder until you find what grew.

The usual suspects are **logs** (`/var/log`, or an app writing its own log files), old releases, backups, container images and temporary files.

**Clean up safely.** Delete old, rotated log files you no longer need, or move them somewhere else. For a log file that a process is still writing, **truncate** it instead of deleting it:

```bash
sudo truncate -s 0 /var/log/myapp/app.log
```

### The deleted-file trap

Sometimes `df` says the disk is full but `du` adds up to much less. The usual reason: someone deleted a big file while a process still had it open. The name is gone, so `du` no longer counts it, but the space is only freed when the process closes the file. Find these files with:

```bash
sudo lsof +L1
```

It lists open files with a link count below one, which means deleted. The fix is to restart or reload the process that holds the file. Then the space comes back.

### Inode exhaustion

Each file uses one **inode**, a small record that the filesystem keeps for it. On many common filesystems, such as ext4, the number of inodes is fixed when the filesystem is created. Millions of tiny files (cache entries, session files, a mail queue) can use them all while plenty of space is free. Writes fail with "No space left on device" even though `df -h` shows free space.

```bash
df -i
sudo du --inodes -s /var/* | sort -n
```

`df -i` shows inode use per filesystem. If `IUse%` is 100%, find the folder with the most files and remove the ones you don't need.

## Memory pressure

```bash
free -h
```

Look at the `available` column, not `free`: Linux uses spare memory as a disk cache and gives it back when programs need it. Heavy **swap** use (memory moved to disk) makes everything slow.

When memory runs out completely, the kernel's **OOM killer** (out of memory) ends a process to save the system. The app seems to "crash for no reason". Look for it in the kernel log:

```bash
sudo dmesg -T | grep -i -E "out of memory|killed process"
journalctl -k | grep -i -E "out of memory|killed process"
```

A line such as `Out of memory: Killed process 2314 (python3)` tells you which process was killed. The fix might be a memory leak in the app, a limit that is too low, too many worker processes, or a server that is simply too small.

## Slow disk and I/O waits

High load with low CPU use often means processes are waiting for the disk. In `top`, the `wa` value is the share of time the CPU sat idle waiting for I/O. For detail per disk:

```bash
iostat -x 1 3
```

`iostat` comes in the `sysstat` package. High `%util` and long wait times (`r_await`, `w_await`) show a disk that can't keep up. Causes include a noisy batch job, heavy logging, swapping, or a cloud disk with too little performance for the workload.

## Worked example

An app server returns errors and the team says it is "slow".

1. `uptime` shows load 9 on a 2-CPU server, and `top` shows CPU mostly idle with a high `wa`. Processes are waiting for the disk.
2. `df -h` shows `/` at 100%. `sudo du -sh /var/* | sort -h` points to `/var/log`, and one level deeper an app log has grown to tens of gigabytes because debug logging was left on.
3. **Mitigate:** truncate the active log, delete old rotated copies, and the app recovers.
4. **Root cause:** debug logging enabled in production, with no log rotation for the app's own log.
5. **Prevent:** a `logrotate` rule for the app's log, debug logging off by default, and alerts on disk use (for example above 80%) and on memory.

## Try it

1. In a Linux terminal (a GitHub Codespace works), run `uptime` and `nproc` and compare the load with the CPU count.
2. Run `top`, press `M` to sort by memory, find the `wa` value, then press `q`.
3. Run `df -h` and `df -i` and note the use of your home folder's filesystem.
4. Run `free -h` and read the `available` column.
5. Run `du -sh ~/* 2>/dev/null | sort -h` to see your largest folders.
6. Nothing to clean up: these commands only read.

## Common mistakes

- Deleting a log file that a process still writes, then wondering why `df` doesn't change. Truncate it, or restart the process.
- Reading the `free` column instead of `available` and deciding memory is full.
- Judging load averages without comparing them with the CPU count.
- Missing inode exhaustion because `df -h` shows free space.
- Fixing the full disk once without adding log rotation and an alert, so it happens again.

## Key terms

- **Load average:** the average number of processes running or waiting, over 1, 5 and 15 minutes.
- **Inode:** the record a filesystem keeps for each file; running out stops new files being created.
- **OOM killer:** the kernel feature that ends a process when memory runs out.
- **Swap:** disk space used as extra memory; much slower than RAM.
- **I/O wait (`wa`):** CPU time spent idle while waiting for disk reads or writes.
- **Log rotation:** renaming, compressing and deleting old logs on a schedule, for example with `logrotate`.
