# Environment profiles: /etc/profile, profile.d, bashrc and who reads what

You add `export TEAM=devops` to a file, log in again, and `echo $TEAM` prints nothing. The line is fine. It is in a file that this kind of shell never reads. Environment tasks are about choosing the right file, and the right file depends on two questions: is the shell a **login** shell, and is it **interactive**?

## Login, non-login and interactive shells

- A **login shell** is the first shell of a session: logging in on a console, over `ssh`, with `su - user`, `sudo -i` or `bash -l`.
- A **non-login shell** is any shell started inside a session: opening a new terminal tab in a desktop, typing `bash`, or `su user` without the dash.
- An **interactive** shell waits for you to type. A shell running a script, or a command given with `-c`, is non-interactive.

Bash reads different files for each case:

| Shell | System-wide files | Per-user file |
|---|---|---|
| Login | `/etc/profile`, which runs `/etc/profile.d/*.sh` | the first of `~/.bash_profile`, `~/.bash_login`, `~/.profile` |
| Interactive non-login | `/etc/bash.bashrc` (Ubuntu) or `/etc/bashrc` (RHEL family, called from `~/.bashrc`) | `~/.bashrc` |

In practice the two meet. On Ubuntu, the default `~/.profile` runs `~/.bashrc`; on the RHEL family, `~/.bash_profile` does. So a login shell usually gets both, while a non-login shell gets only the bashrc side. The safe rule: **environment variables go in profile files; aliases and functions go in bashrc files.**

## System-wide files

| File | Use it for |
|---|---|
| `/etc/profile` | the main login script; leave it alone, the package manager owns it |
| `/etc/profile.d/*.sh` | your own login settings for every user, one small file each |
| `/etc/bash.bashrc` (Ubuntu), `/etc/bashrc` (RHEL family) | aliases and prompt for every interactive bash |
| `/etc/environment` | plain `NAME=value` lines read at login by PAM, not by the shell |

`/etc/profile.d` is the place for exam tasks. A file there must end in `.sh` to be read, and it does not need to be executable, because `/etc/profile` reads it with `.` (source). Because the file is separate, a package update will not overwrite it.

`/etc/environment` is not a shell script: no `export`, no `$VAR` expansion, no commands. It is read by the `pam_env` module for logins through PAM, so it works even for programs that are not bash.

## Per-user files

- `~/.bash_profile` or `~/.profile`: login settings for one user, such as `PATH` additions. Bash reads only the first of `~/.bash_profile`, `~/.bash_login` and `~/.profile` that exists, so creating a new `~/.bash_profile` on Ubuntu silently stops `~/.profile` from being read.
- `~/.bashrc`: aliases, functions and the prompt for one user's interactive shells.

Ubuntu's default `~/.bashrc` stops early when the shell is not interactive. That is why an alias does not appear in `su - alice -c 'alias'`, but does in an interactive login.

## Defaults for new users: /etc/skel

`useradd -m` copies `/etc/skel` into each new home. Put a default `.bashrc` or `.profile` there and every **future** user gets it. Existing users keep their own copies, so change their files directly if the task includes them.

## Worked example: the two classic tasks

Task 1: "Set `TEAM=devops` for all users at login."

```bash
sudo -i
echo 'export TEAM=devops' > /etc/profile.d/team.sh
cat /etc/profile.d/team.sh
```

Task 2: "Give only user `alice` the alias `ll='ls -alF'`."

```bash
echo "alias ll='ls -alF'" >> /home/alice/.bashrc
tail -n 1 /home/alice/.bashrc
```

Append with `>>`, never `>`, or you replace alice's whole `.bashrc`. Because you write as root and only append, the file keeps alice as its owner.

## Testing a change

You never need to log out to test. First look at what you wrote: `cat` the new file and `tail` the `.bashrc`. Start the kind of shell the task describes:

```bash
su - alice -c 'echo $TEAM'      # a login shell as alice: prints devops
su - ubuntu -c 'echo $TEAM'     # any other user: also devops
sudo -iu alice                   # an interactive login as alice
type ll                          # inside it: ll is aliased to 'ls -alF'
exit
```

- The single quotes in `-c 'echo $TEAM'` matter: with double quotes, your own shell expands `$TEAM` before `su` runs.
- `bash -l` starts a login shell as yourself.
- `source ~/.bashrc` (or `. ~/.bashrc`) re-reads a file in the current shell, which is handy while editing, but it does not prove that a new login reads it.

## Try it

1. On `node1`: `echo 'export GREETING=hello' | sudo tee /etc/profile.d/greeting.sh`.
2. `bash -c 'echo $GREETING'` prints an empty line (not a login shell, and the variable is not exported from your current one).
3. `bash -l -c 'echo $GREETING'` prints `hello`.
4. `sudo su - ubuntu -c 'echo $GREETING'` also prints `hello`.
5. Clean up: `sudo rm /etc/profile.d/greeting.sh`.

## Exam tips

- "For all users at login" means a new file in `/etc/profile.d/` ending in `.sh`.
- "For one user" means that user's own `~/.bashrc` (aliases) or `~/.profile` / `~/.bash_profile` (variables).
- Test with `su - user -c '...'` in single quotes, and an interactive `sudo -iu user` for aliases.
- Append to existing dot files with `>>`; check ownership with `ls -l` if you created a new one as root.
- `/etc/skel` changes only affect users created afterwards.

## Key terms

- **Login shell**: the first shell of a session; reads `/etc/profile` and a profile file.
- **Interactive shell**: a shell that reads commands you type; reads bashrc files.
- **/etc/profile.d**: a folder of small `.sh` files that every login shell reads.
- **Source**: running a file's commands in the current shell with `.` or `source`.
