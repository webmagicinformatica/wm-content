# Lab: Create a service, break it and fix it

**Goal**

You will turn a small script on node1 into a systemd service called `heartbeat` that runs as the unprivileged user `nobody`, starts at boot and restarts on failure. It will fail on purpose because `nobody` cannot write its log file. You will find the error in the journal, fix the ownership, and then change the service's interval with a drop-in.

**Where and cost**

- **Environment:** your lab server node1 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- node1 exists from the lab that built node1 and node2. If it is stopped, run `multipass start node1` on your computer.
- Open a shell on it and become root, as you would in the exam:

  ```bash
  multipass shell node1
  sudo -i
  ```

  The prompt ends in `root@node1:~#`. Every command below runs as root.

## Write the script

1. Create `/usr/local/bin/heartbeat.sh`. It appends the date to the log every `INTERVAL` seconds, 10 if the variable is not set, and stops with an error if a write fails (`set -e`):

   ```bash
   cat > /usr/local/bin/heartbeat.sh <<'EOF'
   #!/bin/bash
   set -e
   INTERVAL="${INTERVAL:-10}"
   while true; do
     date >> /var/log/heartbeat.log
     sleep "$INTERVAL"
   done
   EOF
   chmod 755 /usr/local/bin/heartbeat.sh
   ```

2. Check it:

   ```bash
   ls -l /usr/local/bin/heartbeat.sh
   ```

   The mode is `-rwxr-xr-x` and the owner is `root`.

## Create and start the service

1. Write the unit file in the administrator's directory:

   ```bash
   cat > /etc/systemd/system/heartbeat.service <<'EOF'
   [Unit]
   Description=Heartbeat logger
   After=network.target

   [Service]
   ExecStart=/usr/local/bin/heartbeat.sh
   User=nobody
   Restart=on-failure

   [Install]
   WantedBy=multi-user.target
   EOF
   ```

2. Make systemd read it, then enable and start it in one step:

   ```bash
   systemctl daemon-reload
   systemctl enable --now heartbeat
   ```

   `enable` prints a `Created symlink` line for `multi-user.target.wants`.

3. Look at its state:

   ```bash
   systemctl status heartbeat --no-pager
   ```

   Within a few seconds the service shows `Active: failed`, or `activating (auto-restart)` if you are quick. Run the command again after 10 seconds if it still says activating. The service is broken: that is the point of this lab.

## Find the error and fix it

1. Read the journal for this unit and this boot, jumping to the end:

   ```bash
   journalctl -u heartbeat -b -e --no-pager
   ```

   You see lines like `heartbeat.sh[1234]: /usr/local/bin/heartbeat.sh: line 5: /var/log/heartbeat.log: Permission denied`, then `Main process exited, code=exited, status=1/FAILURE` and several `Scheduled restart job` lines. Finally systemd reports that the start request was repeated too quickly and gives up.

2. Confirm the cause. The service user `nobody` may not create files in `/var/log`, which only root can write:

   ```bash
   ls -ld /var/log
   ```

   The owner is `root` and others have no `w`.

3. Fix it by creating the log file and giving it to `nobody`. `nobody:` (with the colon) also sets the user's own group, which is `nogroup` on Ubuntu and `nobody` on Rocky Linux:

   ```bash
   touch /var/log/heartbeat.log
   chown nobody: /var/log/heartbeat.log
   ls -l /var/log/heartbeat.log
   ```

   The owner column now shows `nobody`.

4. Clear the failed state and the restart counter, then start the service again:

   ```bash
   systemctl reset-failed heartbeat
   systemctl restart heartbeat
   systemctl is-active heartbeat
   ```

   It prints `active`.

5. Watch the log grow:

   ```bash
   sleep 21; cat /var/log/heartbeat.log
   ```

   You see two or three date lines about 10 seconds apart.

## Change the interval with a drop-in

1. Open a drop-in for the unit:

   ```bash
   systemctl edit heartbeat
   ```

   An editor opens on `/etc/systemd/system/heartbeat.service.d/override.conf`. Type these two lines in the space between the comment lines at the top (anything below the second comment is ignored):

   ```ini
   [Service]
   Environment=INTERVAL=5
   ```

   Save and quit (in nano: Ctrl+O, Enter, Ctrl+X). `systemctl edit` reloads systemd's configuration for you.

   **Fallback without an editor:**

   ```bash
   mkdir -p /etc/systemd/system/heartbeat.service.d
   printf '[Service]\nEnvironment=INTERVAL=5\n' > /etc/systemd/system/heartbeat.service.d/override.conf
   systemctl daemon-reload
   ```

2. See the merged unit:

   ```bash
   systemctl cat heartbeat
   ```

   It prints `# /etc/systemd/system/heartbeat.service` with your unit, then `# /etc/systemd/system/heartbeat.service.d/override.conf` with the `Environment=INTERVAL=5` line.

3. A running process keeps its old environment, so restart it and check the value systemd passes:

   ```bash
   systemctl restart heartbeat
   systemctl show -p Environment heartbeat
   ```

   It prints `Environment=INTERVAL=5`. `systemctl status heartbeat` also lists the drop-in under `Drop-In:`.

4. Check the new spacing:

   ```bash
   sleep 11; tail -n 3 /var/log/heartbeat.log
   ```

   The newest lines are about 5 seconds apart.

**Check your work**

Run these as root on node1:

```bash
systemctl is-enabled heartbeat
systemctl is-active heartbeat
wc -l /var/log/heartbeat.log; sleep 10; wc -l /var/log/heartbeat.log
```

- `is-enabled` prints `enabled` and `is-active` prints `active`.
- The second line count is higher than the first, so `/var/log/heartbeat.log` keeps growing.

**Clean up**

The next lab doesn't use this service, so remove it completely:

```bash
systemctl disable --now heartbeat
rm -r /etc/systemd/system/heartbeat.service /etc/systemd/system/heartbeat.service.d
rm /usr/local/bin/heartbeat.sh
systemctl daemon-reload
```

`systemctl status heartbeat` now reports that the unit could not be found. You can also delete the log with `rm /var/log/heartbeat.log`. Type `exit` twice to leave the root shell and node1. Keep node1 and node2: the next labs use them.
