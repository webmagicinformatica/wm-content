# Keeping a server patched: unattended upgrades and reboots

A flaw is found in a library that almost every Linux server uses. It gets a public ID, the news spreads, and within days attackers are scanning the internet for servers that still run the old version. The fix is already in your distribution's repository. The only question is whether your server installs it today or in three months. Many attacks use flaws that already have a fix, which is why patching is the most important control you have.

## How a security fix reaches your server

1. Someone finds a vulnerability and reports it. It gets a **CVE** ID (Common Vulnerabilities and Exposures), written as `CVE-` followed by the year and a number: a public name everyone can use for that one flaw.
2. The distribution builds a fixed package and publishes it in its **security repository**. On Ubuntu that is the `-security` pocket of your release, for example `noble-security` on Ubuntu 24.04. Ubuntu announces each fix as an Ubuntu Security Notice (USN) that lists the CVEs it covers.
3. Your server downloads the new package lists, sees the newer version, and installs it.
4. Programs that were already running keep using the old code until they are restarted, and a new kernel is only used after a reboot.

Steps 3 and 4 are your job. Automating them closes most of the gap.

## unattended-upgrades on Ubuntu

The `unattended-upgrades` package installs updates automatically, every day, without anyone logging in. Ubuntu Server and Ubuntu cloud images install and turn it on by default; check rather than assume. On a system without it:

```bash
sudo apt install unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades    # answer Yes
```

Two files in `/etc/apt/apt.conf.d/` control it.

**`20auto-upgrades`** switches the daily jobs on:

```text
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
```

The first line refreshes the package lists, like `apt update`, and the second installs the allowed upgrades. `"1"` means every day; `"0"` turns it off. Two systemd timers, `apt-daily.timer` and `apt-daily-upgrade.timer`, run the jobs at a random time each day so that servers do not all hit the mirrors at once.

**`50unattended-upgrades`** says *what* may be installed and *how*. The lines that matter most:

```text
Unattended-Upgrade::Allowed-Origins {
        "${distro_id}:${distro_codename}";
        "${distro_id}:${distro_codename}-security";
        ...
//      "${distro_id}:${distro_codename}-updates";
};
Unattended-Upgrade::Package-Blacklist {
};
//Unattended-Upgrade::Automatic-Reboot "false";
//Unattended-Upgrade::Automatic-Reboot-Time "02:00";
```

- **Allowed-Origins**: by default, only security updates are installed automatically (the ESM lines apply only with Ubuntu Pro). The `-updates` line, for ordinary bug-fix updates, is commented out with `//`.
- **Package-Blacklist**: packages that must never be upgraded automatically.
- **Automatic-Reboot**: commented out, so the default is `false`. The server installs updates but never reboots by itself. Set it to `"true"` with a time if you want automatic reboots in a quiet hour.

Lines starting with `//` are comments. Edit the file with `sudoedit`.

To see what it would do right now, without installing anything, run a **dry run**:

```bash
sudo unattended-upgrade --dry-run --debug
```

Note the command name: `unattended-upgrade`, singular. `--debug` prints the allowed origins and every package it considers, so the output is long and can take a few minutes. The last lines summarise the result, and a run with nothing to do says `No packages found that can be upgraded unattended`.

## dnf-automatic on the RHEL family

On Red Hat Enterprise Linux, Rocky Linux and AlmaLinux, the same job is done by `dnf-automatic`:

```bash
sudo dnf install dnf-automatic
```

In `/etc/dnf/automatic.conf`, set `apply_updates = yes` so updates are installed, not only downloaded, and `upgrade_type = security` to limit them to security fixes. Then turn on its timer with `sudo systemctl enable --now dnf-automatic.timer`. Newer Fedora releases use dnf5, where the names differ slightly; check the documentation for your release.

## Restarts and reboots

Installing a fix is not the end. Running programs still use the old code in memory.

- **`/var/run/reboot-required`**: on Ubuntu, this file appears when an update needs a reboot, usually a new kernel or a core library. `/var/run/reboot-required.pkgs` lists the packages that asked for it. The login message also shows `*** System restart required ***`.
- **`needrestart`**: after an upgrade, it checks which services still use old libraries and whether the running kernel is older than the installed one. On Ubuntu Server it runs automatically after `apt` and can restart the affected services for you. `sudo needrestart -r l` only lists them, without restarting anything. If it is not installed, `sudo apt install needrestart` adds it.

Plan reboots instead of avoiding them. Pick a regular **maintenance window**, a quiet time agreed in advance, check `/var/run/reboot-required` before it, and reboot then. A server that has not rebooted for a year is usually running a year-old kernel.

## Checking what was updated

| Where | What it shows |
|---|---|
| `/var/log/unattended-upgrades/unattended-upgrades.log` | Each automatic run: what was allowed, what was installed |
| `/var/log/unattended-upgrades/unattended-upgrades-dpkg.log` | The detailed package installation output of those runs |
| `/var/log/apt/history.log` | Every `apt` install, upgrade and removal, automatic or by hand, with dates |

## Worked example

Asha checks her server on Monday morning:

```text
$ cat /etc/apt/apt.conf.d/20auto-upgrades
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
$ sudo tail -n 3 /var/log/unattended-upgrades/unattended-upgrades.log
... INFO Packages that will be upgraded: libssl3t64 openssl
... INFO Writing dpkg log to /var/log/unattended-upgrades/unattended-upgrades-dpkg.log
... INFO All upgrades installed
$ cat /var/run/reboot-required
*** System restart required ***
```

Updates are on, a security fix for OpenSSL was installed overnight, and a reboot is pending. She schedules it for the evening maintenance window. The package names in your log will differ.

## Try it

On an Ubuntu server or virtual machine:

1. Run `cat /etc/apt/apt.conf.d/20auto-upgrades` and check that both values are `"1"`.
2. Run `sudo unattended-upgrade --dry-run --debug 2>&1 | tail -n 5` and read the summary.
3. Run `ls /var/run/reboot-required`. "No such file or directory" means no reboot is pending.
4. Nothing was changed, so there is nothing to clean up.

## Common mistakes

- Assuming updates are on without checking `20auto-upgrades`.
- Installing updates but never rebooting, so the old kernel keeps running.
- Adding broad sources to Allowed-Origins without testing, then being surprised by a big upgrade.
- Typing `unattended-upgrades` (the package) instead of `unattended-upgrade` (the command).
- Never reading the logs, so a failing update goes unnoticed for months.

## Key terms

- **CVE**: a public ID for one known vulnerability.
- **Security repository**: the part of a distribution's repository that carries security fixes, such as Ubuntu's `-security` pocket.
- **unattended-upgrades**: Ubuntu's tool for installing updates automatically.
- **Dry run**: a run that shows what would happen without changing anything.
- **Maintenance window**: an agreed time for reboots and risky changes.
- **needrestart**: a tool that finds services and kernels still running old code.
