# Write your own systemd service: unit files, drop-ins and dependencies

You have a small program that must run all the time on a server. Today you start it by hand in a terminal, and it stops when you log out, when it crashes or when the server reboots. An exam task phrases the same need as "make this program run as a service that starts at boot". The answer is a **unit file**: a short text file that tells systemd what to run, as which user, when to start it and what to do if it stops.

## Where unit files live

systemd reads units from several directories. Two matter most:

| Directory | Who writes it | Notes |
|---|---|---|
| `/usr/lib/systemd/system/` | packages | Overwritten by package updates. Don't edit files here. |
| `/etc/systemd/system/` | you, the administrator | A file here with the same name **wins** over the package's copy. |

On Ubuntu you may also see `/lib/systemd/system/`; on current releases `/lib` is a link to `/usr/lib`, so it is the same place. Your own services always go in `/etc/systemd/system/`.

## A minimal service unit

Here is a complete unit for a small web server, saved as `/etc/systemd/system/webdemo.service`:

```ini
[Unit]
Description=Demo web server
After=network.target

[Service]
ExecStart=/usr/bin/python3 -m http.server 8000 --directory /srv/www
User=nobody
Restart=on-failure
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

- **[Unit]** describes the unit and its relations. `Description` is the name shown by `systemctl status`. `After=network.target` orders the start after basic networking is set up.
- **[Service]** says what to run. `ExecStart` needs an absolute path to the program. `User` runs it as that account instead of root. `Restart=on-failure` restarts it when it exits with an error or is killed by a signal. `Environment` sets a variable for the process; repeat the line for more variables.
- **[Install]** is only read by `systemctl enable`. `WantedBy=multi-user.target` means "start this when the system reaches the normal multi-user state", which is the usual boot target on a server.

The full list of options is in `man systemd.unit`, `man systemd.service` and `man systemd.exec`.

## Load, start and enable

systemd keeps its own copy of every unit in memory. After you create or change a unit file, tell it to read the files again:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now webdemo.service
systemctl is-enabled webdemo     # enabled
systemctl is-active webdemo      # active
systemctl status webdemo
```

`enable` creates a link in `/etc/systemd/system/multi-user.target.wants/`, so the unit starts at every boot. `--now` also starts it at once. Without `--now`, enable does nothing until the next boot, and `start` alone does nothing for the next boot. An exam task that says "start at boot" is checked with `is-enabled`, so do both.

## Change a unit with a drop-in

To change a unit, especially one that came from a package, don't edit the original. Add a **drop-in**: a small file that overrides only the settings you name.

```bash
sudo systemctl edit webdemo
```

This opens an editor on `/etc/systemd/system/webdemo.service.d/override.conf`. Type only the section and the lines you change, for example:

```ini
[Service]
Environment=PYTHONUNBUFFERED=0
Restart=always
```

When you save, systemd reloads its configuration for you. If you write a drop-in file by hand instead, run `systemctl daemon-reload` yourself. To see the merged result, run `systemctl cat webdemo`: it prints the main file and then each drop-in with its path. `systemctl status` also lists the drop-in under a `Drop-In:` heading.

Some settings are lists. To replace `ExecStart` rather than add a second one, clear it first with an empty line:

```ini
[Service]
ExecStart=
ExecStart=/usr/bin/python3 -m http.server 9000 --directory /srv/www
```

`systemctl edit --full webdemo` is the other choice: it copies the whole unit to `/etc/systemd/system/` and lets you edit all of it. That copy then hides any later package changes, so prefer a drop-in.

## Dependencies, ordering and targets

Two separate questions describe how units relate:

- **Does unit A need unit B?** `Wants=B` starts B too, but A keeps running if B fails. `Requires=B` is stronger: if B fails to start or is stopped, A is stopped as well. Prefer `Wants` unless A truly cannot work without B.
- **In which order do they start?** `After=B` starts A once B has finished starting; `Before=B` is the reverse. Ordering is separate from need, so the common pair is `Wants=B` or `Requires=B` together with `After=B`.

A **target** is a unit that groups others and marks a state of the system, such as `multi-user.target` (text mode, networking, services) or `graphical.target` (the same plus a desktop). `systemctl get-default` shows which target the system boots into, and `sudo systemctl set-default multi-user.target` changes it.

## Masking a unit

`disable` only removes the boot links: the unit can still be started by hand or pulled in by another unit. `sudo systemctl mask name` links the unit to `/dev/null`, so nothing can start it at all. `systemctl unmask name` undoes it. Use masking when two services must never run together, for example two time services.

## Try it

1. Create a folder and a page: `sudo mkdir -p /srv/www && echo hello | sudo tee /srv/www/index.html`.
2. Write the unit above to `/etc/systemd/system/webdemo.service` with `sudo nano`.
3. Run `sudo systemctl daemon-reload` and `sudo systemctl enable --now webdemo`.
4. Check with `curl http://localhost:8000` and `systemctl status webdemo`.
5. Run `sudo systemctl edit webdemo`, add the `ExecStart=` pair above for port 9000, save, then run `sudo systemctl restart webdemo` and `curl http://localhost:9000`.
6. Run `systemctl cat webdemo` and find the drop-in.
7. Clean up: `sudo systemctl disable --now webdemo`, `sudo rm -r /etc/systemd/system/webdemo.service /etc/systemd/system/webdemo.service.d /srv/www`, then `sudo systemctl daemon-reload`.

## Exam tips

- **[OD] [EC]** "Start at boot" means `enable`; "running now" means `start`. Use `enable --now` and check both with `is-enabled` and `is-active`.
- **[OD]** Put your own units and changes in `/etc/systemd/system/`, never in `/usr/lib/systemd/system/`.
- **[EC]** After editing a unit file by hand, run `systemctl daemon-reload`, or systemd keeps using the old copy and warns you in `status`.
- **[OD]** To change one setting of a packaged service, use `systemctl edit` and check the result with `systemctl cat`.
- **[EC]** Syntax is in `man systemd.service` and `man systemd.unit`; `/usr/lib/systemd/system/` holds many real examples to copy from.

## Key terms

- **Unit file**: a text file that describes something systemd manages, such as a service, a timer or a target.
- **Drop-in**: a file in `NAME.service.d/` that overrides selected settings of a unit.
- **Target**: a unit that groups other units and represents a system state.
- **Masking**: linking a unit to `/dev/null` so that it cannot be started.
