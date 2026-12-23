# The LFCS exam: five domains, 17 to 20 hands-on tasks, two hours

Imagine a job interview where nobody asks you a question. They hand you a keyboard and say: "This server needs a new user, a firewall rule and a disk mounted at `/data`." That is close to the Linux Foundation Certified System Administrator exam, or **LFCS**. Knowing what it checks, and how, decides how you should study.

## A performance-based exam

LFCS is **performance-based**: there are no multiple-choice questions. You get 17 to 20 tasks and two hours, and you solve every task on the Linux command line.

- The exam runs online, watched by a remote proctor through your webcam, in a secure browser that shows a remote Linux desktop with a terminal.
- Your terminal starts on a machine called `base`. Each task names a host. You connect with `ssh <host>`, do the work there, and type `exit` to return to `base` before the next task. Nested ssh, from one task host to another, is not supported.
- On every host, `sudo -i` gives you a root shell, and `sudo` works at any time.
- A task is graded by the **end state** of the host: a script checks what exists when the exam ends. It does not see your commands, only the result.
- The pass mark is a score of **67%** or above.

Because only the end state counts, **persistence** matters. A change that is gone after a reboot usually loses the marks. An address added with `ip addr add`, a value set with `sysctl -w`, a `mount` with no line in `/etc/fstab`, or a service that is started but not enabled: each of these works now and vanishes on reboot. For every task, make it persistent, then verify it.

## The five domains

The Linux Foundation publishes five domains, each with a weight: the share of the exam it carries.

| Domain | Weight | Examples |
|---|---|---|
| Operations Deployment | 25% | kernel parameters, services, scheduled jobs, packages, containers, virtual machines, SELinux |
| Networking | 25% | IPv4 and IPv6, time sync, OpenSSH, packet filtering and NAT, routes, bonds and bridges, load balancers |
| Storage | 20% | LVM, filesystems, NFS and network block devices, swap, automount |
| Essential Commands | 20% | Git, services, performance, disk space, SSL certificates |
| Users and Groups | 10% | accounts, environment profiles, resource limits, ACLs, LDAP |

Operations and Networking together are half the exam. Users and Groups is the smallest domain, but its tasks are often quick marks if you know the exact options.

## Distribution-independent

You no longer choose a distribution for the exam. Tasks describe a result, and you need to reach it on whatever system you get. In practice that means two families:

| Job | Ubuntu and Debian | RHEL family (Rocky, AlmaLinux) |
|---|---|---|
| Install packages | `apt`, `dpkg` | `dnf`, `rpm` |
| Configure the network | Netplan | NetworkManager with `nmcli` |
| Simple firewall | `ufw` | `firewalld` with `firewall-cmd` |
| Mandatory access control | AppArmor | SELinux |

systemd, nftables, LVM, chrony, OpenSSH and libvirt are the same everywhere.

## Cost, retakes and the simulator

At the time of writing, the exam alone costs US$445. That includes **one retake** and **two sessions on the Killer.sh simulator**: a practice environment with exam-style tasks, graded so you can see what you missed. Each session gives you 36 hours of access. You have twelve months from registration to take the exam, and the certification is valid for two years. Prices, bundles and rules change, so check the official LFCS page and the candidate handbook before you book.

Use the simulator late in your preparation, once you have covered every domain, so it shows your real gaps.

## What you may use during the exam

The exam is "open book", but the book is the Linux system itself:

- **man pages**, for example `man 5 fstab` or `man 5 sshd_config`
- documents installed by the distribution under `/usr/share`, such as `/usr/share/doc`
- packages from the distribution's own repositories, which you may install

Nothing from the web: no search engine, no notes, no blogs. That is why practising with man pages is part of the preparation, not an extra.

## How the preparation maps to the domains

The sections follow the domains:

- **Start here**: the exam and your lab of two Ubuntu servers, `node1` and `node2`.
- **Essential commands**: files, `find`, man pages; later Git, performance, disk space and certificates.
- **Users and Groups**: accounts, profiles, limits, ACLs and LDAP.
- **Operations**: services, jobs, kernel, packages, containers, VMs, SELinux and recovery.
- **Networking**: addresses, time, routes, SSH, firewalls, bonds and proxies.
- **Storage**: filesystems, LVM, swap, NFS and automount.
- **Final review**: strategy, then a timed mini mock exam.

Every section ends with a ten-question quiz, and most have labs written as exam tasks: a host, a result, and a check you can run.

## Worked example: reading a task

A task might say: "On host `node2`, make sure the service `chronyd` starts at boot and is running now."

```bash
ssh node2
sudo -i
systemctl enable --now chronyd
systemctl is-enabled chronyd
systemctl is-active chronyd
exit
exit
```

You connect to the named host, become root, make the change persistent (`enable`) and current (`--now`), verify both, then leave the root shell and the ssh session so you are back on `base`. (On Ubuntu the unit is called `chrony`.)

## Try it

1. Open the official LFCS page and note the current price, retake rule and validity.
2. Read the domain list there and rate yourself from 1 to 5 on each domain.
3. On any Linux machine, run `man -k fstab` and `ls /usr/share/doc | head` to see what the exam lets you use.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Treating LFCS like a multiple-choice exam and reading instead of practising on a terminal.
- Making a change that works now but is gone after a reboot.
- Doing a task on the wrong host, or forgetting to `exit` back to `base` before the next task.
- Learning only the Ubuntu way, then meeting `nmcli`, `firewalld` or SELinux on a RHEL-family host.
- Planning to look things up on the web. Only man pages and the system's own documents are allowed.

## Key terms

- **End state**: what exists on a host when it is checked, however you produced it.
- **Domain**: one of the five topic areas, each with a weight.
- **`base`**: the exam machine your terminal starts on; you ssh from it to each task host.
- **Killer.sh**: the exam simulator included with the exam, used for graded practice.
