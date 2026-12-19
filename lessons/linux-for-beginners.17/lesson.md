# Capstone: build, secure and document a small web server

You have built your server one piece at a time: a team group, a web server, SSH keys, a firewall, a backup timer and automatic updates. Now imagine the server disappears tonight. Could you build an identical one tomorrow morning, without guessing, in under an hour? That is the test of real server skills, and it is what the capstone is about: plan the build in a sensible order, write it down as a **runbook**, and prove the result with an **acceptance list**.

## The brief

A small business wants a static website on its own Ubuntu server. The requirements:

- **A static site served by nginx** from `/var/www/html`.
- **A team group** (`webteam`) and a deploy user, with a shared folder the team can write to.
- **SSH keys only**: no password logins and no root logins.
- **A firewall** that allows only SSH and HTTP.
- **Automatic security updates.**
- **A nightly backup** of the site, kept for a week.

Each line is something you have already done once. The capstone puts them together, in the right order, and makes them repeatable.

## Planning in order

Build in four layers. Each one depends on the one before it, and each one can be tested before you move on.

| Order | Layer | What it covers | Why here |
|---|---|---|---|
| 1 | **Access** | Your SSH key, the admin user, the team group and deploy user | Without a reliable way in, nothing else matters |
| 2 | **Software** | nginx, installed, enabled and running | The service the server exists for |
| 3 | **Data** | The site files, and the backup script and timer | Content and a way to get it back |
| 4 | **Protection** | Firewall, SSH hardening, fail2ban, automatic updates | Tightened last, once you know access and the site work |

The order also protects you from yourself. If you turn off password logins before your key works, or enable the firewall before you allow SSH, you can lock yourself out. With access first and protection last, each lock-down step is tested against something you already know works, with a second session still open.

## What a runbook holds

A runbook is a short document that lets someone else, or you in six months, run and rebuild the server without guessing. Keep it in Markdown, next to your other notes. A good one answers five questions:

1. **What is this server?** Its name, purpose, operating system version and who looks after it.
2. **What is installed?** The packages that matter (nginx, fail2ban, unattended-upgrades) and the services and timers that should be running.
3. **Where do config and logs live?** For example `/etc/nginx/sites-available/default`, `/etc/ssh/sshd_config.d/50-hardening.conf`, `/var/log/nginx/`, and `journalctl -u site-backup`.
4. **How do I deploy?** The exact commands to publish a new version of the site.
5. **How do I restore?** Where the backups are, and the commands to put the site back from one.

Write commands, not descriptions. "Configure the firewall" is not a runbook step; `sudo ufw allow OpenSSH` is. Never put passwords, private keys or tokens in a runbook: write where they are kept instead.

## Worked example: a runbook page

```text
# web01 runbook

Purpose: the team's static site, served by nginx on port 80.
OS: Ubuntu LTS (check with: cat /etc/os-release). Admin user: ubuntu.

## Installed
nginx (enabled), fail2ban (jail sshd), unattended-upgrades,
site-backup.timer (02:30 daily, 7 copies in /var/backups/site)

## Config and logs
nginx site: /etc/nginx/sites-available/default   logs: /var/log/nginx/
SSH hardening: /etc/ssh/sshd_config.d/50-hardening.conf
Firewall: sudo ufw status (OpenSSH, 80/tcp)

## Deploy
rsync -avz site/ web01:site/   then on web01:
sudo rsync -rt --delete ~/site/ /var/www/html/

## Restore
ls -t /var/backups/site/ ; tar -tzf <archive> ; extract into the right folder
```

It fits on one screen, and every line is either a fact you can check or a command you can run.

## Checking the result: an acceptance list

An acceptance list is a set of checks, each with a command and the result that counts as a pass. Run it after a build, after a big change, and after a restore.

| Check | Command | Pass |
|---|---|---|
| Key login works | `ssh web01 hostname` from your computer | Prints the name, no password prompt |
| Password login refused | `ssh -o PubkeyAuthentication=no web01` | `Permission denied (publickey)` |
| SSH settings | `sudo sshd -T \| grep -E 'permitrootlogin\|passwordauthentication'` | Both `no` |
| Site answers | `curl -I http://<server address>` | `HTTP/1.1 200 OK` |
| Starts at boot | `systemctl is-enabled nginx` | `enabled` |
| Firewall | `sudo ufw status` | Only OpenSSH and 80/tcp allowed |
| Backup scheduled | `systemctl list-timers site-backup.timer` | A next run time is shown |
| Updates on | `cat /etc/apt/apt.conf.d/20auto-upgrades` | Both values `"1"` |

The second check matters as much as the first. A check that only proves the normal path works can't tell you whether the door you meant to close is really closed.

## A portfolio write-up

The finished server is something you can show an employer. A one-page write-up beats a list of tools:

- **What you built**, in two sentences.
- **Your decisions and why**: keys only, a drop-in SSH file, a timer rather than cron.
- **The runbook** and the **acceptance results**.
- **One problem you hit and how you solved it.** Interviewers ask about this more than anything else.

Use example addresses and names. Never publish real IP addresses, keys or usernames from a live server.

## Try it

1. On your computer, make a file `runbook.md` with the five headings: Purpose, Installed, Config and logs, Deploy, Restore.
2. Under each heading, write at least one command for your own server.
3. Add an acceptance table with at least five checks from the list above.
4. Keep the file: you will use it when you rebuild the server.

## Common mistakes

- Writing the runbook from memory after the build. Write it while you build, and copy commands you actually ran.
- Testing only the good path: key login works, but password login was never tested.
- Turning on the firewall or SSH hardening before checking access, with no second session open.
- Putting secrets in the runbook.
- Calling the backup done without ever restoring from it.

## Key terms

- **Runbook**: a short, command-level document for running, deploying and restoring a system.
- **Acceptance check**: a command plus the result that counts as a pass.
- **Rebuild**: making a new server from the runbook instead of from memory.
- **Portfolio write-up**: a one-page summary of what you built, why, and what you learned.
