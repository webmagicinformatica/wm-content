# Lab: Profiles and limits for a team

**Goal**

On `node1` you will set an environment variable for every user at login, give one user an alias, and limit the processes and open files of the `devops` group. Then you will prove each setting applies, using new logins the way a grader would.

**Where and cost**

- **Environment:** `node1`, one of your Multipass lab servers. Start it with `multipass start node1` if it is stopped.
- **Time:** about 12 minutes.
- **Cost:** free.

**Before you start**

- Continue on `node1` from the previous lab, where you created group `devops` (GID 3000) and users `alice` and `bob`. Check with `getent group devops`: it ends in `alice,bob`.
- Open a shell with `multipass shell node1`, then become root:

  ```bash
  sudo -i
  ```

## A variable for every user at login

1. Create a new file in `/etc/profile.d`. Every login shell runs the `.sh` files there:

   ```bash
   echo 'export TEAM=devops' > /etc/profile.d/team.sh
   cat /etc/profile.d/team.sh
   ```

   It prints `export TEAM=devops`. The file does not need to be executable, because `/etc/profile` reads it with `.` (source).
2. Test with a new login shell as `ubuntu`. Use single quotes, so that `$TEAM` is expanded by the new shell and not by yours:

   ```bash
   su - ubuntu -c 'echo $TEAM'
   ```

   It prints `devops`. Your own current shell does not have it yet, because it started before the file existed.

## An alias for alice only

1. Append the alias to alice's own `~/.bashrc`. Use `>>`, never `>`, or you replace her whole file:

   ```bash
   echo "alias ll='ls -alF'" >> /home/alice/.bashrc
   tail -n 1 /home/alice/.bashrc
   ls -l /home/alice/.bashrc
   ```

   The last line is the alias, and the file is still owned by `alice`, because appending does not change the owner.

   Ubuntu's default `.bashrc` (copied from `/etc/skel`) already defines this same alias, so `grep -n "alias ll" /home/alice/.bashrc` shows it twice. That is harmless: the line you added is the one the task asked for, and it is what would make it work on a system whose default file lacks it.
2. Aliases belong to interactive shells, and Ubuntu's `.bashrc` stops early in a shell that is not interactive. So test in a real interactive login as alice:

   ```bash
   sudo -iu alice
   type ll
   exit
   ```

   `type ll` prints `ll is aliased to 'ls -alF'`, and `exit` brings you back to root.

## Limits for the devops group

1. Write the limits in their own file in `/etc/security/limits.d`. Each line is domain, type, item and value, and `@devops` means every member of the group:

   ```bash
   cat > /etc/security/limits.d/devops.conf <<'EOF'
   @devops    hard    nproc     50
   @devops    soft    nofile    2048
   EOF
   cat /etc/security/limits.d/devops.conf
   ```

   It shows the two lines: at most 50 processes (hard) and a soft limit of 2048 open files.
2. These limits are applied by the `pam_limits` module when a session starts, so only new logins get them. Check that `su` uses the module:

   ```bash
   grep pam_limits /etc/pam.d/su
   ```

   It prints a `session required pam_limits.so` line.

## Check both as alice

Run the check from the outline in a new login shell as alice:

```bash
su - alice -c 'echo $TEAM; ulimit -u; ulimit -Sn'
```

It prints three lines: `devops`, `50` and `2048`.

- `ulimit -u` shows the soft process limit. It prints `50` because, when the hard limit is lower than the soft one, `pam_limits` lowers the soft limit to match.
- If the third line shows another number, check that the file name ends in `.conf`, that `id alice` lists `devops`, and that the soft value is not above the hard limit (`su - alice -c 'ulimit -Hn'`): pam_limits lowers a soft value that is higher than the hard one.

Compare with a user outside the group:

```bash
su - ubuntu -c 'ulimit -u; ulimit -Sn'
```

`ubuntu` is not in `devops`, so it keeps the default limits: much larger numbers for processes, and usually `1024` for open files.

**Check your work**

As root on `node1`:

```bash
su - alice -c 'echo $TEAM; ulimit -u; ulimit -Sn'
su - ubuntu -c 'echo $TEAM'
```

- The first command prints `devops`, `50` and `2048`.
- The second prints `devops`.

**Clean up**

Keep the files: `/etc/profile.d/team.sh`, alice's alias and `/etc/security/limits.d/devops.conf` stay as they are. There is nothing else to remove. Type `exit` to leave the root shell.
