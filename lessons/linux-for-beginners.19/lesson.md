# Where to go next: certifications, containers and the cloud

A few weeks ago, a terminal was a blank window with a blinking cursor. Now you can build an Ubuntu server from nothing, run services on it, lock it down, back it up, and fix it when it breaks. The question now is what to do with that. There are four good paths from here, and they all build on exactly what you have learned. This page helps you choose one and keep your skills fresh while you do.

## What you can do now, and how to show it

You can work in the shell, manage files, users and permissions, install software, run services with systemd, read logs, check disks and memory, set up networking, SSH keys and a firewall, write bash scripts and timers, harden a server and troubleshoot it with a method.

Skills are easier to believe when people can see them:

- **Your runbook** and **acceptance checks** for the server you built and rebuilt.
- **Your scripts**, such as the health report and the backup script, in a public Git repository with a short README. Remove addresses, usernames and anything secret first.
- **Your incident notes**: a problem, its cause and its fix. These show how you think.
- **A one-page write-up** of the capstone, with the decisions you made and why.

## Path 1: a certification

A certification gives an employer a quick, independent signal. Three are well known for Linux administration:

| Certification | From | In one line |
|---|---|---|
| **LFCS** (Linux Foundation Certified System Administrator) | The Linux Foundation | A hands-on exam: you solve real tasks in a live terminal |
| **RHCSA** (Red Hat Certified System Administrator) | Red Hat | A hands-on exam on Red Hat Enterprise Linux, so the Red Hat family and `dnf` matter |
| **Linux Essentials** and **LPIC-1** | Linux Professional Institute (LPI) | Vendor-neutral exams with questions rather than live tasks; Linux Essentials is the entry level, LPIC-1 goes further |

How to choose:

- If you want a **vendor-neutral, hands-on** exam, look at **LFCS**.
- If the jobs you want run **Red Hat Enterprise Linux** or its relatives, look at **RHCSA**.
- If you want a **first, broad certificate**, look at **Linux Essentials**, then **LPIC-1**.

Exam content, format, length and prices change. Before you plan, read the current official pages: `training.linuxfoundation.org` for LFCS, `redhat.com` for RHCSA, and `lpi.org` for LPI.

## Path 2: containers

A container is not a tiny virtual machine. It is a group of ordinary Linux **processes**, kept apart from the rest of the system by features of the kernel. Docker and Kubernetes reuse almost everything you know:

- `docker ps` lists running containers much as `ps` lists processes, and stopping a container sends a signal, SIGTERM first, then SIGKILL.
- A container image holds a small Linux filesystem, often Debian, Ubuntu or Alpine. A Dockerfile line like `RUN apt-get install -y nginx` is the same package work you did by hand.
- Containers run as a **user**, and file **permissions** decide what they can read and write. Running as root inside a container is a common mistake for the same reasons as on a server.
- Logs, ports, environment variables and `PATH` all behave as you have seen.

## Path 3: automation

You rebuilt a server from a runbook by hand. Automation tools turn that runbook into code:

- **Ansible** connects over SSH and applies **playbooks**, YAML files that say "this package installed, this file in place, this service enabled". Your runbook steps become tasks, and the same playbook can build ten servers.
- **Terraform** creates the infrastructure itself, such as virtual machines, networks and firewall rules in a cloud, from text files you keep in Git.

Bash scripting stays useful alongside both, for checks, glue and quick jobs.

## Path 4: the cloud

A virtual machine in any major cloud is a Linux server, and most of the work is the same. You log in with an SSH key, install packages with `apt` or `dnf`, run services with systemd and read their logs with `journalctl`. The main new idea is that some layers move outside the server: the cloud provider's firewall sits in front of `ufw`, and backups and monitoring become services you switch on. Cloud and DevOps courses build directly on that.

## Keep practising

Skills fade without use. A few habits keep them sharp:

- **A home lab**: a couple of Multipass virtual machines, an old laptop or a small single-board computer. Break things on purpose and fix them.
- **Small projects**: host a static site, write a script that emails you a health report, or set up a second server and sync it with rsync.
- **Read man pages**: when you use a command, read one option you didn't know. `man -k` finds commands you have never heard of.
- **Rebuild from your runbook** every few months, and update it when something has changed.

## Worked example: a 30-day plan

| Week | Do this |
|---|---|
| 1 | Clean up your runbook and scripts, and publish them in a Git repository without secrets |
| 2 | Choose one path, and read its official page or course outline |
| 3 | Do one small project on that path, such as containerising your static site |
| 4 | Rebuild your server from the runbook without looking at your old notes, and write down what was missing |

## Try it

1. Write three lines: which path interests you most, why, and one first step you will take this week.
2. Open the official page for one certification and note what the exam tests.
3. List three commands from this course you want to understand better, and read the man page for one of them.

## Common mistakes

- Collecting certificates without building anything. Pair every course with a small project you can show.
- Jumping into Kubernetes before you are comfortable with processes, users, files and networking on one Linux machine.
- Trusting exam details from old blog posts. Check the official page.
- Stopping practice. A month without a terminal is enough to forget the details.

## Key terms

- **Certification**: an exam-based credential from an independent body.
- **Container**: a group of isolated Linux processes started from an image.
- **Playbook**: an Ansible file that describes the desired state of servers.
- **Infrastructure as code**: creating servers and networks from text files kept in version control.
- **Home lab**: a small set of machines you own, for practice and experiments.
