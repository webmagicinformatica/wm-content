# Lab: Back up the site every night with a systemd timer

**Goal**

You will write `/usr/local/bin/site-backup.sh`, which archives the website folder `/var/www/html` into `/var/backups/site` with the date and time in the name and keeps only the 7 newest archives. Then you will schedule it for 02:30 every night with a systemd service and timer, run it once by hand, and check the next run and the logs.

**Where and cost**

- **Environment:** your Ubuntu server `web01` in Multipass, with nginx serving `/var/www/html`.
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Complete **Lab: Make the script safe with checks, loops and functions** first.
- Everything here needs root, so most commands start with `sudo`. You will create files in `/usr/local/bin` and `/etc/systemd/system`, and archives in `/var/backups/site`.

## Write the backup script

Continue on `web01` from the previous lab.

1. Connect with `ssh web01` (or `multipass shell web01`) and open a new script as root:

   ```bash
   sudo nano /usr/local/bin/site-backup.sh
   ```

2. Paste this script, then save and exit:

   ```bash
   #!/usr/bin/env bash
   # site-backup.sh: archive the website folder and keep the 7 newest archives.
   set -euo pipefail

   src_parent="/var/www"
   src_name="html"
   dest="/var/backups/site"
   keep=7

   stamp=$(date +%F-%H%M%S)
   archive="$dest/site-$stamp.tar.gz"

   if [[ ! -d "$src_parent/$src_name" ]]; then
     echo "site-backup.sh: $src_parent/$src_name not found" >&2
     exit 1
   fi

   mkdir -p "$dest"
   tar -czf "$archive" -C "$src_parent" "$src_name"
   echo "Created $archive"

   # Newest first (the names sort by date), skip the first $keep, delete the rest.
   find "$dest" -maxdepth 1 -type f -name 'site-*.tar.gz' | sort -r | tail -n +"$((keep + 1))" |
     while read -r old; do
       rm -f -- "$old"
       echo "Removed $old"
     done
   ```

   How it works:
   - `stamp` holds the date and time, such as `2026-12-19-023000`, so two runs on the same day never overwrite each other, and the names sort in time order.
   - The `if` stops with a clear message on stderr if the website folder is missing.
   - `tar -czf` creates a gzip-compressed archive. `-C /var/www html` makes the archive contain `html/...` instead of the full path.
   - The last part lists the archives, sorts them newest first with `sort -r`, skips the first 7 with `tail -n +8`, and deletes whatever is left.
3. Make it executable and run it once by hand:

   ```bash
   sudo chmod 755 /usr/local/bin/site-backup.sh
   sudo /usr/local/bin/site-backup.sh
   ```

   It prints one line, such as `Created /var/backups/site/site-2026-12-19-151204.tar.gz`.
4. Look inside the archive:

   ```bash
   ls -l /var/backups/site
   sudo tar -tzf /var/backups/site/site-*.tar.gz
   ```

   `ls` lists one archive. `tar -tzf` lists `html/` and the files of your site, such as `html/index.html` or `html/index.nginx-debian.html`.

## Test that it keeps exactly 7

Run the script 8 more times, one second apart, so you have more than 7 archives:

```bash
for i in 1 2 3 4 5 6 7 8; do sudo /usr/local/bin/site-backup.sh; sleep 1; done
ls /var/backups/site | wc -l
```

Each run prints `Created ...`. With the first archive, that makes 9 in total, so the last two runs also print `Removed ...` with the name of the oldest archive. The count at the end is `7`.

## Create the service and the timer

1. Create the service, which says what to run:

   ```bash
   sudo nano /etc/systemd/system/site-backup.service
   ```

   ```ini
   [Unit]
   Description=Back up the website folder

   [Service]
   Type=oneshot
   ExecStart=/usr/local/bin/site-backup.sh
   ```

2. Create the timer, which says when:

   ```bash
   sudo nano /etc/systemd/system/site-backup.timer
   ```

   ```ini
   [Unit]
   Description=Back up the website folder every night at 02:30

   [Timer]
   OnCalendar=*-*-* 02:30:00
   Persistent=true

   [Install]
   WantedBy=timers.target
   ```

   `Persistent=true` matters on a Multipass server, which is often stopped at night: a missed 02:30 run happens soon after the server next starts.
3. Check the schedule, then load the new files and switch on the timer:

   ```bash
   systemd-analyze calendar '*-*-* 02:30:00'
   sudo systemctl daemon-reload
   sudo systemctl enable --now site-backup.timer
   ```

   `systemd-analyze` shows the normalized form and the next time it will elapse. `enable --now` prints a `Created symlink` line into `timers.target.wants`, which means the timer will also start at every boot. The times are in the server's time zone; `timedatectl` shows it (Multipass servers use UTC unless you changed it).

## Run it once and check

1. Start the service by hand, as the timer would:

   ```bash
   sudo systemctl start site-backup.service
   ls -l /var/backups/site
   ```

   The command returns when the backup has finished. `ls` shows a new archive at the bottom, and there are still 7.
2. Check the next run:

   ```bash
   systemctl list-timers site-backup.timer
   ```

   One row shows **NEXT** (the coming 02:30), **LEFT** (the time until then), **LAST** and **PASSED**, then the **UNIT** `site-backup.timer` and what it **ACTIVATES**, `site-backup.service`. **LAST** shows `-` or `n/a` until the timer itself has fired; a run you start by hand is not counted there.
3. Read the log of your run:

   ```bash
   sudo journalctl -u site-backup.service --no-pager
   ```

   You see `Starting site-backup.service`, the script's own `Created ...` and `Removed ...` lines, and `Finished site-backup.service`, each with a timestamp. This is the record you will read tomorrow to prove the 02:30 run happened.

**Check your work**

You are done when:

- `systemctl list-timers site-backup.timer` shows a NEXT time at 02:30.
- `ls /var/backups/site` shows dated archives named `site-<date>-<time>.tar.gz`, and `ls /var/backups/site | wc -l` prints `7`.
- `sudo journalctl -u site-backup.service` shows at least one finished run.

**Clean up**

Keep the script, the service and the timer: the capstone uses them. The archives are small; the script keeps only 7. Leave the server with `exit`. You can stop it with `multipass stop web01`; thanks to `Persistent=true`, a missed run happens when it next starts.
