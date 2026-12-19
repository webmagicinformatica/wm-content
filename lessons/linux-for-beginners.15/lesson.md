# Hardening SSH and sudo: keys only, no root login, fail2ban

Put a new server on the internet and, within minutes, its SSH log fills with failed logins for `root`, `admin` and `test` from addresses you have never seen. These are automated bots trying common passwords on every server they can find. You cannot stop them knocking, but you can make sure no knock can ever work: allow only keys, never let anyone log in directly as root, limit who may log in at all, and ban addresses that keep trying. Then do the same thinking for `sudo`. The trick is to do it without locking yourself out.

## The settings that matter

The SSH server, `sshd`, reads its settings from `/etc/ssh/sshd_config`. Four settings do most of the work:

| Setting | What it does |
|---|---|
| `PermitRootLogin no` | Nobody can log in as root over SSH. Admins log in as themselves and use `sudo`. |
| `PasswordAuthentication no` | Passwords are refused; only keys work. Guessing passwords becomes pointless. |
| `KbdInteractiveAuthentication no` | Closes the other password route, "keyboard-interactive" prompts, which can ask for a password through PAM even when `PasswordAuthentication` is off. |
| `AllowUsers asha ravi` | Only the listed users may log in over SSH, even if other accounts exist. |

Ubuntu's default `PermitRootLogin` is `prohibit-password` (root may log in with a key), and its main file already sets `KbdInteractiveAuthentication no`. Ubuntu cloud images also add `PasswordAuthentication no` in `/etc/ssh/sshd_config.d/60-cloudimg-settings.conf`. Writing all of them down yourself means the server stays safe even if one of those defaults changes. Be careful with `AllowUsers`: if your own user is not in the list, you are locked out.

## Use a drop-in file

Instead of editing the long main file, put your changes in a small file of their own, a **drop-in**, in `/etc/ssh/sshd_config.d/`. Ubuntu's `sshd_config` starts with this line:

```text
Include /etc/ssh/sshd_config.d/*.conf
```

Two rules decide which value wins:

- The files are read in name order, and the `Include` is at the top, so drop-ins are read before the rest of the main file.
- For most settings, **the first value sshd reads wins**. Later lines with the same setting are ignored.

So a file named `50-hardening.conf` beats `60-cloudimg-settings.conf` and the main file. A drop-in is also easy to review, copy to another server, or remove.

## Change it safely

A mistake in SSH settings can lock you out of a remote server, so always follow the same sequence:

1. **Keep one session open** the whole time. Changes do not close existing SSH sessions, so this one is your way back in.
2. Write the drop-in file with `sudoedit`.
3. Test the syntax: `sudo sshd -t`. It prints nothing when the files are valid, and names the file and line when something is wrong.
4. Show the settings sshd will really use: `sudo sshd -T` prints every setting in lower case, after all files are combined. Filter it with `grep`.
5. Apply the change: `sudo systemctl restart ssh`. On recent Ubuntu the service is called `ssh`, not `sshd`, and it is started on demand by a socket unit (`ssh.socket`).
6. From a **second** terminal, log in again. Only when that works do you close the first session.

## sudo: named admins, logged commands

`sudo` is the other half of access. A few habits keep it safe:

- **Named admins.** Each person who needs admin rights gets their own account and is added to the `sudo` group (`wheel` on the RHEL family). No shared admin account, so every action belongs to a person.
- **No `NOPASSWD` for people.** A rule with `NOPASSWD` lets an account run commands as root without typing its password, so a stolen session or key is instantly root. Keep it for automation accounts that really need it. Ubuntu cloud images give the default user `NOPASSWD` in `/etc/sudoers.d/90-cloud-init-users`; only remove that once the user has a password, or you lose `sudo`.
- **Edit rules with `visudo`**, which checks the syntax before saving, and put your own rules in a file under `/etc/sudoers.d/`.
- **Read the log.** Every `sudo` command is recorded with the user, the folder and the full command: in `/var/log/auth.log` on Ubuntu and Debian, `/var/log/secure` on the RHEL family, and in the systemd journal.

## fail2ban: ban the repeat offenders

**fail2ban** reads log entries and bans addresses that fail too often by adding a firewall rule. It works in **jails**: a jail is one service's rule set, combining a filter (which log lines count as failures) and an action (how to ban). Its default settings ban an address for 10 minutes after 5 failures within 10 minutes.

On Ubuntu, installing it is enough to protect SSH: the package turns on the `sshd` jail in `/etc/fail2ban/jail.d/defaults-debian.conf`. Put your own changes in a `.local` file, such as `/etc/fail2ban/jail.local`, never in `jail.conf`, which updates replace.

```bash
sudo fail2ban-client status            # lists the jails
sudo fail2ban-client status sshd       # failures, bans and banned addresses
sudo fail2ban-client set sshd unbanip 203.0.113.10
```

With keys only, guessed passwords cannot work anyway; fail2ban adds a cheap extra layer and keeps the logs quieter.

## Changing the port is not a control

Moving SSH from port 22 to, say, 2222 cuts down the noise from simple bots, but it does not protect anything. Port scanners find an open port within minutes, and a weak password on port 2222 is exactly as weak as on port 22. It also has costs: every client and firewall rule must change, and on recent Ubuntu the port is set through `ssh.socket`, which takes extra steps. Keys only, no root login and fail2ban are the real protection.

## Worked example

Ravi hardens a server while keeping his first session open:

```text
$ sudoedit /etc/ssh/sshd_config.d/50-hardening.conf
$ cat /etc/ssh/sshd_config.d/50-hardening.conf
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
$ sudo sshd -t
$ sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication|kbdinteractive'
permitrootlogin no
passwordauthentication no
kbdinteractiveauthentication no
$ sudo systemctl restart ssh
```

`sshd -t` printed nothing, so the syntax was valid, and `sshd -T` confirmed all three values. In a second terminal, Ravi logs in with his key, and a password-only attempt is refused with `Permission denied (publickey)`.

## Try it

On a test server you can reach with a key, follow the safe sequence above to add the three settings, then check them with `sudo sshd -T`. Keep the hardening in place, or remove the file with `sudo rm /etc/ssh/sshd_config.d/50-hardening.conf`, run `sudo sshd -t`, and restart `ssh` to undo it.

## Common mistakes

- Turning off passwords before key login works, then closing the only session.
- Editing the main file while a drop-in with a lower number sets the same value first, and wondering why nothing changed. `sshd -T` shows the winner.
- Restarting before running `sshd -t`.
- Adding `AllowUsers` without your own user name.
- Giving people `NOPASSWD` because typing a password is inconvenient.
- Treating a non-standard port as protection.

## Key terms

- **sshd**: the SSH server program; its service is `ssh` on Ubuntu.
- **Drop-in file**: a small settings file in a `.d` folder, read in name order.
- **Keyboard-interactive**: a login method that can prompt for a password through PAM.
- **NOPASSWD**: a sudo rule option that skips the password.
- **Jail**: a fail2ban rule set for one service: a filter plus an action.
- **Ban**: a temporary firewall block on an address.
