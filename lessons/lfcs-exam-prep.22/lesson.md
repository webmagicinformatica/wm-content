# Time synchronisation: timedatectl and chrony

Two servers log the same request, and the timestamps are four minutes apart. A TLS certificate is rejected as "not yet valid". A cron job runs at the wrong hour. All three come from a clock that is wrong or a time zone that was never set. Linux keeps time well once it is told where to get it, and the commands to do that are short.

## Why time matters

- **Logs**: you can only follow one request across several servers if their clocks agree.
- **TLS certificates** have start and end dates. A clock that is far off makes valid certificates look expired or not yet valid.
- **Kerberos** (used with LDAP and Active Directory) rejects logins when clocks differ by more than a few minutes.
- **cron and systemd timers** run jobs by the local clock and time zone.

The system clock counts in UTC. The **time zone** only changes how that time is shown and how local times (like "02:30" in a crontab) are interpreted.

## timedatectl: the overview

```bash
timedatectl                                   # local time, UTC, time zone, sync state
timedatectl list-timezones | grep Kolkata     # find a zone name
sudo timedatectl set-timezone Asia/Kolkata    # set it (persistent)
sudo timedatectl set-ntp true                 # turn on network time sync
```

The two lines to read in `timedatectl` output are **System clock synchronized** (yes or no) and **NTP service** (active or inactive). `set-timezone` updates the `/etc/localtime` link, so the change survives a reboot. `set-ntp true` enables and starts the system's NTP service, whichever one is installed.

## chrony

**chrony** is an NTP client and server. It is the default on the RHEL family, and it is available on Ubuntu as the `chrony` package. Its daemon is `chronyd`, and `chronyc` is the command you use to talk to it.

| | RHEL family | Ubuntu |
|---|---|---|
| Configuration file | `/etc/chrony.conf` | `/etc/chrony/chrony.conf` |
| Service | `chronyd` | `chrony` |
| Install | `sudo dnf install chrony` | `sudo apt install chrony` |

Time sources are set with `server` lines (one machine) or `pool` lines (a name that resolves to several machines):

```text
server time.cloudflare.com iburst
pool 2.pool.ntp.org iburst
```

`iburst` sends a quick burst of requests at start-up, so the first synchronisation takes seconds instead of minutes. After editing the file, restart the service:

```bash
sudo systemctl restart chronyd      # RHEL family
sudo systemctl restart chrony       # Ubuntu
```

Ubuntu's configuration also reads extra files from directories named in `chrony.conf` (look for `confdir` and `sourcedir` lines), so the sources in use may come from more than one file. Adding your `server` line to the main file always works.

## Checking chrony

```bash
chronyc sources -v
chronyc tracking
```

`chronyc sources` lists each time source on a line that starts with two characters. The first is `^` for a server. The second is the state: `*` is the source chrony is synchronised to right now, `+` is a good source that is combined with it, `-` is usable but not used, and `?` means the source cannot be reached. With `-v`, a legend explains every column. A healthy system shows one `^*` line.

`chronyc tracking` shows the **Reference ID** (the current source), the **System time** offset from true time, and **Leap status**, which should be `Normal`.

## Large offsets: makestep

chrony normally corrects the clock slowly, by making it run slightly faster or slower, so that time never jumps backwards under running programs. If the clock is far off, that can take a very long time. Two options handle it:

- `makestep 1.0 3` in the configuration lets chrony step the clock if it is more than one second off during the first three updates. Most default configurations already include a line like this.
- `sudo chronyc makestep` steps the clock right now.

## systemd-timesyncd

systemd-timesyncd is a simpler client that only sets the local clock and cannot serve time to other machines. Ubuntu releases have shipped with either systemd-timesyncd or chrony as the default client, so check which one your system runs:

```bash
systemctl status chrony systemd-timesyncd
```

Its server is set in `/etc/systemd/timesyncd.conf` (`NTP=time.cloudflare.com`), and `timedatectl timesync-status` shows its state. **Run only one NTP client.** Two clients would fight over the clock. On Ubuntu, installing `chrony` removes `systemd-timesyncd` for that reason.

## Worked example

A task asks you to use `time.cloudflare.com` on an Ubuntu server, in the India time zone.

```bash
sudo timedatectl set-timezone Asia/Kolkata
sudo apt install -y chrony
echo 'server time.cloudflare.com iburst' | sudo tee -a /etc/chrony/chrony.conf
sudo systemctl restart chrony
chronyc sources               # time.cloudflare.com is listed
timedatectl                   # Time zone: Asia/Kolkata (IST, +0530), synchronized: yes
```

## Try it

1. Run `timedatectl` and note the time zone and the sync state.
2. Run `timedatectl list-timezones | grep -i europe | head`.
3. Set a different zone with `sudo timedatectl set-timezone Europe/Berlin` and run `date`.
4. If chrony runs, run `chronyc sources -v` and `chronyc tracking` and find the `^*` source.
5. Clean up: set your original zone again with `sudo timedatectl set-timezone ZONE`.

## Exam tips

- `timedatectl set-timezone` is persistent; there is no extra file to edit.
- After changing chrony's sources, restart the service and prove it with `chronyc sources`: the task is checked on the running state.
- Remember the two configuration paths: `/etc/chrony.conf` on the RHEL family and `/etc/chrony/chrony.conf` on Ubuntu.
- `man chrony.conf`, `man chronyc` and `man timedatectl` are available in the exam.

## Key terms

- **NTP**: the Network Time Protocol, used to synchronise clocks over a network.
- **chronyd / chronyc**: chrony's daemon and its control command.
- **Stratum**: how many steps a source is from a reference clock; lower is closer.
- **Slewing**: correcting the clock gradually instead of stepping it.
