# Troubleshoot a service that won't start: status, journal, config tests and ports

You run `systemctl restart nginx` and get one line back: "Job for nginx.service failed because the control process exited with error code." The message tells you that something went wrong, not what. An exam task often starts exactly here: a service is broken, and you must find the cause, fix it and make sure it still runs after a reboot. A fixed order of checks gets you to the cause quickly.

## A method in three steps

1. **Read the status.** `systemctl status nginx` shows `Active: failed`, the exit code of the main process and the last few log lines. Often the cause is already on screen.
2. **Read the journal for this unit and this boot.** `journalctl -u nginx -b -e` shows only that unit's messages (`-u`), only since the current boot (`-b`), and jumps to the end (`-e`). Add `--no-pager` to print it all at once, or `-p err` to see only errors.
3. **Test the configuration.** Most daemons can check their own files without starting:

| Service | Config test |
|---|---|
| nginx | `nginx -t` |
| OpenSSH | `sshd -t` |
| Apache | `apachectl configtest` (or `httpd -t` on RHEL) |
| BIND | `named-checkconf` |
| systemd units | `systemd-analyze verify name.service` |

The test prints the file and line number of the first error. Fix it, test again, then restart.

## What usually stops a service

When the configuration test passes but the service still fails, the cause is usually something the application needs from the system. The journal names it if you read the exact words.

| Journal says | Likely cause | Check with |
|---|---|---|
| `Address already in use` | another program holds the port | `sudo ss -tlnp` |
| `Permission denied` | wrong owner or mode on a file or folder | `ls -l`, `namei -l /path/to/file` |
| `No such file or directory` | a missing directory, log folder or binary | `ls -ld`, the unit's `ExecStart` path |
| `avc: denied` (RHEL family) | an SELinux denial | `ausearch -m AVC -ts recent` |
| `Too many open files` | a resource limit | `systemctl show -p LimitNOFILE name` |

`namei -l` is handy for permission problems: it lists every directory on the path with its owner and mode, so you see which one blocks the service user. SELinux and limits each have their own lessons; here it is enough to recognise the words.

## Failed units and the start limit

- `systemctl list-units --failed` (or `systemctl --failed`) lists every unit in the failed state. It is a quick first command on a host you don't know.
- When a service crashes and restarts several times quickly, systemd stops trying and reports that the start request was repeated too quickly. After you fix the cause, run `systemctl reset-failed name` to clear the counter and the failed state, then start it again.

## Dependencies and starting too early

Some services fail only at boot, because they start before something they need is ready.

- `systemctl list-dependencies name` shows what a unit pulls in; add `--reverse` to see what depends on it.
- `network.target` only means that network management has started, not that addresses are configured. A service that must connect to another host at start needs `Wants=network-online.target` and `After=network-online.target` in a drop-in.

## Worked example: nginx and a busy port

nginx fails to start after someone tested another web server on the same host.

```bash
systemctl status nginx
journalctl -u nginx -b -e --no-pager
```

The journal shows `bind() to 0.0.0.0:80 failed (98: Address already in use)`. Find the program on port 80:

```bash
sudo ss -tlnp | grep ':80 '
```

The `users:` column names the process, for example `apache2` with its PID. Decide which service should own the port. Here nginx should, so stop the other one and stop it starting at boot, then check nginx's configuration and start it:

```bash
sudo systemctl disable --now apache2
sudo nginx -t
sudo systemctl restart nginx
systemctl is-active nginx
systemctl is-enabled nginx
```

Disabling the other service matters: if it stays enabled, it may grab port 80 first at the next boot and nginx fails again.

## Make sure the fix survives a reboot

A grader checks the host after the task, often after a reboot. Before you move on:

- `systemctl is-enabled name` prints `enabled`, and `is-active` prints `active`.
- The fix is in a file (a config file, a unit or a drop-in), not only in a running process.
- Anything that conflicted with the service is disabled or reconfigured.

In your lab you can prove it with a reboot. In the exam, a careful check of these points is the safer habit.

## Try it

On an Ubuntu test server:

1. Install nginx: `sudo apt install -y nginx`. It starts and listens on port 80.
2. Stop it: `sudo systemctl stop nginx`.
3. Take the port with another program: `sudo python3 -m http.server 80 > /dev/null 2>&1 &`.
4. Run `sudo systemctl start nginx`. It fails.
5. Follow the method: `systemctl status nginx`, then `journalctl -u nginx -b -e --no-pager`, and find the `Address already in use` line.
6. Run `sudo ss -tlnp | grep ':80 '` and note the `python3` process.
7. Stop it with `sudo pkill -f 'http.server 80'`, then `sudo systemctl start nginx` and `systemctl is-active nginx`.
8. Clean up: if you installed nginx only for this, run `sudo apt remove -y nginx`.

## Exam tips

- **[EC]** Read the journal before you change anything: `journalctl -u name -b -e`. The exact error words point to the cause.
- **[EC]** Run the daemon's own config test (`nginx -t`, `sshd -t`) after every edit and before every restart.
- **[OD]** For "address already in use", `sudo ss -tlnp` names the process holding the port; disable the conflicting service, don't just kill it.
- **[OD]** After a crash loop, `systemctl reset-failed name` clears the failed state so the service can start again.
- **[EC] [OD]** Finish with `is-enabled` and `is-active`: the task is graded on the state after the fix, including after a reboot.

## Key terms

- **Failed state**: what systemd records when a unit's process exits with an error or cannot start.
- **Config test**: a daemon option that checks its configuration files without starting the service.
- **Start limit**: the rule that stops systemd from restarting a unit that fails too often in a short time.
- **network-online.target**: a target reached when the network is configured, for services that need a working connection at start.
