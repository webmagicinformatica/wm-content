# Is the server healthy? CPU, memory, load and log files

Someone tells you the website "feels slow". Before you change anything, you want a quick, honest picture of the server: is the CPU busy, is memory running out, is the disk full, and has anything gone wrong in the logs? Five short checks give you that picture in under a minute, and once you know what normal looks like, the unusual stands out.

## Load average and CPUs: uptime and nproc

```text
$ uptime
 10:42:07 up 3 days,  2:15,  1 user,  load average: 0.35, 0.20, 0.12
$ nproc
2
```

The **load average** is the average number of processes that were running or waiting to run, over the last 1, 5 and 15 minutes. On Linux it also counts processes waiting for the disk. A number only makes sense next to the number of CPUs, which `nproc` prints:

- Load below the CPU count: there is spare capacity.
- Load equal to the CPU count: every CPU is busy all the time.
- Load well above the CPU count: work is queuing, and things feel slow.

A load of 2.0 is fine on a 4-CPU server and a problem on a 1-CPU server. Compare the three numbers too: if the 1-minute value is far above the 15-minute value, the load is rising right now.

## Memory: free -h

```text
$ free -h
               total        used        free      shared  buff/cache   available
Mem:           1.9Gi       412Mi       769Mi       1.0Mi       765Mi       1.5Gi
Swap:             0B          0B          0B
```

- **used**: memory that programs are using.
- **free**: memory that nothing is using at all.
- **buff/cache**: memory Linux borrows to cache files from disk, so they load faster. It gives this back when programs need it.
- **available**: an estimate of how much memory new programs can get without swapping. **This is the number to watch.**
- **Swap**: disk space used as overflow memory. Many cloud images have none, so `0B` is normal there.

A low **free** value is not a problem: Linux uses spare memory as cache on purpose. Worry when **available** is low, or when swap use keeps growing.

## Watching it move: vmstat and top

`vmstat 1 5` prints one line per second, five times. The first line is an average since boot, so read the later ones.

| Column | Meaning |
|---|---|
| `r` | Processes waiting for a CPU |
| `si` `so` | Memory swapped in and out; non-zero values that keep appearing mean memory pressure |
| `us` `sy` | CPU time in programs and in the kernel |
| `id` | Idle CPU time |
| `wa` | Time the CPU waited for disk or other input and output (**iowait**) |

`top` shows the same CPU split in its summary line: `%Cpu(s): 3.0 us, 1.0 sy, 0.0 ni, 95.5 id, 0.5 wa ...`. High **iowait** with low `us` suggests the CPUs are fine but the disk is slow or overloaded: look for a backup, a big copy or a process writing heavily.

## Logs: /var/log and dmesg

Most services and the system write logs under `/var/log`. The names depend on the family:

| Log | Debian and Ubuntu | Red Hat family |
|---|---|---|
| General system messages | `/var/log/syslog` | `/var/log/messages` |
| Logins, sudo and SSH | `/var/log/auth.log` | `/var/log/secure` |

Programs often add their own folder, such as `/var/log/nginx/`. On many systems the systemd journal holds the same messages, so `sudo journalctl -p err -b` shows errors since the last boot even when one of these files is missing.

`sudo dmesg -T` shows messages from the kernel with readable times. Look there for hardware and disk errors, and for the out-of-memory killer, which ends a process when memory runs out and logs a line such as `Out of memory: Killed process 2345 (java)`.

## Log rotation in one paragraph

Logs would grow forever, so **logrotate** runs every day. Following rules in `/etc/logrotate.conf` and `/etc/logrotate.d/`, it renames the current log (`syslog` becomes `syslog.1`), compresses older ones (`syslog.2.gz`), keeps a set number and deletes the oldest. That is why you see numbered and `.gz` files in `/var/log`. To read a compressed one, use `zcat` or `zless`.

## Worked example: a five-command health check

```bash
nproc; uptime                                   # 1. load against CPUs
free -h                                         # 2. available memory and swap
df -h                                           # 3. free disk space
vmstat 1 5                                      # 4. CPU, iowait and swapping right now
sudo journalctl -p err -b --no-pager | tail -n 20   # 5. recent errors
```

On a healthy small server you might see a load of `0.10` on 1 CPU, `1.5Gi` available, `/` at 30%, `id` above 90 in `vmstat`, and few or no new errors. If one check looks wrong, it tells you where to look next: a high load sends you to `top`, low available memory to `top` sorted by memory and to `dmesg`, a full disk to `du`, and errors to the service's own logs.

## Try it

1. Run `nproc` and `uptime`. Is the 1-minute load below the CPU count?
2. Run `free -h` and find the **available** value.
3. Run `vmstat 1 5` and read the `id` and `wa` columns of the last four lines.
4. Run `ls /var/log` and find the system log and the authentication log for your distribution.
5. Run `sudo journalctl -p err -b --no-pager | tail -n 20` and `sudo dmesg -T | tail -n 20`.

Nothing was created, so there is nothing to clean up.

## Common mistakes

- Reading a load of 1.5 as "bad" without checking `nproc`.
- Panicking because **free** memory is low. Read **available**.
- Trusting the first line of `vmstat`. It is an average since boot.
- Looking for `/var/log/syslog` on a Red Hat family server, or `/var/log/messages` on Ubuntu.
- Deleting log files by hand instead of letting logrotate manage them.

## Key terms

- **Load average**: the average number of processes running or waiting, over 1, 5 and 15 minutes.
- **Available memory**: what new programs can still get, including cache Linux can give back.
- **Swap**: disk space used as overflow memory.
- **iowait**: CPU time spent waiting for disk or other input and output.
- **logrotate**: the tool that renames, compresses and deletes old logs on a schedule.
