# Lab: Schedule jobs and tune the kernel persistently

**Goal**

On node1 you will give user alice a cron job that runs every 2 minutes, queue a one-off `at` job, and turn on IPv4 forwarding both now and for every boot. Then you reboot node1 and prove that all three worked, the way an exam grader would check them.

**Where and cost**

- **Environment:** your lab server node1 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes, including a few minutes of waiting for the jobs to run.
- **Cost:** free.

**Before you start**

- User alice exists on node1 from the lab on accounts and ACLs. Check with `getent passwd alice`; it prints one line.
- Open a root shell on node1:

  ```bash
  multipass shell node1
  sudo -i
  ```

## Give alice a cron job

1. Open alice's crontab as root. `-u alice` edits her table, so the job runs as alice:

   ```bash
   crontab -e -u alice
   ```

   If you are asked to choose an editor, pick `nano`. Add this line at the end of the file, then save and quit (Ctrl+O, Enter, Ctrl+X):

   ```text
   */2 * * * * date >> /home/alice/cron.log 2>&1
   ```

   The fields are minute, hour, day of month, month and day of week; `*/2` in the minute field means every second minute. There is no user field in a personal crontab. crontab prints `crontab: installing new crontab`.

   **Fallback without an editor** (adds the line to whatever alice already has):

   ```bash
   (crontab -l -u alice 2>/dev/null; echo '*/2 * * * * date >> /home/alice/cron.log 2>&1') | crontab -u alice -
   ```

2. Check it:

   ```bash
   crontab -l -u alice
   ```

   The last line is your entry.

## Queue a one-off job with at

1. Make sure `at` and its service are present and running:

   ```bash
   command -v at || { apt update && apt install -y at; }
   systemctl enable --now atd
   systemctl is-active atd
   ```

   The last command prints `active`.

2. Queue the job for 3 minutes from now. As root, the job runs as root and may write to `/root`:

   ```bash
   echo 'uptime > /root/at.txt' | at now + 3 minutes
   ```

   at prints a warning that commands will be executed using `/bin/sh`, then `job 1 at` and the time.

3. List the queue:

   ```bash
   atq
   ```

   One line shows the job number, the time it will run, the queue letter `a` and the user `root`. To see what it will run, use `at -c 1 | tail -n 3` (use your job number).

## Turn on IPv4 forwarding, now and for good

1. Read the current value:

   ```bash
   sysctl net.ipv4.ip_forward
   ```

   It prints `net.ipv4.ip_forward = 0`.

2. Change it at runtime:

   ```bash
   sysctl -w net.ipv4.ip_forward=1
   ```

   It prints `net.ipv4.ip_forward = 1`. This alone is lost at the next reboot.

3. Make it persistent with your own file in `/etc/sysctl.d`, then load all configuration files the way the boot does:

   ```bash
   echo 'net.ipv4.ip_forward = 1' > /etc/sysctl.d/90-lfcs.conf
   sysctl --system | grep -A1 90-lfcs
   ```

   You see `* Applying /etc/sysctl.d/90-lfcs.conf ...` followed by `net.ipv4.ip_forward = 1`. If another line for `ip_forward` appears later in the full `sysctl --system` output with a different value, a file read after yours overrides it: rename yours with a higher number.

## Wait for the jobs, then reboot

1. Wait until the at job has run and cron has written at least once:

   ```bash
   sleep 180; atq; ls -l /root/at.txt; cat /home/alice/cron.log
   ```

   `atq` prints nothing (the job has left the queue), `/root/at.txt` exists, and `cron.log` has one or more date lines. If `cron.log` is still missing, wait another 2 minutes and look again.

2. Find the proof in the journal:

   ```bash
   journalctl -u cron --since '10 min ago' --no-pager | grep alice
   journalctl -u atd --since '10 min ago' --no-pager
   ```

   The cron lines read `(alice) CMD (date >> /home/alice/cron.log 2>&1)`.

3. Reboot node1:

   ```bash
   reboot
   ```

   Your shell closes. Wait about a minute, then on your computer open a new shell and become root again:

   ```bash
   multipass shell node1
   sudo -i
   ```

**Check your work**

As root on node1, after the reboot:

```bash
sysctl net.ipv4.ip_forward
ls -l /root/at.txt; cat /root/at.txt
wc -l /home/alice/cron.log; sleep 125; wc -l /home/alice/cron.log
```

- `sysctl` prints `net.ipv4.ip_forward = 1`, so the setting survived the reboot.
- `/root/at.txt` exists and holds one `uptime` line.
- The second line count of `/home/alice/cron.log` is higher than the first, so alice's job keeps running after the reboot.

**Clean up**

Remove alice's cron job, which would otherwise keep writing every 2 minutes:

```bash
crontab -r -u alice
crontab -l -u alice
```

The second command prints `no crontab for alice`. You can delete `/home/alice/cron.log` and `/root/at.txt` too. **Keep** `/etc/sysctl.d/90-lfcs.conf`: the routing lab needs IPv4 forwarding on node1. Type `exit` twice to leave node1.
