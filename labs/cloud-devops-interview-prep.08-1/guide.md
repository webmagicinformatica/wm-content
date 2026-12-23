# Lab: Diagnose a full disk and a stopped service

**Goal:** Practise the clarify, isolate, fix, prevent method on a real Linux machine. A setup script fills a folder with large log files and stops a small web service. You find what filled the disk with `df` and `du`, clean it up safely, find out why the service doesn't answer with `curl`, `ps` and `ss`, start it again, and record every step in `docs/troubleshooting-notes.md`.

**Where and cost:** A GitHub Codespace on your `devops-portfolio-app` repository. Allow about 15 minutes. Codespaces usage counts against your personal account's free monthly allowance; check your current usage in your account's billing settings on github.com, and stop the Codespace when you finish. The lab uses about 1.5 GB of disk space in a dedicated folder, `~/lab-disk`, and the clean-up command removes all of it.

## Before you start

- You need the public `devops-portfolio-app` repository from the portfolio project.
- Open it on github.com, click **Code > Codespaces**, and open your existing Codespace (or click **Create codespace on main**).
- Open a terminal in the Codespace with **Terminal > New Terminal**. The prompt shows the user `codespace`.
- Codespaces don't run systemd, so this lab uses a plain background process instead of a system service. The commands you use to investigate (`curl`, `ps`, `ss`, `df`, `du`, `lsof`) are the same ones you would use on a server.

## Step 1: Run the setup script

1. Create the setup script. Copy the whole block into the terminal and press Enter:

   ```bash
   cat > ~/lab-setup.sh <<'SETUP'
   #!/usr/bin/env bash
   # Lab setup: creates about 1.5 GB of files in ~/lab-disk only.
   LAB="$HOME/lab-disk"
   FREE_MB=$(df -Pm "$HOME" | awk 'NR==2 {print $4}')
   echo "Free space for your home folder: ${FREE_MB} MB"
   if [ "$FREE_MB" -lt 4000 ]; then
     echo "Less than 4 GB free. Stopping here; nothing was created."
     exit 1
   fi
   mkdir -p "$LAB/logs/archive" "$LAB/www"
   echo "<h1>lab web service is up</h1>" > "$LAB/www/index.html"
   cat > "$LAB/start-web.sh" <<'EOS'
   #!/usr/bin/env bash
   nohup python3 -m http.server 8080 --directory "$HOME/lab-disk/www" >> "$HOME/lab-disk/web.log" 2>&1 &
   echo "web service started with PID $!"
   EOS
   chmod +x "$LAB/start-web.sh"
   "$LAB/start-web.sh"
   for d in 01 02 03; do
     fallocate -l 400M "$LAB/logs/archive/app-2026-12-$d.log" 2>/dev/null \
       || dd if=/dev/zero of="$LAB/logs/archive/app-2026-12-$d.log" bs=1M count=400 status=none
   done
   fallocate -l 300M "$LAB/logs/app.log" 2>/dev/null \
     || dd if=/dev/zero of="$LAB/logs/app.log" bs=1M count=300 status=none
   # a small "app" that keeps app.log open and writes to it every 5 seconds
   nohup bash -c 'exec 3>>"$HOME/lab-disk/logs/app.log"; while true; do date >&3; sleep 5; done' lab-log-writer > /dev/null 2>&1 &
   sleep 1
   pkill -f "http.server 8080"
   echo "$(date) web service stopped unexpectedly" >> "$LAB/web.log"
   echo "Setup done. Users say the disk is filling up and the web service on port 8080 is down."
   SETUP
   ```

   Nothing is printed yet; this only writes the file `~/lab-setup.sh`.

2. Run it:

   ```bash
   bash ~/lab-setup.sh
   ```

   You should see your free space in MB, a line saying the web service started with a PID, and finally "Setup done...". If you see "Less than 4 GB free", nothing was created: free some space in your Codespace first, then run it again.

## Step 2: Clarify

Before you run any checks, write down what you know, the way you would in an interview:

- **What is broken:** disk use has grown, and the web service on port 8080 does not answer.
- **For whom:** everyone who uses this machine.
- **Since when:** since the setup script ran.
- **What changed:** new files and processes, which you are about to find.

## Step 3: Find what filled the disk

1. Check disk use for the filesystem that holds your home folder:

   ```bash
   df -h ~
   ```

   Note the **Used** and **Use%** values. On a real server in this kind of incident, `Use%` would be at or near 100%. Here the lab only adds 1.5 GB so it stays safe, so you look for what grew.

2. Find the biggest folders in your home folder:

   ```bash
   du -sh ~/* 2>/dev/null | sort -h
   ```

   The last line (the largest) should be `~/lab-disk`, at about 1.5 GB.

3. Go one level deeper, then one more:

   ```bash
   du -sh ~/lab-disk/* | sort -h
   du -sh ~/lab-disk/logs/app.log ~/lab-disk/logs/archive/* | sort -h
   ```

   You should see three archived files of about 400 MB each in `logs/archive`, and `logs/app.log` at about 300 MB.

4. Before you delete anything, check whether a process still has a file open:

   ```bash
   lsof ~/lab-disk/logs/app.log
   ```

   You should see `bash` (and sometimes `sleep`) with `3w` in the FD column: a process is writing to `app.log`. If `lsof` is not installed, run `find /proc/[0-9]*/fd -lname '*app.log*' 2>/dev/null` instead; any result means the file is open. Running `lsof` on an archived file prints nothing, so nothing uses them.

## Step 4: Clean up safely

1. Delete the old archived logs, which nothing has open:

   ```bash
   rm ~/lab-disk/logs/archive/app-2026-12-*.log
   ```

2. Empty the active log instead of deleting it, because a process still writes to it:

   ```bash
   truncate -s 0 ~/lab-disk/logs/app.log
   ```

   If you deleted it with `rm`, the space would not come back until the writing process closed the file. You would then find it with `lsof +L1`.

3. Check the result:

   ```bash
   df -h ~
   du -sh ~/lab-disk
   lsof +L1 2>/dev/null | grep lab-disk
   ```

   `Used` in `df` should be about 1.5 GB lower than before, `~/lab-disk` should be only a few kilobytes, and the last command should print nothing (no deleted files are still held open).

## Step 5: Find why the service doesn't answer

1. Try the service:

   ```bash
   curl -sS http://localhost:8080/
   ```

   You should see an error saying curl failed to connect to port 8080 (connection refused, or "Couldn't connect to server"). Nothing is listening.

2. Check whether the process is running:

   ```bash
   ps aux | grep "[h]ttp.server"
   ```

   No output: the process is not running. (The square brackets stop `grep` from matching itself.)

3. Check what listens on port 8080:

   ```bash
   ss -tlnp | grep 8080
   ```

   No output: no process listens on that port.

4. Read the service's log:

   ```bash
   tail -n 5 ~/lab-disk/web.log
   ```

   The last line says the web service stopped unexpectedly. In a real incident, this is where a stack trace or "address already in use" would appear.

5. Start the service again with its start script:

   ```bash
   cat ~/lab-disk/start-web.sh
   ~/lab-disk/start-web.sh
   ```

6. Verify it from all three angles:

   ```bash
   curl -s http://localhost:8080/
   ps aux | grep "[h]ttp.server"
   ss -tlnp | grep 8080
   ```

   `curl` returns `<h1>lab web service is up</h1>`, `ps` shows a `python3 -m http.server 8080` process, and `ss` shows a `LISTEN` line for port 8080 owned by `python3`.

## Step 6: Write your troubleshooting notes

1. In the Explorer, open the `docs` folder of `devops-portfolio-app` (create it if it doesn't exist) and create a file named `troubleshooting-notes.md`.
2. Paste this template and fill it in with what you saw, in order:

   ```markdown
   # Troubleshooting notes

   ## Case 1: disk filling up
   - Clarify: what was broken, for whom, since when, what changed
   - Isolate: df -h showed ... ; du -sh pointed to ... ; lsof showed app.log was open by ...
   - Fix: deleted the archived logs; truncated app.log instead of deleting it
   - Prevent: log rotation for the app's logs; an alert when disk use passes a threshold

   ## Case 2: web service not answering on port 8080
   - Clarify: ...
   - Isolate: curl gave ... ; ps showed ... ; ss showed ... ; web.log said ...
   - Fix: started the service with start-web.sh; verified with curl, ps and ss
   - Prevent: a process supervisor that restarts the service; a health check and an alert
   ```

3. Commit and push:

   ```bash
   cd /workspaces/devops-portfolio-app
   git add docs/troubleshooting-notes.md
   git commit -m "Add troubleshooting notes: full disk and stopped service"
   git push
   ```

## Check your work

- `df -h ~` shows disk use back to where it was before the setup script, and `du -sh ~/lab-disk` is only a few kilobytes.
- `curl -s http://localhost:8080/` returns the page, and `ss -tlnp | grep 8080` shows the listener.
- `docs/troubleshooting-notes.md` on github.com records each check and fix in order, under clarify, isolate, fix and prevent.

## Clean up

1. Stop both lab processes and remove the lab folder and the setup script:

   ```bash
   pkill -f lab-log-writer; pkill -f "http.server 8080"; rm -rf ~/lab-disk ~/lab-setup.sh
   ```

   Then `ps aux | grep -E "[l]ab-log-writer|[h]ttp.server"` should print nothing.

2. Keep `docs/troubleshooting-notes.md`: the next lab adds two more cases to it.
3. If you are not going straight on to the next lab, stop the Codespace: on github.com go to **Your codespaces**, click **...** next to it and choose **Stop codespace**.
