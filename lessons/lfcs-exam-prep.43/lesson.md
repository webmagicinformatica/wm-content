# Exam strategy for LFCS: task order, time, verifying and persistence

Picture the last ten minutes of the exam. Three tasks are still open, one of them is half done, and you are no longer sure whether the mount you added an hour ago survives a reboot. Most marks are not lost on hard tasks. They are lost on tasks left unfinished, on changes that vanish at reboot, and on work done on the wrong host. A simple plan for the two hours prevents all three.

The facts below come from the official exam pages at the time of writing. They change, so read the current LFCS page and the candidate handbook before your exam.

## The clock: about six minutes per task

The exam has 17 to 20 tasks in 2 hours, which is roughly six minutes each. Tasks are not equally long or equally weighted, so treat six minutes as a budget, not a rule.

1. **First pass:** read each task fully. Do it now if you know exactly how. If it looks long or unclear, write its number on your list and move on.
2. **Second pass:** return to the flagged tasks, longest-value first.
3. **Last minutes:** verify, and make sure nothing you started is left half-applied.

The pass mark is 67%. You do not need every task, so skipping a task that would eat twenty minutes is a good decision, not a failure. A partly correct task may still earn part of its marks, but a task you never reach earns nothing. Alerts appear when 30, 15 and 5 minutes remain, and the timer does not stop, even for a break.

## The routine for every task

Each task names a host. You work from a base system and connect to each host in turn:

```bash
ssh node2          # the host the task names
sudo -i            # root shell
# ... do the task, make it persistent, verify ...
exit               # leave root
exit               # back to base
```

Nested ssh is not supported, so always `exit` back to the base system before connecting to the next host. Check the prompt before you type: a correct change on the wrong host scores nothing.

Copy paths, names and values exactly as the task gives them. A file called `/root/users.txt` is not `/root/user.txt`, and a grader script checks the exact name. Copy and paste in the exam terminal with Ctrl+Shift+C and Ctrl+Shift+V.

## The persistence checklist

Tasks are graded by the state of the host, and you should assume the grader may look after a reboot. Before leaving a task, ask: "Would this survive a reboot?"

| You changed | Make it persistent with | Check |
|---|---|---|
| A service | `systemctl enable --now NAME` | `systemctl is-enabled NAME` and `is-active` |
| A mount | a line in `/etc/fstab` (UUID, `nofail` where sensible) | `findmnt --verify`, `mount -a`, `findmnt /mnt/x` |
| An address or route | Netplan file or `nmcli con mod` | `ip -br a`, `ip route` |
| A kernel parameter | a file in `/etc/sysctl.d/` | `sysctl NAME` after `sysctl --system` |
| A firewall rule | `/etc/nftables.conf` with the service enabled, or `firewall-cmd --permanent` then `--reload` | `nft list ruleset`, `firewall-cmd --list-all` |
| A user or group | `useradd`, `usermod`, `chage` (already persistent) | `getent passwd`, `id`, `chage -l` |
| A container or VM | a systemd unit or `--restart`, `virsh autostart` | `systemctl is-enabled`, `virsh dominfo` |

The runtime commands (`ip addr add`, `sysctl -w`, `mount` without fstab, `nft add rule`, `systemctl start` without enable) are fine for testing, but on their own they usually lose the marks.

## Verify like a grader

Do not trust that a command worked because it printed nothing. Read the result back the way a checking script would:

- Services: `systemctl is-enabled` and `systemctl is-active`.
- Mounts: `findmnt /data` shows the source, type and options.
- Accounts: `getent passwd alice`, `id alice`, `getent group devops`.
- Network: `ip -br a`, `ip route get ADDRESS`, `ss -tlnp`.
- Files you were asked to write: `cat` them and compare with the task.

## Man pages instead of guessing

You get man pages and the documentation in `/usr/share/doc`, nothing from the web. Use them for exact syntax instead of guessing an option:

- `man 5 fstab`, `man 5 sshd_config`, `man nft`, `man 5 exports`, `man 5 crontab`, `man limits.conf`.
- `man -k keyword` (or `apropos`) when you don't know the command's name.
- Inside a man page, type `/` and a word to search, `n` for the next match, and jump to the EXAMPLES section.

A minute in a man page is cheaper than five minutes debugging a wrong option.

## Never break your own access

Some changes can lock you out of a host: a firewall with `policy drop`, a wrong `sshd_config`, a broken Netplan file. The exam also asks you not to block certain incoming ports (8080, 4505 and 4506 at the time of writing; check the current instructions) and not to stop its `certerminal` process.

- Allow SSH and established traffic before you set a drop policy.
- Run `sshd -t` before restarting SSH, and `netplan try` instead of `netplan apply`.
- Check firewall files with `nft -c -f` before loading them.
- Never reboot the base system.

## Worked example: one task, start to finish

Task: "On node2, mount the filesystem labelled DATA on /data at boot."

```bash
ssh node2
sudo -i
blkid -L DATA                     # find the device
mkdir -p /data
echo 'LABEL=DATA /data xfs defaults,nofail 0 0' >> /etc/fstab
findmnt --verify
mount -a
findmnt /data                     # verify like a grader
exit
exit
```

About two minutes, persistent, verified, and back on base.

## Try it

1. Set a timer for six minutes and pick a lab task you have done before.
2. Do it with the full routine: ssh, `sudo -i`, change, persist, verify, exit.
3. Note how long each part took, and where you hesitated.
4. Clean up: undo the change the way that lab describes.

## Common mistakes

- Doing a task on the wrong host because you didn't `exit` back to base first.
- Stopping at the runtime command: a started but not enabled service, a mount not in fstab.
- Spending twenty minutes on one task while easier ones wait.
- Typing a path or file name from memory instead of copying it from the task.
- Locking yourself out with a firewall or SSH change you didn't test.

## Key terms

- **Base system**: the machine you start on and return to between tasks.
- **Persistence**: a change that is still there after a reboot.
- **End state**: what the host looks like when the grader checks it.
- **Flagging**: noting a task to come back to later.
