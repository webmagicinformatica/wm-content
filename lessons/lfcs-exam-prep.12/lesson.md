# Kernel parameters with sysctl: runtime and persistent

You turn on IPv4 forwarding so that a server can route packets between two networks. It works, and you move on. After the next reboot, routing has stopped and nobody changed anything. The setting lived only in the running kernel. An exam task that says "configure this kernel parameter persistently" is checking exactly this difference: the runtime value and the value the system gets at every boot.

## Where kernel parameters live

The Linux kernel exposes thousands of tunable settings as files under `/proc/sys/`. `sysctl` is the tool that reads and writes them, using dotted names that match the path:

| sysctl name | File |
|---|---|
| `net.ipv4.ip_forward` | `/proc/sys/net/ipv4/ip_forward` |
| `vm.swappiness` | `/proc/sys/vm/swappiness` |
| `kernel.hostname` | `/proc/sys/kernel/hostname` |

Replace the dots with slashes and you have the file. Both views show the same value:

```bash
sysctl net.ipv4.ip_forward          # net.ipv4.ip_forward = 0
cat /proc/sys/net/ipv4/ip_forward   # 0
```

## Change a value at runtime

```bash
sudo sysctl -w net.ipv4.ip_forward=1
```

The change takes effect at once and is gone after a reboot. Writing the file directly does the same: `echo 1 | sudo tee /proc/sys/net/ipv4/ip_forward`. Runtime changes are useful for testing a value before you commit to it.

## Make it persistent

At boot, the `systemd-sysctl` service reads configuration files and applies them. Put your settings in a file of your own in `/etc/sysctl.d/`, with a name ending in `.conf`:

```bash
echo 'net.ipv4.ip_forward = 1' | sudo tee /etc/sysctl.d/90-lfcs.conf
sudo sysctl --system
sysctl net.ipv4.ip_forward
```

- `sysctl --system` loads every configuration file now, in the same order as at boot, and prints each file it reads. `sudo sysctl -p /etc/sysctl.d/90-lfcs.conf` loads just that one file.
- Files are read in order of their names, and when two files set the same parameter, the one read last wins. A high number such as `90-` makes your file win over most defaults.
- Packages put their defaults in `/usr/lib/sysctl.d/`. Leave those alone; a file in `/etc/sysctl.d/` with the same name replaces the package's file.
- The syntax is one `name = value` per line, with `#` for comments. See `man 5 sysctl.d` and `man 8 sysctl`.

Always do both steps: write the file, then load it and read the value back. The file alone changes nothing until the next boot, and the runtime command alone is lost at the next boot.

## Parameters that exam tasks often use

| Parameter | What it does |
|---|---|
| `net.ipv4.ip_forward = 1` | lets the host route IPv4 packets between interfaces |
| `net.ipv6.conf.all.forwarding = 1` | the same for IPv6 |
| `vm.swappiness = 10` | makes the kernel less eager to swap memory out (0 to 100 is the usual range; higher swaps more) |
| `net.ipv6.conf.all.disable_ipv6 = 1` | turns IPv6 off on all interfaces |
| `kernel.hostname` | the running host name; for a permanent name use `hostnamectl set-hostname` |

## Finding the right parameter

When a task describes a behaviour rather than naming the parameter, search the full list:

```bash
sudo sysctl -a | grep -i forward
sudo sysctl -a | grep swappiness
```

`sysctl -a` prints every parameter with its current value. `sudo` avoids permission errors on a few protected ones. Searching for a keyword from the task usually narrows it to a few lines.

## Kernel modules in brief

Some parameters only exist once a **kernel module**, a piece of kernel code loaded on demand, is loaded. A few commands cover what you need:

- `lsmod` lists loaded modules; `modinfo NAME` describes one and its options.
- `sudo modprobe NAME` loads a module now, with its dependencies; `sudo modprobe -r NAME` removes it.
- To load a module at every boot, put its name on a line in a file in `/etc/modules-load.d/`, for example `/etc/modules-load.d/br_netfilter.conf`.
- To set module options or to stop a module loading automatically, use a file in `/etc/modprobe.d/`, with lines such as `options NAME param=value` or `blacklist NAME`. A blacklisted module can still be loaded by hand with `modprobe`. See `man 5 modprobe.d`.

## Worked example

A task says: "On node1, enable IPv4 forwarding so that it persists across reboots."

```bash
ssh node1
sudo -i
sysctl net.ipv4.ip_forward
sysctl -w net.ipv4.ip_forward=1
echo 'net.ipv4.ip_forward = 1' > /etc/sysctl.d/90-lfcs.conf
sysctl --system | grep -A1 90-lfcs
sysctl net.ipv4.ip_forward
exit
```

The runtime value is now 1, the file sets it at every boot, and `sysctl --system` proved that the file loads without errors.

## Try it

1. Read the current value: `sysctl vm.swappiness`.
2. Change it at runtime: `sudo sysctl -w vm.swappiness=20`, then read it again.
3. Make it persistent: `echo 'vm.swappiness = 20' | sudo tee /etc/sysctl.d/80-try.conf` and `sudo sysctl --system`.
4. Check `cat /proc/sys/vm/swappiness`.
5. Clean up: `sudo rm /etc/sysctl.d/80-try.conf`, then `sudo sysctl --system`. If the value does not go back by itself (no other file sets it), set the old value with `sudo sysctl -w` or reboot.

## Exam tips

- **[OD]** "Persistently" means a file in `/etc/sysctl.d/` plus a runtime change or `sysctl --system`, so the value is right now and after a reboot.
- **[OD]** Check the result with `sysctl NAME`, not by reading your file: a later file or a typo can mean the value is not what you wrote.
- **[OD]** Use `sysctl -a | grep KEYWORD` to find a parameter and `man 5 sysctl.d` for the file format.
- **[OD]** For a module that must load at boot, use `/etc/modules-load.d/`; for options and blacklists, use `/etc/modprobe.d/`.

## Key terms

- **Kernel parameter**: a tunable kernel setting, shown as a file under `/proc/sys/`.
- **sysctl**: the command that reads and writes kernel parameters by their dotted names.
- **sysctl.d**: directories of configuration files applied at every boot by `systemd-sysctl`.
- **Kernel module**: kernel code that can be loaded and removed while the system runs.
