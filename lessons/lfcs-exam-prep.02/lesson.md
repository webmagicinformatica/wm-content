# Your LFCS lab: two Ubuntu servers with Multipass and a Rocky Linux VM

You can read about NFS all evening and still freeze when a task says "export `/srv/share` from one host and mount it on another". Exam skills come from typing commands on real servers, breaking them, and fixing them. For that you need a lab: servers that are yours, cost nothing, and can be rebuilt in a minute.

Think of the lab as a flight simulator. You can crash it as often as you like, then press reset.

## Why two servers

Many LFCS tasks involve more than one machine:

- **Networking**: static routes, a second address, ping and name resolution between hosts.
- **SSH**: keys, a client configuration and a server on a new port only make sense with a client and a server.
- **NFS and NBD**: one host shares a filesystem or a block device, and the other uses it.
- **Load balancing**: a proxy on one host sends traffic to web servers.

So the lab has two Ubuntu servers, `node1` and `node2`. `node1` plays the role of the machine you work from, and `node2` is often the task host you ssh to. That matches the exam, where you start on a machine called `base` and connect to each task host with `ssh`.

## Multipass: Ubuntu servers in one command

**Multipass** is a free tool from Canonical for Windows, macOS and Linux. It creates Ubuntu virtual machines from the command line. By default it uses the current Ubuntu LTS (long-term support) release.

```bash
multipass launch --name node1 --memory 2G --disk 15G
multipass launch --name node2 --memory 2G --disk 15G
multipass list
multipass shell node1
```

- `--memory 2G` and `--disk 15G` give each server 2 GB of memory and a 15 GB disk, which is enough for every lab.
- `multipass list` shows each server's state and IPv4 address. The two servers share a private network on your computer, so they can reach each other.
- `multipass shell node1` logs you in as the user `ubuntu`, who can use `sudo` without a password.
- `multipass stop node1 node2` frees your computer's memory when you finish for the day, and `multipass start node1 node2` brings them back.

The two servers together use 4 GB of memory while they run, so a computer with 8 GB or more is comfortable. Check the install page for your operating system's requirements: on Windows, Multipass needs a supported hypervisor (the software that runs virtual machines).

## Extra disks without extra disks

The storage labs need spare disks for partitions, LVM and swap. Adding virtual disks to Multipass servers is awkward, so the labs use **loop devices** instead: a normal file that Linux presents as a block device.

```bash
sudo mkdir -p /var/lib/lfcs-disks
sudo truncate -s 2G /var/lib/lfcs-disks/disk1.img
sudo losetup -fP --show /var/lib/lfcs-disks/disk1.img
```

`truncate` makes a 2 GB file that uses almost no real space until data is written. `losetup` attaches it to the first free loop device and prints its name, such as `/dev/loop3`. From then on you can partition it and create filesystems on it like a real disk. The storage labs show how to make this survive a reboot.

## A RHEL-family machine: rocky1

Ubuntu covers most of the exam, but some objectives are easier to practise on the RHEL family: **SELinux**, `dnf`, `firewalld` and `nmcli`. For those labs you can add an optional third machine, `rocky1`, running Rocky Linux or AlmaLinux, version 9 or 10.

| Where | Good for | Watch out for |
|---|---|---|
| VirtualBox | Windows, Linux and Intel Macs | Needs a few GB of memory free |
| UTM | Apple silicon Macs | Use the ARM (aarch64) installer image |
| A small cloud VM | Low-memory computers | Costs money while it runs |

Give the user you create `sudo` rights during installation. Unlike Multipass servers, this VM has a console, the window you see in VirtualBox or UTM, so it is the safest place to practise tasks that can break the network or the boot. **Stop or delete it when you are not using it**, and with a cloud VM, delete it when you finish, because it keeps costing money while it exists.

## Rebuild instead of repair

A lab is meant to break. When a server is beyond repair, throw it away and make a new one:

```bash
multipass delete --purge node2
multipass launch --name node2 --memory 2G --disk 15G
```

`delete --purge` removes the server and its disk at once. A fresh `node2` is ready in a minute or two, but remember that anything earlier labs set up on it is gone. Recent Multipass versions can also take a snapshot of a stopped server and restore it later; check `multipass help snapshot` to see whether your version has it.

## The exam habits, from now on

Every lab is written like an exam task. Practise the same routine each time:

1. **ssh to the named host**: `ssh node2`. Check the prompt shows the right name.
2. **Become root**: `sudo -i`.
3. **Make the change persistent**: a configuration file, an enabled service, an `/etc/fstab` line.
4. **Verify** it the way a checker would: `systemctl is-enabled`, `findmnt`, `ip a`, `getent`.
5. **Exit** back to where you started: `exit` from root, `exit` from ssh.

One warning: Multipass servers have no console. If you break `node2`'s network or SSH, you can only reach it through `multipass shell` if its network still works, and otherwise you rebuild it. The labs use safe methods such as `netplan try` and `findmnt --verify` for exactly this reason.

## Try it

1. Install Multipass from the official install page for your system.
2. Launch a throwaway server: `multipass launch --name scratch --memory 1G --disk 5G`.
3. Run `multipass list` and note its address, then `multipass exec scratch -- lsb_release -d` to see the Ubuntu release.
4. Clean up: `multipass delete --purge scratch`. The lab right after this builds `node1` and `node2` for real.

## Common mistakes

- Running every lab on one server, then finding that SSH, NFS and routing tasks need a second machine.
- Leaving a cloud VM running for weeks and paying for it.
- Spending an hour repairing a broken lab server instead of rebuilding it in two minutes.
- Breaking a Multipass server's network or SSH with no console to recover from.
- Practising only as `ubuntu` with `sudo` in front of every command, then forgetting `sudo -i` habits on the exam.

## Key terms

- **Multipass**: a free tool that creates Ubuntu virtual machines from the command line.
- **Loop device**: a file presented to Linux as a block device, used here as a practice disk.
- **Console**: direct keyboard and screen access to a machine that works even when its network does not.
- **RHEL family**: Red Hat Enterprise Linux and compatible systems such as Rocky Linux and AlmaLinux.
