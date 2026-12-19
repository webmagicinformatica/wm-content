# Lab: Fix three broken things on your server

**Goal**

You will run a short script that breaks three things on `web01`, then find and fix each problem using the troubleshooting method: read the exact error, check the logs, find the cause, change one thing at a time. You will record each cause and fix in `~/incident.md`.

**Where and cost**

- **Environment:** your Ubuntu server `web01` in Multipass, on your computer.
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Complete **Lab: Capstone: rebuild web01 from your runbook** first.
- Start `web01` if it is stopped (`multipass start web01`) and log in with `ssh web01`.
- The script only changes things on `web01`, and every change can be undone. Use it only on this practice server.

## Step 1: Record a healthy baseline

1. Check that everything works before you break it:

   ```bash
   curl -I http://localhost
   systemctl is-active nginx
   df -h /
   ```

   You see `HTTP/1.1 200 OK`, `active`, and the root filesystem's **Use%**, probably well under 50%. Note the number.
2. Create your incident notes file:

   ```bash
   printf '# Incident notes: web01\n\n' > ~/incident.md
   ```

## Step 2: Run the break script

1. Paste this whole block. It writes the script to `~/break.sh`:

   ```bash
   cat > ~/break.sh <<'EOF'
   #!/usr/bin/env bash
   # Breaks three things on purpose for the troubleshooting lab.
   set -euo pipefail
   site=/etc/nginx/sites-available/default
   page=/var/www/html/index.html

   echo 'gzip_level 5;' >> "$site"

   [ -f "$page" ] || echo '<h1>Hello from web01</h1>' > "$page"
   chown root:root "$page"
   chmod 600 "$page"

   free_mb=$(( $(df -Pk / | awk 'NR==2 {print $4}') / 1024 ))
   if [ "$free_mb" -gt 1500 ]; then
     fallocate -l "$(( free_mb - 500 ))M" /var/tmp/big.fill
   fi

   systemctl restart nginx || true
   echo "web01 has three problems now. Start from the symptoms."
   EOF
   ```

2. Run it once:

   ```bash
   sudo bash ~/break.sh
   ```

   After a moment it prints a `Job for nginx.service failed` message and then `web01 has three problems now. Start from the symptoms.` Try not to study the script: the point is to work from the symptoms, the way you would on a real server.

## Step 3: Investigate

Work through the method for each symptom. Don't fix anything until you can say what the cause is. After each fix, run your test again, and add an entry to `~/incident.md` with `nano ~/incident.md`:

```text
## 1. <short title>
Symptom: <what you saw, with the exact error>
Cause:   <what was wrong>
Fix:     <the command you ran>
```

**Symptom 1: the site is down.**

1. Reproduce it with `curl -I http://localhost`. Read the exact error.
2. Read the service's state and logs: `systemctl status nginx --no-pager` and `sudo journalctl -u nginx -n 20 --no-pager`. Which step failed?
3. Run the program's own config test. Which file and which line does it name?
4. Fix that one line, test the config again, restart the service and check `systemctl is-active nginx`.

**Symptom 2: the site answers, but not with your page.**

Once nginx runs again, run `curl -I http://localhost` again. Read the status code. Then ask the four permission questions: who runs the worker processes, who owns the file and what is its mode, can that user enter every parent folder, and what happens when you test as that user? The nginx error log in `/var/log/nginx/` records the exact reason.

**Symptom 3: the disk.**

Run the disk check from your baseline, `df -h /`, and compare it with the number you noted. If it changed, narrow it down from `/` one level at a time with `sudo du`, until you find what is using the space. Check what it is with `ls -lh` before you remove anything.

## Hints

Read these only if you are stuck for more than a few minutes.

- **Symptom 1:** the config test is `sudo nginx -t`. It reports an unknown directive. Open the file it names and go to the line number it gives, usually the last line of the file.
- **Symptom 2:** a `403 Forbidden` status means nginx is running but refuses the request. `sudo tail -n 5 /var/log/nginx/error.log` shows `(13: Permission denied)`. The workers run as `www-data`: compare that with `ls -l /var/www/html/index.html`.
- **Symptom 3:** start with `sudo du -h --max-depth=1 /var | sort -h`. One folder under `/var` is far bigger than in your health check from earlier.

## The fixes

Check your own answers against these.

1. **A bad directive in the nginx config.** The script added `gzip_level 5;` to the end of `/etc/nginx/sites-available/default`. That directive doesn't exist (the real one is `gzip_comp_level`), so the config test before start failed and nginx stayed down. Remove the line, test and restart:

   ```bash
   sudo sed -i '/^gzip_level 5;$/d' /etc/nginx/sites-available/default
   sudo nginx -t
   sudo systemctl restart nginx
   ```

2. **The page is unreadable to nginx.** `index.html` is owned by `root` with mode `600` (`-rw-------`), so only root can read it, and the nginx workers run as `www-data`. Give everyone read access again:

   ```bash
   sudo chmod 644 /var/www/html/index.html
   curl -I http://localhost
   ```

   The status is `200 OK` again. `chmod 777` would also "work", but it lets anyone change your page.
3. **A huge file filled the disk.** `/var/tmp/big.fill` took nearly all the free space. Remove it and check:

   ```bash
   ls -lh /var/tmp/big.fill
   sudo rm /var/tmp/big.fill
   df -h /
   ```

   **Use%** is back to your baseline.

## Step 4: Run the acceptance checks again

On `web01`, run `systemctl is-active nginx` (`active`), `curl -I http://localhost` (`HTTP/1.1 200 OK`) and `df -h /` (your baseline). From your computer, `ssh web01 hostname` still prints `web01`, and `curl -I http://203.0.113.10`, with your web01 address in place of `203.0.113.10` (`curl.exe` on Windows PowerShell), returns `200 OK`. Read `~/incident.md` one last time and add a **Prevent** line to each entry, such as "run `nginx -t` before every restart".

**Check your work**

- `systemctl is-active nginx` prints `active`, and `curl -I http://localhost` returns `HTTP/1.1 200 OK`.
- `df -h /` shows the same **Use%** as your baseline.
- `cat ~/incident.md` lists three problems, each with its cause and fix.

**Clean up**

Delete the script with `rm ~/break.sh`. Copy your notes to your computer for your portfolio: on your computer, run `scp web01:incident.md .`

When you have finished the course, delete the server from your computer's terminal:

```bash
multipass delete web01
multipass purge
```

Also remove the `Host web01` block from `~/.ssh/config`. Keep your runbook and incident notes: they are the record of what you built.
