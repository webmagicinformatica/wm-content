# Domain review: Operations Deployment and Users and Groups

You read a task: "Make sure the backup timer runs after a reboot." Do you know the first command to type, the file that makes it persistent and the command that proves it? If you hesitate, that is a topic to revise. This review covers Operations Deployment (25% of the exam) and Users and Groups (10%) as a cheat sheet in three columns: **the command**, **the persistent file** and **the check**.

## Operations Deployment: kernel, services and jobs

| Task | Command | Persistent file or step | Check |
|---|---|---|---|
| Kernel parameter | `sysctl -w net.ipv4.ip_forward=1` | `/etc/sysctl.d/90-lab.conf`, then `sysctl --system` | `sysctl net.ipv4.ip_forward` |
| Load a module at boot | `modprobe NAME` | `/etc/modules-load.d/NAME.conf` | `lsmod` |
| Your own service | write the unit, `systemctl daemon-reload` | `/etc/systemd/system/NAME.service`, `systemctl enable --now` | `systemctl is-enabled`, `is-active` |
| Change a packaged unit | `systemctl edit NAME` | drop-in `override.conf` | `systemctl cat NAME` |
| Why a service failed | `systemctl status NAME` | fix the config, `restart` | `journalctl -u NAME -b` |
| Recurring job | `crontab -e -u USER` | user crontab, or `/etc/cron.d/FILE` with a user field | `crontab -l -u USER`, the job's log |
| One-off job | `at now + 5 minutes` | `atd` enabled | `atq` |
| Timer | `.timer` plus `.service` | `systemctl enable --now NAME.timer` | `systemctl list-timers` |

## Operations Deployment: software, recovery, VMs, containers and SELinux

| Task | Command | Persistent file or step | Check |
|---|---|---|---|
| Install a package | `apt install` / `dnf install` | already persistent | `dpkg -l` / `rpm -q` |
| Who owns a file | `dpkg -S FILE` / `rpm -qf FILE` | none | the output |
| Hold a version | `apt-mark hold PKG` / `dnf versionlock add PKG` | stored by the tool | `apt-mark showhold` / `dnf versionlock list` |
| Add a repository | a file in `/etc/apt/sources.list.d/` or `/etc/yum.repos.d/` | the file | `apt policy` / `dnf repolist` |
| Boot parameter | `e` in GRUB for one boot | `/etc/default/grub` then `update-grub` or `grub2-mkconfig`, or `grubby` | `cat /proc/cmdline` after a reboot |
| Repair a filesystem | `fsck` (ext4) / `xfs_repair` (XFS), unmounted | fix `/etc/fstab` if needed | `findmnt --verify` |
| Import a VM | `virt-install --import ...` | `virsh autostart NAME` | `virsh dominfo NAME` |
| Container at boot | `podman run -d --name web -p 8080:80 ...` | a Quadlet file or a generated unit, enabled; Docker: `--restart=always` | `systemctl status`, `podman ps` |
| SELinux file context | `semanage fcontext -a -t TYPE 'PATH(/.*)?'` | `restorecon -Rv PATH` | `ls -Z` |
| SELinux boolean | `setsebool -P NAME on` | `-P` stores it | `getsebool NAME` |
| SELinux port | `semanage port -a -t TYPE -p tcp PORT` | stored in policy | `semanage port -l` |
| SELinux mode | `setenforce 1` | `/etc/selinux/config` | `getenforce` |

Two traps come up again and again. `chcon` changes a file context only until the next relabel, so use `semanage fcontext` and `restorecon`. And `setsebool` without `-P` is lost at reboot.

## Users and Groups

| Task | Command | Persistent file or step | Check |
|---|---|---|---|
| Create a user | `useradd -m -s /bin/bash -u 2001 -G devops alice` | `/etc/passwd`, `/etc/shadow` | `getent passwd alice`, `id alice` |
| Add to a group | `usermod -aG devops bob` | `/etc/group` | `id bob` |
| Group with a GID | `groupadd -g 3000 devops` | `/etc/group` | `getent group devops` |
| Password ageing | `chage -M 60 -W 7 alice` | `/etc/shadow` | `chage -l alice` |
| Lock an account | `usermod -L bob` or `passwd -l bob` | `/etc/shadow` | `passwd -S bob` |
| Variable for all users | a script in `/etc/profile.d/` | the file | `su - USER -c 'echo $VAR'` |
| Alias for one user | `~/.bashrc` of that user | the file | `su - USER -c 'alias'` |
| Resource limit | `/etc/security/limits.d/NAME.conf` | the file | `su - USER -c 'ulimit -a'` |
| Folder ACL | `setfacl -m u:ubuntu:rx DIR`, `setfacl -d -m u:ubuntu:rx DIR` | stored on the filesystem | `getfacl DIR` |
| LDAP accounts | `/etc/sssd/sssd.conf` mode 600 | `authselect select sssd with-mkhomedir` (RHEL) or `pam-auth-update` (Ubuntu), `systemctl enable --now sssd` | `getent passwd ldapuser`, `id ldapuser` |

The trap here is `usermod -G` without `-a`: it replaces the user's supplementary groups instead of adding one.

## A rapid-fire drill

Read each task and say the first command before reading the answer.

1. "Allow IP forwarding, persistently." `echo 'net.ipv4.ip_forward = 1' > /etc/sysctl.d/90-lab.conf`, then `sysctl --system`.
2. "Make nginx start at boot." `systemctl enable --now nginx`.
3. "Find why `myapp` failed." `systemctl status myapp`, then `journalctl -u myapp -b`.
4. "Run a script every 15 minutes as user alice." `crontab -e -u alice` with `*/15 * * * * /path/script`.
5. "Which package provides `/usr/bin/dig`?" `dpkg -S /usr/bin/dig` or `rpm -qf /usr/bin/dig`.
6. "httpd must serve files from /srv/web." `semanage fcontext -a -t httpd_sys_content_t '/srv/web(/.*)?'`, then `restorecon -Rv /srv/web`.
7. "Create user carol with UID 4001 in group ops." `useradd -m -u 4001 -G ops carol`.
8. "Carol's password must expire every 90 days." `chage -M 90 carol`.
9. "Give ubuntu read access to new files in /srv/team." `setfacl -d -m u:ubuntu:r /srv/team`.
10. "The VM web1 must start with the host." `virsh autostart web1`.

Mark the ones that made you hesitate. Those are your revision list.

## Try it

1. Copy the three column headings onto paper: command, persistent file, check.
2. Without looking, fill one row for each topic in this review.
3. Compare with the tables, and repeat any row you got wrong on a lab server.
4. Clean up: undo any test changes as the matching lab describes.

## Exam tips

- For every Operations Deployment task, finish with the persistence step: enable, `-P`, a file in `.d`, or autostart.
- Prefer drop-ins and `.d` files over editing packaged files; they are easier to check and to undo.
- For Users and Groups, `getent`, `id`, `chage -l` and `getfacl` are your proof.
- Test profile and limit changes with a fresh login (`su - USER`), not in your current shell.
- The syntax is in `man 5 crontab`, `man systemd.unit`, `man 5 sysctl.d`, `man limits.conf`, `man useradd` and `man setfacl`.

## Key terms

- **Persistent**: still in effect after a reboot.
- **Drop-in**: a small file that adds to a main configuration.
- **Supplementary group**: an extra group a user belongs to, besides the primary group.
- **Default ACL**: an ACL on a directory that new files inside it inherit.
