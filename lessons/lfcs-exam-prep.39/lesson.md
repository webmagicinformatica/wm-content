# Monitor and troubleshoot performance: CPU, memory and services

Users say a server has been slow since lunch. You log in and the shell itself takes a second to answer. Guessing wastes time. A short method takes you from "it is slow" to the process behind it, and then to the service that started it, where you can fix or limit it for good.

## A method that works

Check in this order, and stop when you find the cause:

1. **Load**: `uptime` and the number of CPUs (`nproc`).
2. **CPU**: which kind of CPU time is high, and which process uses it.
3. **Memory**: is the system short of memory or swapping.
4. **Disk and network**: is everything waiting for I/O.
5. **The process and its service**: who started it, and how to control it.

## Load average against the number of CPUs

```bash
uptime
nproc
```

`uptime` prints three **load averages**, over 1, 5 and 15 minutes. The load is the average number of processes that are running or waiting to run (on Linux it also counts processes waiting for disk I/O). Compare it with `nproc`: a load of 4 on a 4-CPU server means every CPU is busy, while the same load on 1 CPU means processes are queuing for it. If the 1-minute value is far above the 15-minute value, the problem has just started.

## top and htop

`top` shows the load, a summary of CPU and memory, and the busiest processes. Inside `top`, press **P** to sort by CPU, **M** to sort by memory, **1** to show each CPU, **k** to send a signal to a process and **q** to quit. `htop` (install the `htop` package) shows the same data in colour and lets you scroll and search.

The `%Cpu(s)` line splits CPU time:

| Field | Meaning | High value suggests |
|---|---|---|
| `us` | user programs | a busy application |
| `sy` | the kernel | many system calls, heavy I/O or networking |
| `wa` | idle while waiting for I/O | a slow or overloaded disk |
| `st` | stolen by the hypervisor | the host under the VM is overloaded |
| `id` | idle | nothing wrong with the CPU |

`vmstat 2 5` gives the same picture as numbers every 2 seconds: `r` is the run queue, `si` and `so` show swapping, and `wa` is I/O wait.

## Memory, and the OOM killer

```bash
free -h
```

Look at the **available** column, not **free**. Linux uses spare memory as a disk cache, so "free" is often small on a healthy server. "Available" estimates how much memory programs can still get without swapping.

When memory runs out completely, the kernel's **OOM killer** ("out of memory") ends a process to save the system. It writes this to the kernel log:

```bash
journalctl -k | grep -i "out of memory"
```

A line such as `Out of memory: Killed process 2345 (java)` explains a service that "just died".

## Finding and handling the process

```bash
ps aux --sort=-%cpu | head -5     # top CPU users
ps aux --sort=-%mem | head -5     # top memory users
pgrep -a sha256sum                 # PID and command line by name
```

To deal with a process:

- `kill PID` or `pkill NAME` sends SIGTERM, a polite request to stop.
- `nice -n 10 command` starts a program with a lower priority. Niceness runs from -20 (most favoured) to 19 (least).
- `renice -n 10 -p PID` changes the priority of a running process. Only root can raise priority (a lower number).

## From the process to its service

Killing a process that a service started rarely helps: systemd may simply start it again. Find the service instead:

```bash
systemctl status 2345     # status of the unit that owns PID 2345
systemd-cgtop             # CPU and memory per service (control group)
```

Then limit the service with systemd's **resource controls**, set in a drop-in so the change survives package updates and reboots:

```bash
sudo systemctl edit report.service
```

```ini
[Service]
CPUQuota=20%
MemoryMax=512M
```

`CPUQuota=20%` allows the service a fifth of one CPU's time. `MemoryMax=` is a hard limit: if the service goes over it, the OOM killer acts inside that service only. After saving, restart the service and check:

```bash
sudo systemctl restart report.service
systemctl show -p CPUQuotaPerSecUSec -p MemoryMax report.service
```

`CPUQuotaPerSecUSec=200ms` confirms 20%. `systemctl set-property report.service CPUQuota=20%` makes the same change at once and also saves it.

## History with sar

`top` shows only now. The `sysstat` package records history: install it and turn its collection on with `sudo systemctl enable --now sysstat sysstat-collect.timer` (the timer takes a sample every ten minutes). Later, `sar -u` shows CPU use, `sar -r` memory and `sar -q` the load, for each interval of the day.

## Worked example

`uptime` on a 2-CPU server shows a load of 3.9. `top`, sorted by CPU, shows `sha256sum` at 99% with `us` high and `wa` near zero, so this is pure CPU work. `systemctl status 4120` names `report.service`. You add a drop-in with `CPUQuota=20%`, restart the service, and `top` now shows it at about 20% while the load drops.

## Try it

1. Run `uptime` and `nproc`, and compare the load with the CPU count.
2. Start a busy process: `sha256sum /dev/zero &`.
3. In `top`, press **P** and find it near the top; press **q**.
4. Run `renice -n 19 -p $(pgrep sha256sum)` and check the `NI` column in `top`.
5. Run `free -h` and note the available memory.
6. Clean up: `pkill sha256sum`.

## Exam tips

- Always compare the load average with `nproc` before calling a server overloaded. (EC)
- A task that says "limit the service" wants a systemd drop-in (`CPUQuota=`, `MemoryMax=`), not a one-off `renice`. (EC)
- Use `systemctl status PID` to find which unit owns a process. (EC)
- Check `journalctl -k` for OOM killer messages when a service died without its own error. (EC)

## Key terms

- **Load average**: the average number of processes running or waiting, over 1, 5 and 15 minutes.
- **I/O wait (`wa`)**: CPU time spent idle while waiting for disk or other I/O.
- **Steal time (`st`)**: time a virtual CPU waited because the hypervisor served other machines.
- **Available memory**: memory programs can still get without swapping.
- **OOM killer**: the kernel feature that ends a process when memory runs out.
- **Niceness**: a process's scheduling priority, from -20 to 19.
- **Resource control**: a systemd setting such as `CPUQuota=` or `MemoryMax=` that limits a whole service.
