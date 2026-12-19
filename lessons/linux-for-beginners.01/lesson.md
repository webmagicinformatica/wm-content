# Kernel, distributions and the shell: what you are really using

A colleague says, "The server runs Ubuntu, the shell is bash, and the kernel needs an update." Those are three different things, and the terminal window you are typing into is a fourth. When you know which layer is which, error messages, guides and job adverts start to make sense, and you know which one to look up when something goes wrong.

## The layers, from the hardware up

Think of a car. The **kernel** is the engine, the **distribution** is the model of car built around that engine, and the **shell** is the steering wheel you hold. The terminal is the seat you sit in to reach the wheel.

| Layer | What it does | Examples |
|---|---|---|
| Hardware | Processor, memory, disks, network cards | Your laptop, a cloud virtual machine |
| Kernel | Talks to the hardware, runs processes, manages memory and files | Linux |
| Distribution tools | Package manager, utilities, services and default settings | Ubuntu, Debian, Fedora |
| Shell | Reads your commands and starts programs | bash, zsh, sh |
| Terminal | The window that shows the shell's input and output | A Codespace terminal, Windows Terminal |
| You | Type commands and read the results | |

## The kernel

The kernel is the one program that has full control of the hardware. It:

- starts and stops **processes** (running programs) and shares the processor between them;
- hands out **memory** and keeps each program's memory separate;
- reads and writes **files** on disks;
- drives devices such as network cards and USB ports.

Every other program asks the kernel when it needs something. `uname -r` prints the version of the kernel that is running now.

## Distributions

A kernel alone cannot even list a folder. A **distribution** (often shortened to "distro") packages the Linux kernel with a package manager, hundreds of tools, system services and sensible defaults, then tests them to work together and ships updates for them. Well-known distributions include:

- **Ubuntu**: popular on cloud servers and desktops, made by Canonical.
- **Debian**: a community distribution that Ubuntu is built on.
- **Red Hat Enterprise Linux (RHEL)**: a commercial distribution common in large companies, with compatible free rebuilds such as Rocky Linux and AlmaLinux.
- **Fedora**: a community distribution sponsored by Red Hat, where new features often appear first.
- **Alpine**: a very small distribution, popular as a base for container images. It uses its own package manager, `apk`.

## The two big families

Most servers you meet belong to one of two families. The family decides how you install software.

| | Debian family | Red Hat family |
|---|---|---|
| Distributions | Debian, Ubuntu | RHEL, Fedora, Rocky Linux, AlmaLinux |
| Package manager | `apt` | `dnf` |
| Package files | `.deb` | `.rpm` |
| Install a program | `sudo apt install tree` | `sudo dnf install tree` |

Most commands, such as `ls`, `cp` and `grep`, are the same on both. The server you build later in the course runs Ubuntu, so you will mostly use `apt`, with `dnf` shown alongside.

## Releases and long-term support

Distributions release new versions on a schedule. Ubuntu numbers its releases by year and month: `24.04` came out in April 2024. Every two years, the April release is a **long-term support (LTS)** release, which gets five years of standard security updates (longer with Canonical's Ubuntu Pro subscription). Servers almost always run an LTS release, because you do not want to rebuild a server every few months. RHEL has a similar long life cycle for each major version.

## Terminal vs shell

People often use the two words for the same thing, but they are different programs:

- The **terminal** is the window. It shows text and sends your key presses on.
- The **shell** is the program inside it that reads your command, works out what you mean and starts the right program.

The most common shell on Linux is **bash**. Others include **zsh** (the default on macOS) and **sh**, a small, basic shell that scripts often use. You can open one terminal and run different shells inside it.

## Worked example: which layers am I using?

Four commands answer the question on any machine:

```bash
$ echo $SHELL
/bin/bash
$ ps -p $$
    PID TTY          TIME CMD
   2381 pts/0    00:00:00 bash
$ grep -E '^(NAME|VERSION)=' /etc/os-release
NAME="Ubuntu"
VERSION="24.04.1 LTS (Noble Numbat)"
$ uname -r
6.8.0-45-generic
```

- `echo $SHELL` prints your **login shell**: the shell your account starts with.
- `ps -p $$` shows the shell you are typing into right now. `$$` means "the process ID of this shell", and the `CMD` column names it. If you started a different shell by hand, the two answers differ.
- The `NAME` and `VERSION` lines in `/etc/os-release` name the distribution and its release. `LTS` in the version tells you it is a long-term support release.
- `uname -r` shows the kernel version, which the distribution updates separately.

Your values will differ.

## Try it

1. Open a Linux terminal.
2. Run `echo $SHELL` and `ps -p $$`. Do both name the same shell?
3. Run `cat /etc/os-release`. Find `NAME`, `VERSION` and `ID_LIKE`. On Ubuntu, `ID_LIKE=debian` tells you which family it belongs to.
4. Run `uname -r` and note the kernel version.
5. Decide whether your system would use `apt` or `dnf`.

Nothing was created, so there is nothing to clean up.

## Common mistakes

- Saying "Linux version" when you mean the distribution version. Ask which one: `uname -r` or `/etc/os-release`.
- Calling the terminal "the shell". The window can run any shell.
- Copying a `dnf` command onto an Ubuntu server, or `apt` onto RHEL. Check the family first.
- Trusting `echo $SHELL` to show the current shell. It shows your login shell; `ps -p $$` shows the one you are in.
- Running a server on a short-lived release. Choose an LTS release for anything that must stay up.

## Key terms

- **Kernel**: the core program that controls the hardware, processes, memory and files.
- **Distribution (distro)**: the kernel plus a package manager, tools and defaults, released and updated together.
- **Package manager**: the tool that installs, updates and removes software, such as `apt` or `dnf`.
- **Shell**: the program that reads your commands and starts other programs, such as bash.
- **Terminal**: the window that shows the shell.
- **LTS**: long-term support, a release that gets security updates for several years.
