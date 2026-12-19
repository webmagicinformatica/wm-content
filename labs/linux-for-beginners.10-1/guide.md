# Lab: Capstone: rebuild web01 from your runbook

**Goal**

You will write a runbook for `web01`, launch a brand-new server, `web02`, and rebuild everything on it from the runbook: the team group and folder, nginx and the site (restored from your backup), SSH key login, SSH hardening, the firewall, automatic updates and the nightly backup timer. Then you prove it with an acceptance list.

**Where and cost**

- **Environment:** your computer's terminal, `web01`, and a second Multipass server, `web02`, which you delete at the end.
- **Time:** about 30 minutes.
- **Cost:** free. `web02` uses 1 GB of memory, so both servers together need about 3 GB while they run.

**Before you start**

- Complete the earlier server labs, up to **Lab: Turn on automatic security updates**.
- Start `web01` if it is stopped (`multipass start web01`) and check that `ssh web01 hostname` prints `web01`. If it doesn't, check the address with `multipass info web01` and update `HostName` in `~/.ssh/config`.
- Commands marked **your computer** run in PowerShell (Windows) or Terminal (macOS, Linux). The others run on a server.

## Step 1: Write the runbook on web01

1. Log in with `ssh web01`. Gather the facts you will need:

   ```bash
   grep PRETTY_NAME /etc/os-release
   systemctl is-enabled nginx fail2ban site-backup.timer
   ls /etc/ssh/sshd_config.d/
   sudo ls /var/backups/site/
   sudo ufw status
   ```

   You see the Ubuntu version, `enabled` three times, your `50-hardening.conf` and dated backup archives, and the firewall `active` with OpenSSH and 80/tcp.
2. Paste this block to create `~/runbook.md`:

   ```bash
   cat > ~/runbook.md <<'EOF'
   # web01 runbook

   ## Purpose
   The team's static website, served by nginx on port 80.
   OS: <PRETTY_NAME>   Admin user: ubuntu (SSH key only)

   ## Installed and running
   - nginx (enabled), site in /var/www/html, logs in /var/log/nginx/
   - fail2ban (jail sshd), unattended-upgrades (daily security updates)
   - site-backup.timer: 02:30 daily, archives in /var/backups/site, 7 kept

   ## Users, groups and folders
   (the team setup from the permissions labs; the rebuild adds it on the new server)
   - group webteam: ubuntu, asha
   - /srv/webteam: owner root:webteam, mode 3770 (setgid and sticky bit)

   ## Config files
   - SSH: /etc/ssh/sshd_config.d/50-hardening.conf (test: sudo sshd -t)
   - Firewall: sudo ufw status (OpenSSH, 80/tcp)
   - Updates: /etc/apt/apt.conf.d/20auto-upgrades
   - Backup: /usr/local/bin/site-backup.sh, /etc/systemd/system/site-backup.service and .timer

   ## Deploy
   <the commands you used to publish the site with rsync>

   ## Restore the site
   ls -t /var/backups/site/ ; sudo tar -tzf <archive> | head ; extract into the matching folder

   ## Rebuild
   <paste each command block from the capstone lab as you run it>

   ## Acceptance checks
   <paste the checks and today's results>
   EOF
   ```

3. Open it with `nano ~/runbook.md` and replace `<PRETTY_NAME>` and the Deploy placeholder with your own details. Save with **Ctrl+O**, Enter, and quit with **Ctrl+X**.
4. Pack the files the rebuild needs, and the backups, into one archive:

   ```bash
   sudo tar -czf ~/rebuild.tar.gz /usr/local/bin/site-backup.sh /etc/systemd/system/site-backup.service /etc/systemd/system/site-backup.timer /etc/ssh/sshd_config.d/50-hardening.conf /var/backups/site
   sudo chown ubuntu:ubuntu ~/rebuild.tar.gz
   tar -tzf ~/rebuild.tar.gz
   ```

   `tar` notes that it is removing the leading `/` from names, then lists the files. If it says a file cannot be found, you named it differently in an earlier lab: find it with `ls /usr/local/bin /etc/systemd/system | grep backup` and run the command again with your name.
5. Type `exit` to return to your computer.

## Step 2: Launch web02 and let your key in

1. **Your computer:** launch the server and note its IPv4 address:

   ```bash
   multipass launch --name web02 --memory 1G --disk 10G
   multipass info web02
   ```

2. **Your computer:** print your public key and copy the whole line, which starts with `ssh-ed25519`:

   ```bash
   cat ~/.ssh/web01_ed25519.pub
   ```

3. Open a shell with `multipass shell web02` and add the key. Replace the text in quotes with the line you copied, then `exit`:

   ```bash
   echo 'ssh-ed25519 AAAA...your key... you@your-computer' >> ~/.ssh/authorized_keys
   ```

4. **Your computer:** open `~/.ssh/config` (macOS and Linux: `nano ~/.ssh/config`; Windows: `notepad $HOME\.ssh\config`), add this block, put web02's address in place of `203.0.113.12`, and save:

   ```text
   Host web02
       HostName 203.0.113.12
       User ubuntu
       IdentityFile ~/.ssh/web01_ed25519
   ```

5. **Your computer:** copy the runbook and the archive across, through your computer:

   ```bash
   scp web01:runbook.md .
   scp web01:rebuild.tar.gz .
   scp rebuild.tar.gz web02:
   ```

   The last command asks you to confirm web02's host key: type `yes`. From now on, edit the copy of `runbook.md` on your computer, in any text editor.

## Step 3: Rebuild in layers

Log in with `ssh web02`. Run each block, then paste it into the Rebuild section of `runbook.md` on your computer.

1. **Access:** the team group, the deploy user `asha` and the shared folder:

   ```bash
   sudo groupadd webteam
   sudo useradd -m -s /bin/bash -G webteam asha
   sudo usermod -aG webteam ubuntu
   sudo mkdir -p /srv/webteam
   sudo chown root:webteam /srv/webteam
   sudo chmod 3770 /srv/webteam
   ```

2. **Software:**

   ```bash
   sudo apt update
   sudo apt install -y nginx fail2ban unattended-upgrades
   ```

3. **Data:** put the files back, then restore the site from the newest backup:

   ```bash
   sudo tar -xzf ~/rebuild.tar.gz -C /
   latest=/var/backups/site/$(sudo ls -t /var/backups/site | head -n 1)
   sudo tar -tzf "$latest" | head
   ```

   Read the paths, then extract into the folder they need: paths starting `html/` need `sudo tar -xzf "$latest" -C /var/www`; paths starting `var/www/html/` need `-C /`; paths starting `./` need `-C /var/www/html`. Then `curl -s http://localhost | head -n 5` shows your own page, not the nginx welcome page.
4. **Data:** turn on the backup timer and run it once:

   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now site-backup.timer
   sudo systemctl start site-backup.service
   ls -l /var/backups/site/
   ```

   The newest archive has today's date and a time from a moment ago.
5. **Protection:** firewall, SSH hardening and updates (fail2ban started with its default `sshd` jail when it was installed). `--force` skips the warning about SSH connections, which is safe because OpenSSH is allowed first:

   ```bash
   sudo ufw allow OpenSSH
   sudo ufw allow 80/tcp
   sudo ufw --force enable
   sudo sshd -t && sudo systemctl restart ssh
   printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' | sudo tee /etc/apt/apt.conf.d/20auto-upgrades
   ```

   Keep this session open, and run the checks below from a second terminal.

## Step 4: Acceptance checks

Run each check, fix anything that fails, and paste the results into your runbook. On Windows PowerShell, type `curl.exe` instead of `curl`.

| Where | Command | Pass |
|---|---|---|
| Your computer | `ssh web02 hostname` | `web02`, no password prompt |
| Your computer | `ssh -o PubkeyAuthentication=no web02` | `Permission denied (publickey)` |
| Your computer | `curl -I http://203.0.113.12` (web02's address) | `HTTP/1.1 200 OK` |
| web02 | `systemctl is-enabled nginx fail2ban site-backup.timer` | `enabled` three times |
| web02 | `sudo sshd -T \| grep -E 'permitrootlogin\|passwordauthentication'` | Both `no` |
| web02 | `sudo ufw status` | `active`; only OpenSSH and 80/tcp allowed |
| web02 | `systemctl list-timers site-backup.timer` | A next run at 02:30 |
| web02 | `cat /etc/apt/apt.conf.d/20auto-upgrades` | Both values `"1"` |
| web02 | `getent group webteam` and `ls -ld /srv/webteam` | `asha,ubuntu`; `drwxrws--T root webteam` |
| web02 | `sudo fail2ban-client status sshd` | The `sshd` jail's status |

**Check your work**

Every check in the table passes on `web02`, and the Rebuild and Acceptance sections of `runbook.md` on your computer are filled in.

**Clean up**

**Your computer:** delete `web02`, and forget its host key (use web02's address in place of `203.0.113.12`):

```bash
multipass delete web02
multipass purge
ssh-keygen -R 203.0.113.12
```

Remove the `Host web02` block from `~/.ssh/config`. Keep `web01`, your runbook and `rebuild.tar.gz`: the next lab uses `web01`.
