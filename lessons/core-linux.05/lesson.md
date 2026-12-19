# Users, groups and sudo

A new colleague joins the team and needs to log in to a server, edit the website files and restart the web server now and then. You could give them the root password, but then everyone who knows it can do anything, and nobody can tell who did what. Linux has a better way: a user account for each person, groups for shared access, and `sudo` for admin tasks.

## Users and UIDs

Every account has a name and a number, the **UID** (user ID). Linux checks the number, not the name, when it decides what you may do.

- **root** is UID 0. It can read, change or delete anything. Any account with UID 0 has root's powers, whatever its name.
- **System users** have low UIDs. They run services, such as a web server, and usually can't log in.
- **Regular users**, people, start at UID 1000 on most distributions.

Three files hold the account data:

| File | Holds | Who can read it |
|---|---|---|
| `/etc/passwd` | one line per user: name, UID, primary group ID, home folder, login shell | everyone |
| `/etc/shadow` | the hashed passwords and password ageing | only root |
| `/etc/group` | one line per group: name, group ID and the extra members | everyone |

A line of `/etc/passwd` looks like this, with fields separated by colons:

```text
asha:x:1001:1001::/home/asha:/bin/bash
```

The `x` means the password hash is in `/etc/shadow`. The fields after it are the UID, the primary group ID, a comment (empty here), the home folder and the shell.

## Who am I?

```text
$ whoami
asha
$ id
uid=1001(asha) gid=1001(asha) groups=1001(asha),1002(webteam)
$ groups
asha webteam
```

## Primary and supplementary groups

A **group** is a named set of users. Groups let you give access to a team at once instead of person by person.

- The **primary group** is the one in `/etc/passwd` (`gid=` in `id`). New files you create belong to it. On Ubuntu and Red Hat systems, each new user gets a private primary group with the same name.
- **Supplementary groups** are extra memberships, listed in `/etc/group`. They give you that group's access too. Think of a user with one home team and several project teams.

## Creating and changing accounts

All of these need root, so you run them with `sudo`:

```bash
sudo groupadd webteam                 # a new group
sudo useradd -m -s /bin/bash asha     # -m makes /home/asha, -s sets the shell
sudo passwd asha                      # set or change a password
sudo usermod -aG webteam asha         # add asha to webteam
sudo userdel -r asha                  # delete the user and her home folder
```

- `useradd` works on every distribution, but only does what its options say. Without `-m` there is no home folder.
- On Debian and Ubuntu, `adduser asha` is a friendlier script: it creates the home folder and asks for a password and details.
- A user created with `useradd` has **no password** until you set one, so nobody can log in with a password yet.
- In `usermod -aG`, the `-a` means **append**. Without it, `-G` **replaces** all of the user's supplementary groups with the one you name. That can silently remove someone from the admin group.
- A new group membership applies from the user's next login. Sessions that are already open keep the old groups.

## sudo: borrowed admin rights

`sudo command` runs one command as root. You type **your own** password, not root's, and the system logs who ran what. Think of a signed visitor pass: you borrow admin rights for one task, and the front desk writes it down.

Who may use sudo is set in `/etc/sudoers`:

- On Debian and Ubuntu, members of the **sudo** group get full sudo rights. On Red Hat, Fedora and similar systems, the group is **wheel**.
- To give narrower rights, add a small file in `/etc/sudoers.d/`, for example one that lets `ravi` run only `apt update`:

  ```text
  ravi ALL=(root) /usr/bin/apt update
  ```

- Never edit these files with a plain editor. A syntax error can stop sudo working for everyone. Use `sudo visudo` for the main file or `sudo visudo -f /etc/sudoers.d/ravi` for a drop-in: visudo checks the syntax before it saves. `sudo visudo -c` checks every file.
- Name drop-in files without a dot (`ravi`, not `ravi.conf`): files with a dot in the name are skipped.
- `sudo -l` lists what you may run. `sudo -l -U ravi` shows another user's rules.

## su vs sudo, and why not share root

- `su - ravi` starts a login shell as `ravi` and needs **ravi's** password. `su -` alone switches to root and needs the root password.
- `sudo -i` gives you a root login shell using **your** password. `sudo -iu ravi` does the same for another user.

Ubuntu locks the root password by default, so you use `sudo` for admin work. That is a good habit everywhere. A shared root password can't be taken back from one person without changing it for everyone, and the logs only ever say "root".

## Worked example

A team needs two people, Asha and Ravi, to share website files. Ravi may also update the package lists:

```bash
sudo groupadd webteam
sudo useradd -m -s /bin/bash asha
sudo useradd -m -s /bin/bash ravi
sudo usermod -aG webteam asha
sudo usermod -aG webteam ravi
getent group webteam                     # webteam:x:1003:asha,ravi
sudo visudo -f /etc/sudoers.d/ravi       # add: ravi ALL=(root) /usr/bin/apt update
sudo -l -U ravi                          # shows (root) /usr/bin/apt update
```

Your group number may differ.

## Try it

You need a Linux machine where you can use `sudo`.

1. Run `id` and `groups` and find your primary group.
2. Read your own line: `grep "^$USER:" /etc/passwd`.
3. Create a practice user and group:

   ```bash
   sudo groupadd testers
   sudo useradd -m -s /bin/bash tester1
   sudo usermod -aG testers tester1
   id tester1
   ```

4. Switch to the user and look around: `sudo -iu tester1`, then `whoami` and `pwd`. Type `exit` to come back. If sudo says you are not allowed to run commands as `tester1` (some setups, such as a Codespace, only allow running them as root), use `sudo su - tester1` instead.
5. Clean up: `sudo userdel -r tester1` and `sudo groupdel testers`. A message that the mail spool was not found is normal.

## Common mistakes

- `usermod -G` without `-a`, which removes the user from every other supplementary group.
- Editing `/etc/sudoers` without visudo and locking everyone out of sudo.
- Forgetting `-m` with `useradd`, so the user has no home folder.
- Expecting a new group membership to work in a shell that was already open.
- Sharing one root password instead of giving each person sudo rights.

## Key terms

- **UID**: the number that identifies a user; root is 0.
- **Primary group**: the group in `/etc/passwd`; new files belong to it.
- **Supplementary group**: an extra group membership listed in `/etc/group`.
- **sudo**: runs a command as root (or another user) with your own password, and logs it.
- **visudo**: the safe way to edit sudo rules; it checks the syntax first.
