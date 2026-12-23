# User accounts in depth: useradd options, password ageing, locking and /etc/skel

A task reads: "Create user `maria` with UID 2001, primary group `staff`, supplementary group `devops`, home `/home/maria`, shell `/bin/bash`, and an account that expires on 31 December 2027." Every one of those details is checked. Account tasks are quick marks if you know the exact options, and easy to lose by one missing flag.

## useradd and its options

| Option | Sets | Example |
|---|---|---|
| `-m` | create the home directory (copies `/etc/skel`) | `-m` |
| `-d` | home directory path | `-d /home/maria` |
| `-s` | login shell | `-s /bin/bash` |
| `-u` | UID (user ID) | `-u 2001` |
| `-g` | primary group | `-g staff` |
| `-G` | supplementary groups, comma-separated | `-G devops,web` |
| `-c` | comment (full name) | `-c "Maria Lopez"` |
| `-e` | account expiry date, `YYYY-MM-DD` | `-e 2027-12-31` |

```bash
sudo useradd -m -d /home/maria -s /bin/bash -u 2001 -g staff -G devops -c "Maria Lopez" -e 2027-12-31 maria
sudo passwd maria
```

Defaults differ by distribution. On the RHEL family, `useradd` creates the home directory by default and the shell is usually `/bin/bash`. On Ubuntu, `useradd` creates no home unless you give `-m`, and the default shell may be `/bin/sh`. So always give `-m` and `-s` and the task comes out the same everywhere. `useradd -D` prints the current defaults.

On Debian and Ubuntu, `adduser` is a friendly, interactive wrapper: it creates the home, copies `/etc/skel`, and asks for a password and full name. On the RHEL family, `adduser` is simply another name for `useradd`.

## Where accounts live

```text
/etc/passwd   maria:x:2001:1500:Maria Lopez:/home/maria:/bin/bash
/etc/shadow   maria:<hash>:20444:0:99999:7:::21183
/etc/group    devops:x:3000:alice,maria
/etc/gshadow  devops:!::alice,maria
```

- `/etc/passwd` (readable by all): name, `x` (password is in shadow), UID, primary GID, comment, home, shell.
- `/etc/shadow` (root only): name, password hash, date of last change, minimum days, maximum days, warning days, inactive days, account expiry date. Dates are counted in days since 1 January 1970, so `21183` is 31 December 2027.
- `/etc/group`: group name, `x`, GID, and the supplementary members.
- `/etc/gshadow`: group passwords and group administrators, rarely used.

Check an account with `getent passwd maria` and `id maria` rather than reading files: `getent` also sees users from a directory such as LDAP.

## Password ageing with chage

```bash
sudo chage -M 60 -m 1 -W 7 maria
sudo chage -E 2027-12-31 maria
sudo chage -l maria
```

- `-M 60`: the password must be changed every 60 days (maximum age).
- `-m 1`: at least 1 day between changes (minimum age).
- `-W 7`: warn 7 days before it expires.
- `-E`: the date the whole **account** expires; `-E -1` removes it.
- `-l`: list the settings in plain words. Use it to verify.

`chage -d 0 maria` forces a new password at the next login.

## Locking and disabling

| Command | Effect |
|---|---|
| `passwd -l maria` or `usermod -L maria` | lock the password (adds `!` to the hash) |
| `passwd -u maria` or `usermod -U maria` | unlock it |
| `passwd -S maria` | status: `L` locked, `P` usable password (`LK` and `PS` on the RHEL family) |
| `usermod -s /usr/sbin/nologin maria` | no interactive shell |
| `chage -E 0 maria` | expire the account |

A locked password stops password logins, but SSH key logins may still work. To stop the account completely, expire it with `chage -E 0` or set the `nologin` shell. `nologin` is also the right shell for service accounts that never log in.

## Groups: the append trap

```bash
sudo groupadd -g 3000 devops
sudo usermod -aG devops maria
```

`usermod -aG devops maria` **adds** `devops` to maria's groups. `usermod -G devops maria` without `-a` **replaces** her supplementary groups with just `devops`, silently removing `sudo` or anything else she had. This is the most common account mistake there is.

- `gpasswd -a maria devops` adds a member; `gpasswd -d maria devops` removes one.
- `groupmod -g 3100 devops` changes the GID; `groupmod -n ops devops` renames it.
- `groupdel devops` deletes a group; it fails while the group is still some user's primary group.

## /etc/skel and /etc/login.defs

`/etc/skel` is the template for new home directories: `useradd -m` copies everything in it, so a file you put there, such as a `.bashrc` with team aliases, appears in every **new** home. Existing users are not changed.

`/etc/login.defs` holds the system-wide defaults: `UID_MIN` and `UID_MAX` (the range for normal users, 1000 and up on current systems), `CREATE_HOME`, `UMASK`, and `PASS_MAX_DAYS`, which applies only to accounts created after you change it. `/etc/default/useradd` holds `useradd`'s own defaults, such as `SHELL`.

## Removing an account

`userdel -r maria` removes the user, the home directory and the mail spool. Files maria owned elsewhere stay, now owned by a bare number. Find them:

```bash
sudo find / -xdev -nouser 2>/dev/null
sudo find / -xdev -uid 2001 2>/dev/null
```

## Try it

1. On `node1`: `sudo groupadd -g 3500 testers`.
2. `sudo useradd -m -s /bin/bash -u 3501 -G testers -e 2027-06-30 tess`, then `getent passwd tess` and `id tess`.
3. `sudo chage -M 30 -W 5 tess` and `sudo chage -l tess`.
4. `sudo passwd -l tess` and `sudo passwd -S tess`: the second field is `L`.
5. Clean up: `sudo userdel -r tess` and `sudo groupdel testers`.

## Exam tips

- Always `usermod -aG`, never `-G` alone, unless the task says to replace groups.
- Give `-m` and `-s` explicitly; defaults differ between Ubuntu and the RHEL family.
- Verify with `getent passwd`, `id`, `chage -l` and `passwd -S` before leaving the host.
- "Expire the password" (`-M`) and "expire the account" (`-E`) are different tasks.
- `/etc/skel` affects only accounts created after the change.

## Key terms

- **UID / GID**: the numbers that identify a user and a group.
- **Primary group**: the group in the user's `/etc/passwd` line; new files get it.
- **Supplementary group**: any other group the user belongs to.
- **Password ageing**: rules for how long a password stays valid.
- **/etc/skel**: the template copied into new home directories.
