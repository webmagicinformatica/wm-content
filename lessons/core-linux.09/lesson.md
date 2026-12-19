# Services with systemd and logs with journalctl

You installed a web server, and the site works. Then the machine restarts, and the site is gone. Or you change one line of configuration, restart the server, and it refuses to come back. On almost every modern Linux distribution, the program that starts, stops and watches these background services is **systemd**, and its logs are read with **journalctl**. Learn a handful of commands from each and you can run a service, make it survive a reboot, and find out why it failed.

## systemd and units

systemd is the first process the kernel starts, so it has PID 1. It starts everything else at boot and keeps track of it while the machine runs. It manages things called **units**, each described by a small text file:

| Unit type | Ends in | What it is |
|---|---|---|
| Service | `.service` | A program that runs in the background, such as a web server or the SSH server |
| Timer | `.timer` | A schedule that starts a service at set times |
| Target | `.target` | A group of units started together; `multi-user.target` is a normal server boot |

Packages put their unit files in `/usr/lib/systemd/system/`. Your own changes and additions go in `/etc/systemd/system/`, which takes priority. After you edit a unit file, run `sudo systemctl daemon-reload` so systemd reads it again.

## Controlling a service: systemctl

`systemctl` is the command you use to talk to systemd. You can leave off the `.service` ending.

| Command | What it does |
|---|---|
| `systemctl status nginx` | Shows whether it runs, since when, its main PID and its last log lines |
| `sudo systemctl start nginx` | Starts it now |
| `sudo systemctl stop nginx` | Stops it now |
| `sudo systemctl restart nginx` | Stops it and starts it again |
| `sudo systemctl reload nginx` | Asks it to reread its configuration without stopping; not every service supports this |

`status` opens in a pager when the output is long. Press `q` to leave it, or add `--no-pager`.

## enable vs start

This is the pair that confuses most people. `start` runs the service **now**. `enable` makes it start **at boot**. Think of a to-do list: `enable` puts a task on tomorrow's list, while `start` does it right away. Neither one does the other's job.

- `sudo systemctl enable nginx`: start at every boot (it creates a link in a `.wants` folder of a target)
- `sudo systemctl disable nginx`: don't start at boot; a running service keeps running
- `sudo systemctl enable --now nginx`: both at once, the usual choice for a new service
- `systemctl is-active nginx` prints `active` or `inactive` (or `failed`)
- `systemctl is-enabled nginx` prints `enabled` or `disabled`
- `systemctl --failed` lists every unit that has failed

The two `is-` commands print one word, so they are handy in scripts and quick checks.

## Reading logs: journalctl

systemd collects the output of every service in the **journal**. `journalctl` reads it. Add `sudo` to be sure you see every message, because some users only see their own.

| Option | Shows |
|---|---|
| `-u nginx` | Only the messages from one unit |
| `-f` | New messages as they arrive, like `tail -f`; Ctrl+C stops |
| `-n 50` | The last 50 lines |
| `--since "10 min ago"` | Messages after a time; `--since today` also works |
| `-p err` | Only messages of priority error or worse |
| `-b` | Messages since the last boot; `-b -1` is the boot before |

Options combine: `sudo journalctl -u nginx --since today -p err` answers "what went wrong with nginx today".

## Worked example: a service that will not start

You edit a configuration file, restart the service, and get an error. Read the status first:

```text
$ sudo systemctl restart nginx
Job for nginx.service failed because the control process exited with error code.
See "systemctl status nginx.service" and "journalctl -xeu nginx.service" for details.

$ systemctl status nginx --no-pager
× nginx.service - A high performance web server and a reverse proxy server
     Loaded: loaded (/usr/lib/systemd/system/nginx.service; enabled; preset: enabled)
     Active: failed (Result: exit-code) since ...
    Process: 2310 ExecStartPre=/usr/sbin/nginx -t -q ... (code=exited, status=1/FAILURE)
... nginx: [emerg] unknown directive "gzip_level" in /etc/nginx/sites-enabled/default:90
```

Read it top down:

- **Loaded** says where the unit file is and that it is `enabled`, so the problem is not the boot setting.
- **Active: failed (Result: exit-code)** says a program exited with an error.
- **Process ... status=1/FAILURE** names the step that failed: the configuration test that runs before the server starts.
- **The last log lines** give the reason, with a file and a line number.

For more lines, run `sudo journalctl -u nginx -n 30`. Fix line 90 of that file, check the configuration with the program's own test (`sudo nginx -t` for nginx), then `sudo systemctl restart nginx` and `systemctl is-active nginx`. One change, one test, one restart.

## Try it

You need a Linux machine where systemd is running (a VM or a server, not a container). These steps use the `cron` service, which most Ubuntu and Debian systems already have; if `systemctl status cron` says the unit was not found, use any service from `systemctl list-units --type=service`.

1. Run `systemctl status cron` and find the **Loaded** and **Active** lines.
2. Run `systemctl is-active cron` and `systemctl is-enabled cron`.
3. Stop it with `sudo systemctl stop cron`, then check `systemctl is-active cron` again. It prints `inactive`.
4. Start it with `sudo systemctl start cron`.
5. Read its logs: `sudo journalctl -u cron -n 20`, then `sudo journalctl -u cron --since today`.
6. Clean up: make sure it is running again with `systemctl is-active cron`. It should print `active`.

## Common mistakes

- Running `enable` and expecting the service to run now. Use `enable --now`, or `start` as well.
- Restarting again and again without reading `status` or the journal. The reason is usually in the last log lines.
- Editing a unit file and forgetting `sudo systemctl daemon-reload`.
- Running `journalctl` without `-u` and scrolling through everything. Filter by unit, time and priority.
- Using `restart` on a busy service when `reload` would apply the change without dropping connections.

## Key terms

- **systemd**: the init system and service manager; it runs as PID 1.
- **Unit**: something systemd manages, described by a unit file: a service, a timer or a target.
- **Enable / start**: start at boot / start now.
- **Journal**: systemd's central log, read with `journalctl`.
- **Target**: a group of units started together, such as `multi-user.target`.
