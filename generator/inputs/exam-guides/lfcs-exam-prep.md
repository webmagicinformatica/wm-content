# Linux Foundation Certified System Administrator (LFCS): exam guide

Source: The Linux Foundation, the LFCS certification page
(training.linuxfoundation.org/certification/linux-foundation-certified-sysadmin-lfcs/, modified 25 Nov 2026) and the
Linux Foundation certification documentation (docs.linuxfoundation.org/tc-docs/certification: "Important
Instructions: LFCS", "Resources allowed", "ExamUI: Performance Based Exams", the Candidate Handbook and the exam terms).
Read on 22 Dec 2026. The domains and competencies below are the page's "Domains & Competencies", in its order. The
exam facts change, so lessons must tell learners to check them on the official page and the candidate handbook.

**Exam facts (22 Dec 2026):** online, remotely proctored by PSI (the PSI Secure Browser on the "Bridge" platform),
performance-based: 17 to 20 tasks solved on the Linux command line. 2 hours. Pass mark: a score of 67% or above.
US$445 for the exam alone (bundles with a THRIVE-ONE subscription or the LFS207 course cost more), which includes one
retake and two attempts at the Killer.sh exam simulator (36 hours of access each, graded). Twelve months from
registration to schedule and take the exam (and the retake). Valid for 2 years. No prerequisites; intermediate level.
The exam is distribution-independent: candidates no longer choose a distribution. Languages: English, German, Japanese
and Simplified Chinese (the terminal and the proctor stay in English). Results within 24 hours.

**The exam environment:** a remote Linux desktop with a terminal emulator, Firefox and the VSCodium editor (its
integrated terminal may be used). Each task names a host; the candidate connects with `ssh <host>` from the base
system (hostname `base`), does the task there, and runs `exit` to return to `base` before connecting to another host
(nested ssh is not supported). Never reboot `base`. Every host has emacs, git, nano, sudo and vim installed; `sudo -i`
gives a root shell and `sudo` works at any time. Don't stop the `certerminal` process and don't block incoming ports
8080/tcp, 4505/tcp and 4506/tcp (also in firewall configuration files). Copy and paste in the terminal with
Ctrl+Shift+C and Ctrl+Shift+V; Ctrl+Alt+W instead of Ctrl+W; the Insert key is disabled (use `i` in vim). Installing
services may need changes to the security policy (SELinux, firewall). Alerts at 30, 15 and 5 minutes left; the timer
never stops, even for a break or a disconnect.

**Resources allowed during the exam:** only what is reached from the exam's terminal: man pages, documents installed
by the distribution (`/usr/share` and its subdirectories), and packages that are part of the distribution (which the
candidate may install; installing is not required to complete tasks, so know apt, dpkg, dnf and yum). No web search,
no notes.

## Domain: Operations Deployment (25%)

- Configure kernel parameters, persistent and non-persistent
- Diagnose, identify, manage, and troubleshoot processes and services
- Manage or schedule jobs for executing commands
- Search for, install, validate, and maintain software packages or repositories
- Recover from hardware, operating system, or filesystem failures
- Manage Virtual Machines (libvirt)
- Configure container engines, create and manage containers
- Create and enforce MAC using SELinux

## Domain: Networking (25%)

- Configure IPv4 and IPv6 networking and hostname resolution
- Set and synchronize system time using time servers
- Monitor and troubleshoot networking
- Configure the OpenSSH server and client
- Configure packet filtering, port redirection, and NAT
- Configure static routing
- Configure bridge and bonding devices
- Implement reverse proxies and load balancers

## Domain: Storage (20%)

- Configure and manage LVM storage
- Manage and configure the virtual file system
- Create, manage, and troubleshoot filesystems
- Use remote filesystems and network block devices
- Configure and manage swap space
- Configure filesystem automounters
- Monitor storage performance

## Domain: Essential Commands (20%)

- Basic Git operations
- Create, configure, and troubleshoot services
- Monitor and troubleshoot system performance and services
- Determine application and service specific constraints
- Troubleshoot disk space issues
- Work with SSL certificates

## Domain: Users and Groups (10%)

- Create and manage local user and group accounts
- Manage personal and system-wide environment profiles
- Configure user resource limits
- Configure and manage ACLs
- Configure the system to use LDAP user and group accounts

## Notes for writers

- Tasks are graded by checking the end state of the host, so persistence matters: a change that is gone after a
  reboot (an `ip addr add`, a `sysctl -w`, a `mount` without `/etc/fstab`, a service not enabled) usually loses the
  marks. Teach both the runtime command and the persistent configuration, and how to verify each.
- Distribution-independent: teach Ubuntu (apt, Netplan, ufw, AppArmor) and RHEL-family (dnf, NetworkManager/nmcli,
  firewalld, SELinux) side by side where they differ; nftables, systemd, LVM, chrony, OpenSSH and libvirt are common.
- Point learners to the man page or `/usr/share/doc` file that holds each syntax (for example `man 5 fstab`,
  `man 5 sshd_config`, `man nft`, `man 5 exports`, `man 5 crontab`, `man limits.conf`) since that is all they get in the exam.
