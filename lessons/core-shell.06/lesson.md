# Scheduling: cron and systemd timers

Your backup script works perfectly when you remember to run it. The night you forget is the night the disk fails. A scheduler runs the script for you, at the same time every night, whether you are logged in or not. Linux gives you two: **cron**, the classic one, and **systemd timers**, the newer one built into most current distributions.

Think of cron as an alarm clock on the wall: it rings on time, and that's all. A systemd timer is an alarm clock that also writes in a diary every time it rings, so you can check later that it really did.

## Cron and the crontab format

Each user has a **crontab**, a table of jobs. You edit yours with `crontab -e`, which opens it in an editor (the first time, it may ask you to choose one), and list it with `crontab -l`. When you save, cron checks the file and installs it; there is nothing to restart.

Each job is one line: five time fields, then the command.

```text
# minute  hour  day-of-month  month  day-of-week  command
  30      2     *             *      *            /usr/local/bin/backup.sh
```

| Field | Values |
|---|---|
| minute | 0 to 59 |
| hour | 0 to 23 |
| day of month | 1 to 31 |
| month | 1 to 12 |
| day of week | 0 to 7 (0 and 7 are both Sunday) |

A `*` means "every". So `30 2 * * *` is "at minute 30 of hour 2, every day": 02:30 each night, in the server's time zone. A few more patterns:

| Line starts with | Runs |
|---|---|
| `*/15 * * * *` | every 15 minutes |
| `0 9 * * 1-5` | at 09:00, Monday to Friday |
| `0 0 1 * *` | at midnight on the first day of each month |

Read the fields in order, minute first. `2 30 * * *` is not "02:30": hour 30 doesn't exist, so cron rejects the line.

## Cron gotchas

A job that works in your terminal can fail under cron, for three reasons:

- **A short PATH.** Cron starts jobs with a minimal environment. The PATH is usually just `/usr/bin:/bin`, and nothing from your `.bashrc` is loaded. Use full paths to commands and scripts, or set `PATH=` on a line at the top of the crontab.
- **No terminal.** Nobody is there to see output or answer questions. The job must run without asking anything.
- **Lost output.** Cron tries to email any output, and on most servers there is no mail system, so it disappears. Send it to a log file instead, with `>> file 2>&1` to capture both normal output and errors.

One more trap: in a crontab line, `%` has a special meaning, so `date +%F` must be written `date +\%F` there. Putting the command in a script avoids the problem.

A finished crontab:

```text
PATH=/usr/local/bin:/usr/bin:/bin
30 2 * * * /usr/local/bin/backup.sh >> "$HOME/backup.log" 2>&1
```

## systemd timers

A **systemd timer** needs two small unit files, usually in `/etc/systemd/system/`:

- a **service** (`backup.service`) that says *what* to run;
- a **timer** (`backup.timer`) that says *when*. A timer starts the service with the same name.

```ini
# /etc/systemd/system/backup.service
[Unit]
Description=Nightly backup

[Service]
Type=oneshot
ExecStart=/usr/local/bin/backup.sh
```

```ini
# /etc/systemd/system/backup.timer
[Unit]
Description=Run the nightly backup at 02:30

[Timer]
OnCalendar=*-*-* 02:30:00
Persistent=true

[Install]
WantedBy=timers.target
```

- `Type=oneshot` means the service runs a task and finishes, instead of staying up like a web server.
- `OnCalendar=*-*-* 02:30:00` reads as "any year, any month, any day, at 02:30:00". `systemd-analyze calendar '*-*-* 02:30:00'` shows when that next happens, so you can check an expression before you use it.
- `Persistent=true` remembers the last run. If the machine was off at 02:30, the job runs soon after it next starts. Cron simply skips a missed run.
- `WantedBy=timers.target` lets `enable` start the timer at every boot.

Then load the new files and switch the timer on:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now backup.timer
```

You enable the **timer**, not the service. To test the job straight away, start the service by hand with `sudo systemctl start backup.service`.

## Checking that it ran

This is where the diary helps:

```bash
systemctl list-timers backup.timer
journalctl -u backup.service
```

`systemctl list-timers` shows, for each timer, the **NEXT** run and how long is **LEFT**, the **LAST** run and how long ago it **PASSED**, the timer **UNIT** and the service it **ACTIVATES**. `journalctl -u backup.service` shows everything the script printed, with a timestamp, plus systemd's own lines saying when the run started and finished. `systemctl status backup.service` shows whether the last run succeeded.

With cron, you only get what you sent to your log file yourself.

## Choosing between cron and timers

| Cron | systemd timer |
|---|---|
| One line per job | Two unit files |
| Available almost everywhere, also without systemd | Needs systemd |
| Missed runs are skipped | `Persistent=true` catches up |
| Output only if you redirect it | Output in the journal automatically |
| No built-in status | `list-timers` and `status` |

Use cron for quick personal jobs, and on systems without systemd. Use a timer for important server jobs such as backups, where you want logs, a status and catch-up after downtime.

## Try it

You need a Linux machine where you can use `sudo` and systemd is running (`systemctl` works).

1. Run `systemd-analyze calendar '*-*-* 02:30:00'` and read the next time it shows.
2. Run `crontab -l`. If you have no crontab, it says so.
3. Run `systemctl list-timers` and find two timers the system already uses, and when they run next.
4. Pick one of those timers' services and run `journalctl -u <service name> -n 20` to read its last lines. If it shows no entries, run it again with `sudo` in front.
5. Nothing was created, so there is nothing to clean up.

## Common mistakes

- **Fields in the wrong order.** Minute comes first: `30 2 * * *` is 02:30.
- **Relying on PATH under cron.** Use full paths, or set `PATH=` in the crontab.
- **No log.** Add `>> file 2>&1`, or you'll never see an error.
- **Enabling the service instead of the timer.** Enable and start the `.timer`.
- **Forgetting `daemon-reload`.** systemd doesn't see new or changed unit files until you run it.

## Key terms

- **cron**: the classic scheduler that runs commands at set times.
- **crontab**: a user's table of cron jobs, edited with `crontab -e`.
- **Timer unit**: a systemd file that starts a service on a schedule.
- **`OnCalendar`**: the setting that gives a timer's schedule.
- **`Persistent=true`**: makes a timer catch up on a run missed while the machine was off.
- **Journal**: systemd's log, read with `journalctl`.
