# More scheduling: at, anacron, user crontabs and proving a job ran

An exam task says: "As user alice, run /home/alice/report.sh every weekday at 06:30, and run a one-off clean-up in ten minutes." You need to know where each kind of job lives, how to schedule it for another user, and how to prove afterwards that it really ran. A job you scheduled but cannot show running is not finished.

## Where cron jobs live

| Place | Who | User field? | Edit with |
|---|---|---|---|
| A user's crontab | one user | no, it runs as that user | `crontab -e` or, as root, `crontab -e -u alice` |
| `/etc/crontab` | system | **yes** | an editor |
| `/etc/cron.d/NAME` | system, one file per job set | **yes** | an editor |
| `/etc/cron.daily/` and friends | system | no, scripts run as root | drop in an executable script |

User crontabs are stored under `/var/spool/cron/` (the exact path differs between distributions), but you never edit them there: use `crontab -e -u alice`, `crontab -l -u alice` to list and `crontab -r -u alice` to remove. System files need the extra user field between the time and the command:

```text
# /etc/cron.d/backup
30 2 * * * root /usr/local/bin/backup.sh >> /var/log/backup.log 2>&1
```

On Debian and Ubuntu, a file in `/etc/cron.d/` or a script in `/etc/cron.daily/` is skipped if its name contains a dot, so call it `backup`, not `backup.sh`.

**Who may use crontab.** If `/etc/cron.allow` exists, only the users listed in it may. Otherwise every user except those in `/etc/cron.deny` may. On a default Ubuntu or RHEL-family install, every user can.

## The five time fields

```text
minute  hour  day-of-month  month  day-of-week   command
30      6     *             *      1-5           /home/alice/report.sh
```

- `*` means every value, `1-5` a range, `1,15` a list and `*/15` every 15th value.
- Day of week runs from 0 to 7, where both 0 and 7 are Sunday.
- Special strings replace all five fields: `@reboot` (once at start-up), `@hourly`, `@daily`, `@weekly`, `@monthly` and `@yearly`.
- `%` has a special meaning in a crontab line (it starts a new line of input), so write `date +\%F` when you need it in a command.
- The full syntax is in `man 5 crontab`.

## One-off jobs with at and batch

`at` runs a command once, at a given time. The `atd` service must be running; install the `at` package if the command is missing, then run `sudo systemctl enable --now atd`.

```bash
echo 'uptime > /root/at.txt' | sudo at now + 5 minutes
sudo atq          # list queued jobs: number, time, queue, user
sudo at -c 3      # show what job 3 will run
sudo atrm 3       # remove job 3
```

You can also run `at 17:00` or `at now + 2 hours` and type the commands, then press Ctrl+D to finish. `batch` queues a job that runs as soon as the system load is low. `/etc/at.allow` and `/etc/at.deny` work like the cron files.

## anacron for machines that are not always on

cron only runs a job if the machine is on at that minute. A laptop or a lab VM that is off at 02:00 simply misses the job. **anacron** works in days instead: it records when each job last ran and runs it later if the period has passed.

`/etc/anacrontab` lines have four fields: the period in days, a delay in minutes, a job name and the command.

```text
1   5   cron.daily   run-parts /etc/cron.daily
```

On RHEL-family systems, anacron (part of cronie) runs the daily, weekly and monthly folders. On Ubuntu it does so when the `anacron` package is installed; otherwise cron runs those folders at fixed times from `/etc/crontab`.

## systemd timers

A timer is a `.timer` unit that starts a `.service` unit with the same name. `OnCalendar=` sets the time, and `Persistent=true` makes systemd run a missed job at the next boot, the same idea as anacron.

```ini
# /etc/systemd/system/report.timer
[Timer]
OnCalendar=Mon..Fri 06:30
Persistent=true

[Install]
WantedBy=timers.target
```

Check a calendar expression before you use it with `systemd-analyze calendar 'Mon..Fri 06:30'`, which prints the next time it will fire. Enable the timer, not the service: `sudo systemctl enable --now report.timer`. `systemctl list-timers` shows each timer with its last and next run.

## Proving a job ran

- **cron**: `journalctl -u cron` on Ubuntu or `journalctl -u crond` on RHEL shows a line for every job started, with the user and the command. On Ubuntu the same lines also go to `/var/log/syslog`.
- **Output**: cron and at don't show output on a terminal. Redirect it in the job itself, `>> /home/alice/cron.log 2>&1`, so there is a file to check. Without a redirect, the output is mailed to the user if mail is set up, and otherwise lost.
- **at**: the job disappears from `atq` once it has run, and its result file appears.
- **timers**: `systemctl list-timers` shows the last run, and `journalctl -u report.service` shows the job's own output.

## Try it

1. As root, give user `ubuntu` a job: `sudo crontab -e -u ubuntu` and add `*/2 * * * * date >> /home/ubuntu/cron.log 2>&1`.
2. List it with `sudo crontab -l -u ubuntu`.
3. Queue a one-off job: `echo 'date > /tmp/at-test.txt' | at now + 1 minute`, then `atq`.
4. After two minutes, check `cat /home/ubuntu/cron.log`, `cat /tmp/at-test.txt` and `journalctl -u cron --since '10 min ago'`.
5. Clean up: `sudo crontab -r -u ubuntu`, then `rm /home/ubuntu/cron.log /tmp/at-test.txt`.

## Exam tips

- **[OD]** "As user alice" means alice's own crontab: `crontab -e -u alice`, with no user field. Files in `/etc/cron.d/` need the user field.
- **[OD]** Redirect output to a log file in every scheduled job, so you and the grader can see that it ran.
- **[OD]** `at` needs `atd` running and enabled; check with `systemctl is-active atd` before you queue the job.
- **[OD]** For timers, enable the `.timer` unit, test the expression with `systemd-analyze calendar`, and check with `systemctl list-timers`.

## Key terms

- **Crontab**: a table of scheduled commands, one per line, for a user or for the system.
- **atd**: the service that runs one-off jobs queued with `at` and `batch`.
- **anacron**: a scheduler that runs daily, weekly and monthly jobs even if the machine was off at the usual time.
- **Persistent timer**: a systemd timer that catches up on a missed run at the next boot.
