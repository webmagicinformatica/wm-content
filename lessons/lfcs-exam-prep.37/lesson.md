# Monitor storage performance: iostat, iotop and finding the slow disk

Users say the server is slow, yet `top` shows the CPUs mostly idle. Look again at the `%Cpu(s)` line: the `wa` value is high. **iowait** is time the CPUs sat idle while waiting for disk I/O. Something is waiting on a disk, and your job is to find out which disk and which process.

## The symptoms

- A high `wa` value in `top`, or a high `wa` column in `vmstat`.
- A load average that is high while the CPUs are idle: processes waiting for disk I/O count toward the load.
- Long **await** times in `iostat`: each request takes many milliseconds to complete.

## iostat: which disk

`iostat` comes from the **sysstat** package (`sudo apt install sysstat` or `sudo dnf install sysstat`). The extended view, refreshed every 2 seconds, is the one to know:

```bash
iostat -xz 2
```

`-x` shows extended statistics, `-z` hides devices with no activity, and `2` repeats every 2 seconds (press Ctrl+C to stop). **Ignore the first report**: it shows averages since boot. The columns that matter most:

| Column | Meaning |
|---|---|
| `r/s`, `w/s` | read and write requests completed per second |
| `rkB/s`, `wkB/s` | kilobytes read and written per second |
| `r_await`, `w_await` | average time in milliseconds for a read or write request, queue time included |
| `aqu-sz` | average number of requests waiting in the queue |
| `%util` | share of time the device had requests in progress |

Current sysstat versions split the old single `await` column into `r_await` and `w_await`; older guides still say `await`.

How to read it: a disk near **100% `%util`** with **high await** is the bottleneck. `%util` alone can mislead for SSDs, NVMe disks and RAID sets, because they serve many requests in parallel and can be busy all the time without being full. Await tells you whether requests are actually slow.

## iotop and pidstat: which process

```bash
sudo iotop -o            # only processes doing I/O now
pidstat -d 2             # disk I/O per process every 2 seconds
```

`iotop` (package `iotop` or `iotop-c`, depending on the release) looks like `top` for disk I/O; `-o` hides processes that are not doing any. It needs root. `pidstat -d` (from sysstat) prints `kB_rd/s` and `kB_wr/s` for each process, which works well in scripts and logs.

## vmstat and sar: the whole system and its history

```bash
vmstat 2
sar -d 2 5
```

In `vmstat`, `bi` and `bo` are blocks read in from and written out to disk per second, and `wa` is iowait. `sar -d` prints per-device statistics similar to `iostat`. `sar` can also read **history**: when sysstat's data collection is turned on (`sudo systemctl enable --now sysstat sysstat-collect.timer` on both Ubuntu and the RHEL family; on Ubuntu, `sudo dpkg-reconfigure sysstat` and answering Yes does the same), it samples every ten minutes, and `sar -d` without numbers shows today's figures. That answers the question "what happened at 3 a.m.?".

## Make your own load to test

`dd` gives a quick write test that bypasses the page cache with `oflag=direct`, so you measure the disk rather than memory:

```bash
dd if=/dev/zero of=/var/tmp/ddtest bs=1M count=500 oflag=direct status=progress
rm /var/tmp/ddtest
```

It prints the throughput when it finishes. **fio** is the tool built for storage benchmarks; one line runs a 30-second random-write test:

```bash
fio --name=randwrite --filename=/var/tmp/fio.test --rw=randwrite --bs=4k --size=256M --direct=1 --runtime=30 --time_based --group_reporting
rm /var/tmp/fio.test
```

Write test files to the filesystem you want to measure, never to a raw device that holds data.

## The I/O scheduler

The kernel orders requests to each disk with an **I/O scheduler**. See the choices in `/sys/block/DEV/queue/scheduler`, where the active one is in brackets:

```text
$ cat /sys/block/sda/queue/scheduler
none [mq-deadline] kyber bfq
```

`none` suits fast NVMe disks and many virtual disks, `mq-deadline` is a common default, and `bfq` favours interactive use. Changing it (by writing a name to that file) is temporary and rarely the first fix; find the busy process first.

## Worked example

A server feels slow. In one terminal:

```bash
iostat -xz 2
```

The second report shows `sdb` at `%util` 99.8 and `w_await` 45 ms, while `sda` is idle. In another terminal:

```bash
sudo iotop -o
```

The top line is a `dd` process writing about 100 MB/s, started by a backup script. You now know the disk (`sdb`), the process (`dd`) and the cause (a backup running at peak time): reschedule it, or limit it with `ionice -c3` so it only uses idle disk time.

## Try it

1. Install sysstat and iotop if needed.
2. In one terminal run `iostat -xz 2`. In a second, run the `dd` test above.
3. Find the disk and note its `w/s`, `w_await` and `%util` while `dd` runs.
4. Run `sudo iotop -o` during a second `dd` run and find the process, then try `pidstat -d 2`.
5. Read your disk's scheduler in `/sys/block`.
6. Clean up: stop the tools with Ctrl+C and delete `/var/tmp/ddtest` if it remains.

## Exam tips

- (STO) Read the second and later `iostat` reports; the first is the average since boot.
- (STO) "Which device is saturated" means high `%util` together with high `r_await` or `w_await`.
- (EC) "Which process causes the I/O" is answered with `iotop -o` or `pidstat -d`; write the PID or name to the file the task asks for.
- (EC) If `iostat`, `pidstat` or `sar` is missing, install `sysstat`; installing packages is allowed in the exam.
- (STO) Column meanings are in `man iostat` and `man pidstat`.

## Key terms

- **iowait**: CPU time spent idle while waiting for disk I/O.
- **await**: average time a disk request takes, including time in the queue.
- **%util**: the share of time a device was busy with requests.
- **sysstat**: the package that provides iostat, pidstat and sar.
- **I/O scheduler**: the kernel code that orders requests to a disk.
