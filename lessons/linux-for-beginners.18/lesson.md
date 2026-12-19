# Troubleshooting Linux like a pro: a step-by-step method

The site is down, a message says `Permission denied`, or a command fails with `No space left on device`. Beginners often start changing things at random: restart this, reinstall that, edit three files at once. Sometimes it works, and nobody knows why. Professionals are not faster because they know every error. They are faster because they follow the same method every time, and the method tells them where to look next.

## The method

Think of a visit to a good doctor. They listen to the symptoms, run a test, and treat one thing at a time, then check whether it helped. Troubleshooting a server works the same way:

1. **Read the exact error.** Copy the whole message. A file name, a line number or an error code such as `13: Permission denied` is often the answer.
2. **Reproduce it.** Make it happen again on purpose, with one command you can repeat, such as `curl -I http://localhost` or `sudo systemctl restart nginx`. That command is also your test for the fix.
3. **Check recent changes.** Most problems follow a change. What was edited, installed or updated? `ls -lt /etc/nginx/sites-available`, `history`, and `/var/log/apt/history.log` all help.
4. **Look at the logs.** `systemctl status`, `journalctl -u <unit>`, the program's own log in `/var/log`, and `dmesg` for the kernel.
5. **Change one thing at a time.** Make one change, run your test, and keep or undo the change. If you change three things and it works, you don't know which one fixed it, and the other two may cause the next problem.
6. **Write down what you found.** The symptom, the cause, the fix, and how to stop it happening again.

## A service will not start

The first command is `systemctl status <service>`. It shows whether the service is `failed`, which step failed, and the last log lines. For more, read the journal for that unit:

```bash
systemctl status nginx --no-pager
sudo journalctl -u nginx -n 50 --no-pager
sudo nginx -t
```

Many programs have a **config test** that checks the configuration without starting anything. Run it after every edit and before every restart:

| Program | Config test |
|---|---|
| nginx | `sudo nginx -t` |
| SSH server | `sudo sshd -t` |
| sudo rules | `sudo visudo -c` |

The test prints the file and line of the first problem. Fix that, test again, then restart.

## Permission denied

`Permission denied` means the user running something is not allowed to read, write or enter a file or folder. Check four things, in order:

1. **Who runs the process?** `ps -o user,cmd -C nginx` shows nginx's workers run as `www-data` on Ubuntu, not as you.
2. **Who owns the file, and what is its mode?** `ls -l /var/www/html/index.html`.
3. **Can that user enter every parent folder?** A folder needs `x` for every folder above the file. `namei -l /var/www/html/index.html` lists the owner and mode of each folder on the path.
4. **Test as that user.** `sudo -u www-data cat /var/www/html/index.html` shows the same error the program gets.

Then fix the smallest thing: one `chmod` or `chown` on the right file, not `chmod -R 777` on a whole tree.

## Disk full and out of memory

- **Disk full**: `df -h` finds the full filesystem, and `sudo du -h --max-depth=1 <mount point> | sort -h` finds the folder that fills it. If `df -h` shows free space but writes still fail, check inodes with `df -i`.
- **Out of memory**: `free -h` shows **available** memory. If a process vanished, `sudo dmesg -T | grep -i "out of memory"` shows whether the kernel's out-of-memory killer ended it.

## Network problems: the bottom-up ladder

Work from the bottom up, and stop at the first step that fails:

1. **Is the machine up?** `ping` its address (some hosts block ping, so a timeout is not proof).
2. **Is the name right?** `getent hosts example.com` or `dig example.com`.
3. **Is the port open?** On the server, `sudo ss -tlnp` shows what listens, and `sudo ufw status` shows what the firewall allows.
4. **Does the application answer?** `curl -I http://example.com`.

## Worked example: three failures, three first commands

| Symptom | First command | What it showed | Fix |
|---|---|---|---|
| `Job for nginx.service failed` after an edit | `sudo nginx -t` | `unknown directive "gzip_level"` with a file and line | Remove the bad line, `nginx -t`, restart |
| Site returns `403 Forbidden` | `sudo tail -n 5 /var/log/nginx/error.log` | `open() ... failed (13: Permission denied)` | `chmod 644` on the page |
| `No space left on device` | `df -h /` | `/` at 100% | `du` to find the big file, then remove it |

Each time, the first command came from the symptom, and the error message pointed straight at the cause.

## Write it down

Keep a short incident note, even for small problems:

```text
## 2026-12-19: site returned 403
Symptom: curl -I http://localhost -> 403 Forbidden
Cause:   index.html was mode 600, owned by root; nginx runs as www-data
Fix:     sudo chmod 644 /var/www/html/index.html
Prevent: deploy with a script that sets modes
```

After a few months, these notes become the most useful part of your runbook.

## Try it

1. Run `ps -o user,cmd -C cron` and note the user. If nginx is installed, run `ps -o user,cmd -C nginx` and compare the master and worker lines.
2. Run `namei -l /etc/passwd` and read the mode of each folder on the path.
3. Run `sudo nginx -t` or `sudo sshd -t` on a machine where the program is installed. A clean result prints nothing (sshd) or `test is successful` (nginx).
4. Write a three-line incident note for the last error you saw: symptom, cause, fix.

## Common mistakes

- Restarting a failed service again and again without reading why it failed.
- Changing several things at once.
- Testing permissions as yourself or as root instead of as the user the program runs as.
- Fixing `Permission denied` with `chmod -R 777`.
- Not writing anything down, and meeting the same problem again next month.

## Key terms

- **Reproduce**: make a problem happen again on purpose, with a command you can repeat.
- **Config test**: a command that checks a program's configuration without starting it.
- **Bottom-up ladder**: checking a network problem from the machine up to the application.
- **Incident note**: a short record of a problem's symptom, cause, fix and prevention.
