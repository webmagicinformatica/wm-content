# Lab: Turn on automatic security updates

**Goal**

You will make sure `web01` installs security updates by itself every day: check that `unattended-upgrades` is installed and switched on, read the two files that control it, run a dry run to see what it would install, and check whether the server is waiting for a reboot and what was updated recently.

**Where and cost**

- **Environment:** your Ubuntu server `web01` in Multipass, reached from a terminal on your computer with `ssh web01`.
- **Time:** about 12 minutes. The dry run alone can take a few minutes.
- **Cost:** free.

**Before you start**

- Complete **Lab: Lock down SSH on your server**. `ssh web01` logs you in with your key.
- If `web01` is stopped, run `multipass start web01` on your computer first. If `ssh web01` stops working after a restart, check the address with `multipass info web01` and update `~/.ssh/config`.
- Log in with `ssh web01`. Every command in this lab runs on `web01`, at the `ubuntu@web01:~$` prompt.

## Check that unattended-upgrades is installed and on

1. Check the package:

   ```bash
   dpkg -l unattended-upgrades
   ```

   The last line starts with `ii`, which means installed, followed by the package name and its version. Ubuntu cloud images include it.

   If instead you see `no packages found matching unattended-upgrades`, install it and switch it on. The second command shows a question, "Automatically download and install stable updates?": choose **Yes** with the arrow keys and press Enter.

   ```bash
   sudo apt update
   sudo apt install -y unattended-upgrades
   sudo dpkg-reconfigure -plow unattended-upgrades
   ```

2. Check the timers that run the daily jobs:

   ```bash
   systemctl list-timers 'apt-daily*' --no-pager
   ```

   You see two rows, `apt-daily.timer` (refreshes the package lists) and `apt-daily-upgrade.timer` (installs the upgrades), each with a `NEXT` time when it will run.

## Read the two config files

1. Read the switch file:

   ```bash
   cat /etc/apt/apt.conf.d/20auto-upgrades
   ```

   You see two lines:

   ```text
   APT::Periodic::Update-Package-Lists "1";
   APT::Periodic::Unattended-Upgrade "1";
   ```

   `"1"` means every day. The first line refreshes the package lists and the second installs the allowed upgrades. If either says `"0"`, run `sudo dpkg-reconfigure -plow unattended-upgrades` and choose **Yes**, then check again.
2. Look at the lines that matter in the main config file:

   ```bash
   grep -E 'security";|Automatic-Reboot "' /etc/apt/apt.conf.d/50unattended-upgrades
   ```

   You see the allowed sources that end in `security`, such as `"${distro_id}:${distro_codename}-security";`, and the line `//Unattended-Upgrade::Automatic-Reboot "false";`. The `//` makes it a comment, so the default applies: updates are installed, but the server never reboots by itself. (The ESM lines only do anything with Ubuntu Pro.)
3. If you want to read the whole file, open it with `less /etc/apt/apt.conf.d/50unattended-upgrades`. Look for the commented-out `-updates` line in the `Allowed-Origins` block: ordinary bug-fix updates are not installed automatically. Press `q` to quit. Do not change anything in this lab.

## Run a dry run

1. Ask unattended-upgrades what it would do now, without installing anything. The command name is singular, `unattended-upgrade`. The full output is very long, so `grep` keeps only the summary lines:

   ```bash
   sudo unattended-upgrade --dry-run --debug 2>&1 | grep -E 'Allowed origins|Packages that will be upgraded|No packages found|InstCount'
   ```

   It can take a few minutes; wait for the prompt to come back. You see:
   - `Allowed origins are:` followed by your release's sources, including one ending in `-security`, such as `a=noble-security` (the name depends on your Ubuntu release);
   - then either `No packages found that can be upgraded unattended and no pending auto-removals`, or `Packages that will be upgraded:` followed by package names;
   - and, when there were packages, a last line like `InstCount=0 DelCount=0 BrokenCount=0`. `BrokenCount=0` means nothing would break.

   Nothing is installed in a dry run, even if the full output says `All upgrades installed`.
2. If the command prints `Lock could not be acquired`, the real daily job or another `apt` command is running. Wait a minute and run it again.

## Check for a pending reboot and read the logs

1. Check whether an update is waiting for a reboot:

   ```bash
   ls /var/run/reboot-required
   ```

   If it prints `No such file or directory`, no reboot is needed. If it prints the file name, see which packages asked for it with `cat /var/run/reboot-required.pkgs`. That list often includes a `linux-image` package: a new kernel.
2. If the file exists, reboot now: this is your maintenance window. Run `sudo reboot`. Your session closes. Wait about a minute, then log in again with `ssh web01`, and run `ls /var/run/reboot-required` again: the file is gone.
3. See which running services still use old libraries, if `needrestart` is installed:

   ```bash
   sudo needrestart -r l
   ```

   `-r l` only lists; it restarts nothing. You see sections such as `No services need to be restarted.`, or a list of services. If the command is not found, skip this step.
4. Read the last lines of the unattended-upgrades log:

   ```bash
   sudo tail -n 5 /var/log/unattended-upgrades/unattended-upgrades.log
   ```

   Each line starts with a date and time. You will probably see your own dry run from a few minutes ago, and maybe earlier automatic runs.
5. Read the history of every `apt` change, automatic or by hand:

   ```bash
   tail -n 20 /var/log/apt/history.log
   ```

   Each change is a block with `Start-Date`, `Commandline`, the packages installed or upgraded, and `End-Date`. One of the recent blocks is `apt install -y fail2ban` from the previous lab.

**Check your work**

You are done when:

- `cat /etc/apt/apt.conf.d/20auto-upgrades` shows both settings set to `"1"`.
- The dry run finished and returned to the prompt without an error, showing `Allowed origins are:` with a `-security` source.

**Clean up**

Nothing to clean up: you only read files, and automatic updates stay on. Type `exit` to leave `web01`. If you are done for today, stop the server from your computer with `multipass stop web01`.
