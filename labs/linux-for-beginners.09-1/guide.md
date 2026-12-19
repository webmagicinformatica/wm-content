# Lab: Lock down SSH on your server

**Goal**

You will harden SSH on `web01`: turn off root login and every kind of password login in a drop-in file, test the change with `sshd -t` and `sshd -T`, apply it while keeping a safety session open, and prove from a second terminal that your key still works and passwords are refused. Then you will install fail2ban and read the status of its `sshd` jail.

**Where and cost**

- **Environment:** your Ubuntu server `web01`, running in Multipass on your computer, and a terminal on your computer (Terminal on macOS and Linux, PowerShell on Windows).
- **Time:** about 15 minutes.
- **Cost:** free. Multipass and Ubuntu cost nothing; the server uses your computer's memory and disk while it runs.

**Before you start**

- Complete the networking labs: `ssh web01` must log you in with your key (set up in **Lab: Log in to your server with an SSH key**), and ufw must be on with OpenSSH allowed.
- If `web01` is stopped, start it from your computer's terminal with `multipass start web01`. If `ssh web01` stops working after a restart, the address may have changed: run `multipass info web01` and update the `HostName` line in `~/.ssh/config`.
- **Important:** a mistake in SSH settings can lock you out. Keep one session open from start to finish, and do not close it until a second terminal proves you can still log in.

## Open your safety session and look at the current settings

1. On your computer, open a terminal and log in:

   ```bash
   ssh web01
   ```

   The prompt changes to `ubuntu@web01:~$`. This is **session 1**. Leave it open for the whole lab.
2. See which drop-in files exist:

   ```bash
   ls /etc/ssh/sshd_config.d/
   ```

   You see `60-cloudimg-settings.conf`, which the Ubuntu cloud image adds. It holds `PasswordAuthentication no`.
3. Check that the main config file reads that folder first:

   ```bash
   grep -n Include /etc/ssh/sshd_config
   ```

   You see a line like `12:Include /etc/ssh/sshd_config.d/*.conf`, near the top of the file.
4. Show the values sshd uses now:

   ```bash
   sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication|kbdinteractiveauthentication'
   ```

   You see `permitrootlogin without-password` (another name for `prohibit-password`: root may log in with a key), `passwordauthentication no` and `kbdinteractiveauthentication no`. Root login is the one to close.

## Write the hardening drop-in

1. Create the file with `sudoedit`:

   ```bash
   sudoedit /etc/ssh/sshd_config.d/50-hardening.conf
   ```

   On Ubuntu it opens in nano unless you have chosen another editor. Type these three lines:

   ```text
   PermitRootLogin no
   PasswordAuthentication no
   KbdInteractiveAuthentication no
   ```

   Save with Ctrl+O and Enter, and exit with Ctrl+X.

   If you prefer to paste instead of typing, this one command writes the same file:

   ```bash
   printf '%s\n' 'PermitRootLogin no' 'PasswordAuthentication no' 'KbdInteractiveAuthentication no' | sudo tee /etc/ssh/sshd_config.d/50-hardening.conf
   ```

   `tee` prints the three lines as it writes them to the file.

2. Check the file with `cat /etc/ssh/sshd_config.d/50-hardening.conf`. It shows exactly the three lines. The name starts with `50`, so it is read before `60-cloudimg-settings.conf`, and for these settings the first value read wins.

## Test, then apply

1. Test the syntax of all the SSH config files:

   ```bash
   sudo sshd -t
   ```

   It prints **nothing**: that means valid. An error such as `Bad configuration option` names the file and line; fix it with `sudoedit` and test again. Never restart while it reports an error.
2. Check the values sshd will use:

   ```bash
   sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication|kbdinteractiveauthentication'
   ```

   All three lines now end in `no`.
3. Apply the change:

   ```bash
   sudo systemctl restart ssh
   ```

   It prints nothing, and session 1 stays connected. On Ubuntu the service is called `ssh`, and it is started by `ssh.socket`.

## Prove it from a second terminal

1. On your computer, open a **new** terminal window (session 2). Keep session 1 open.
2. Log in with your key as usual:

   ```bash
   ssh web01
   ```

   You get the `ubuntu@web01:~$` prompt. Key login still works. Type `exit` to leave this session.
3. Now try to log in without using your key, as a password-guessing bot would:

   ```bash
   ssh -o PubkeyAuthentication=no web01
   ```

   It ends at once with `ubuntu@<address>: Permission denied (publickey).`, without ever asking for a password: the server only offers key login. Run this test once or twice only. fail2ban, which you install next, can ban an address that fails repeatedly.

If step 2 fails, undo the change in session 1: `sudo rm /etc/ssh/sshd_config.d/50-hardening.conf`, then `sudo systemctl restart ssh`.

## Install fail2ban

Do this in session 1.

1. Install the package:

   ```bash
   sudo apt update
   sudo apt install -y fail2ban
   ```

   The service starts by itself after the install, and Ubuntu's package turns on the `sshd` jail in `/etc/fail2ban/jail.d/defaults-debian.conf`.
2. Wait a few seconds, then list the jails:

   ```bash
   sudo fail2ban-client status
   ```

   You see `Number of jail: 1` and `Jail list: sshd`. If it says it cannot reach the socket, wait a few seconds and try again.
3. Read the `sshd` jail's status:

   ```bash
   sudo fail2ban-client status sshd
   ```

   Under `Filter` you see counts of failed logins (`Currently failed`, `Total failed`). Under `Actions` you see `Currently banned`, `Total banned` and `Banned IP list`, which is probably empty.

If your own computer ever gets banned, wait 10 minutes for the default ban to end, or unban it from an open session. Run `echo $SSH_CLIENT` there: the first word is your computer's address as `web01` sees it. Then unban it, replacing `192.0.2.10` with that address:

```bash
sudo fail2ban-client set sshd unbanip 192.0.2.10
```

**Check your work**

You are done when:

- In session 1, this shows `permitrootlogin no` and `passwordauthentication no`:

  ```bash
  sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication'
  ```

- In a new terminal on your computer, `ssh web01` still logs you in with your key.
- `sudo fail2ban-client status sshd` shows the jail's status.

Only now close session 1 with `exit`.

**Clean up**

Keep the hardening in place: leave `50-hardening.conf` and fail2ban installed. Later labs log in with `ssh web01`, which keeps working. If you are not going on to the next lab now, stop the server from your computer with `multipass stop web01`.
