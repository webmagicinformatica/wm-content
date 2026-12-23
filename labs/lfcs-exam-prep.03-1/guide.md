# Lab: Accounts, ageing and a shared team folder with ACLs

**Goal**

On `node1` you will create a team group and two users, set password ageing for one user and lock the other, build a shared folder where new files belong to the team, and give user `ubuntu` read-only access to it with an ACL that also covers files created later. Later labs use these users and the group.

**Where and cost**

- **Environment:** `node1`, one of your Multipass lab servers. Start it with `multipass start node1` if it is stopped.
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Open a shell from your computer's terminal with `multipass shell node1`, then become root:

  ```bash
  sudo -i
  ```

- The ACL commands come from the `acl` package. Check it is there with `command -v setfacl`. If that prints nothing, run `apt install -y acl`.

## Create the group and the users

1. Create group `devops` with GID 3000:

   ```bash
   groupadd -g 3000 devops
   getent group devops
   ```

   It prints `devops:x:3000:`.
2. Create `alice` and `bob` with home directories, bash as their shell, and `devops` as a supplementary group. Each also gets their own private group, as usual on Ubuntu:

   ```bash
   useradd -m -s /bin/bash -G devops alice
   useradd -m -s /bin/bash -G devops bob
   ```

3. Give both a password so that ageing and locking have something to act on. These are lab-only passwords:

   ```bash
   echo 'alice:Lab-Pass-2026' | chpasswd
   echo 'bob:Lab-Pass-2026' | chpasswd
   ```

4. Verify:

   ```bash
   getent passwd alice bob
   id alice
   getent group devops
   ```

   The `passwd` lines end in `/home/alice:/bin/bash` and `/home/bob:/bin/bash`. `id alice` includes `3000(devops)`, and the group line ends in `alice,bob`.

## Password ageing for alice, lock bob

1. Make alice's password expire every 60 days, with a warning 7 days before:

   ```bash
   chage -M 60 -W 7 alice
   chage -l alice
   ```

   The output includes `Maximum number of days between password change : 60` and `Number of days of warning before password expires : 7`.
2. Lock bob's account and check its status:

   ```bash
   passwd -S bob
   passwd -l bob
   passwd -S bob
   ```

   The first status line shows `P` in the second field (a usable password). After locking it shows `L`. On a RHEL-family system you would see `PS` and `LK` instead.

## The shared folder

1. Create `/srv/devops`, give it to group `devops`, and set the setgid bit so new files inside belong to the group. Mode `2770` is setgid (`2`), full access for owner and group (`77`), and nothing for others (`0`):

   ```bash
   mkdir -p /srv/devops
   chgrp devops /srv/devops
   chmod 2770 /srv/devops
   ls -ld /srv/devops
   ```

   It shows `drwxrws--- ... root devops ... /srv/devops`. The `s` in the group part is setgid.
2. Test it as alice:

   ```bash
   su - alice -c 'touch /srv/devops/plan.txt'
   ls -l /srv/devops
   ```

   `plan.txt` is owned by `alice` with group `devops`, not alice's own group. That is setgid at work.

## Read-only access for ubuntu with an ACL

`ubuntu` is not in `devops`, and others have no access, so `ubuntu` cannot even list the folder yet.

1. Give `ubuntu` read and execute (enter) on the folder now, and a **default** ACL (`-d`) that every new file and subfolder inherits:

   ```bash
   setfacl -m u:ubuntu:rx /srv/devops
   setfacl -d -m u:ubuntu:rx /srv/devops
   ```

2. Read the ACL:

   ```bash
   getfacl /srv/devops
   ```

   You see `user:ubuntu:r-x` and, further down, `default:user:ubuntu:r-x` with the other `default:` lines. `ls -ld /srv/devops` now ends the mode with `+`, which means "has an ACL".
3. Test the default ACL with a new file:

   ```bash
   su - alice -c 'echo "standup at ten" > /srv/devops/notes.txt'
   getfacl /srv/devops/notes.txt
   ```

   `notes.txt` has its own `user:ubuntu:r-x` entry, possibly with `#effective:r--`, because the file was created without execute permission. `plan.txt`, created before the default ACL, has none: a default ACL only affects new files.
4. Test as `ubuntu`. Leave the root shell first:

   ```bash
   exit
   ls /srv/devops
   cat /srv/devops/notes.txt
   touch /srv/devops/test.txt
   ```

   `ls` and `cat` work, and `touch` fails with `Permission denied`: read-only, as the task asked. Return to root with `sudo -i`.

**Check your work**

As root on `node1`:

```bash
chage -l alice
passwd -S bob
getfacl /srv/devops
```

- `chage -l alice` shows `60` for the maximum days and `7` for the warning days.
- `passwd -S bob` shows `L` in the second field.
- `getfacl /srv/devops` shows `user:ubuntu:r-x` and a `default:user:ubuntu:r-x` entry.

**Clean up**

Keep the users, the group and `/srv/devops`: later labs use them. The test files `plan.txt` and `notes.txt` can stay. Type `exit` to leave the root shell.
