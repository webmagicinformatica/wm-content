# Lab: Set up a shared team folder

**Goal**

You will build `/srv/webteam`, a folder Asha and Ravi share: the setgid bit makes every new file belong to `webteam`, the sticky bit stops them deleting each other's files, and, if your Codespace supports it, an ACL lets one extra user look inside. At the end you remove everything this group of labs created.

**Where and cost**

- **Environment:** your GitHub Codespace (Blank template), in the browser. All the work is in the terminal.
- **Time:** about 12 minutes.
- **Cost:** free on a personal GitHub account, within the Codespaces free monthly usage. Stop the Codespace when you finish. For the current free usage, check the GitHub Codespaces billing documentation.

**Before you start**

- Continue in your Codespace from the previous lab. You need the users `asha` and `ravi` and the group `webteam`: `getent group webteam` should end with `asha,ravi`.
- You stay as `codespace` for the whole lab and put `sudo runuser -u asha --` or `sudo runuser -u ravi --` in front of a command to run it as them. (On an ordinary Ubuntu server, `sudo -u asha` does the same, but your Codespace's sudo rule only allows running commands as root.) `codespace` is not in `webteam`, so you will often need `sudo` just to look inside the folder.

## Create the folder with setgid

1. Create the folder, give it to `root` and the group `webteam`, and set mode `2770`:

   ```bash
   sudo mkdir -p /srv/webteam
   sudo chown root:webteam /srv/webteam
   sudo chmod 2770 /srv/webteam
   ls -ld /srv/webteam
   ```

   You see `drwxrws--- 2 root webteam`. The `s` in the group's execute position is the setgid bit (the leading `2`). `770` gives the owner and the group full access and others nothing.
2. Try to list it as yourself: `ls /srv/webteam`. You get `Permission denied`, because `codespace` falls under "others". That is the point of `770`.

## Create files as Asha and Ravi

1. Create one file as each user:

   ```bash
   sudo runuser -u asha -- touch /srv/webteam/asha-notes.txt
   sudo runuser -u ravi -- touch /srv/webteam/ravi-todo.txt
   sudo runuser -u asha -- mkdir /srv/webteam/drafts
   ```

2. Look at the result:

   ```bash
   sudo ls -l /srv/webteam
   ```

   All three entries have the group `webteam`, even though Asha's and Ravi's primary groups are `asha` and `ravi`. That is setgid at work. The `drafts` folder shows `drwxrwsr-x` or `drwxr-sr-x`: new subfolders inherit the setgid bit too.
3. Look at the file permissions in the same listing. If the files are `-rw-rw-r--`, the team can edit each other's files. If they are `-rw-r--r--`, the creators had umask `0022`, and the group can only read. Setgid decides the group, not the write permission.

## See the problem, then add the sticky bit

1. Asha creates a file, and Ravi deletes it:

   ```bash
   sudo runuser -u asha -- touch /srv/webteam/scratch.txt
   sudo runuser -u ravi -- rm -f /srv/webteam/scratch.txt
   sudo ls /srv/webteam
   ```

   No error, and `scratch.txt` is gone. Ravi can delete Asha's file because he can write to the folder. The `-f` only stops `rm` asking a yes or no question first.
2. Add the sticky bit and check the folder again:

   ```bash
   sudo chmod +t /srv/webteam
   ls -ld /srv/webteam
   ```

   You see `drwxrws--T`. The `T` is the sticky bit. It is upper case because others have no execute permission underneath. In octal the folder is now `3770`; `stat -c '%a' /srv/webteam` prints `3770`.
3. Try the delete again with one of Asha's files:

   ```bash
   sudo runuser -u ravi -- rm -f /srv/webteam/asha-notes.txt
   ```

   You see `rm: cannot remove '/srv/webteam/asha-notes.txt': Operation not permitted`. Ravi can still delete his own files: `sudo runuser -u ravi -- rm /srv/webteam/ravi-todo.txt` works, and `sudo runuser -u ravi -- touch /srv/webteam/ravi-todo.txt` brings it back.

## Try an ACL (optional)

An ACL can let one extra user into the folder without adding them to the team. Here the extra user is you, `codespace`, with read and enter access only.

1. Check that the ACL tools are installed:

   ```bash
   getfacl --version
   ```

   If you see a version number, carry on. If you see `command not found`, install them with `sudo apt-get update && sudo apt-get install -y acl`, then try again.
2. Show the folder's current entries:

   ```bash
   sudo getfacl /srv/webteam
   ```

   You see the owner, the group, `flags: -st` (setgid and sticky) and three lines `user::rwx`, `group::rwx` and `other::---`. The note `Removing leading '/'` is normal.
3. Add the entry:

   ```bash
   sudo setfacl -m u:codespace:rx /srv/webteam
   ```

   One of two things happens:

   - **It works.** The command prints nothing. `ls -ld /srv/webteam` now shows `drwxrws--T+`: the `+` means an ACL is set. `sudo getfacl /srv/webteam` lists `user:codespace:r-x` and a `mask::rwx` line. And `ls -l /srv/webteam` works without `sudo`.
   - **It is not supported.** You see `setfacl: /srv/webteam: Operation not supported`. A Codespace is a container, and the filesystem under it may not store ACLs. Nothing changed, the folder works as before, and on an ordinary Linux server the same command works. Move on to the checks.

**Check your work**

- `ls -ld /srv/webteam` shows `drwxrws--T` (with a `+` at the end if the ACL step worked) and the group `webteam`.
- `sudo ls -l /srv/webteam` shows `asha-notes.txt` owned by `asha` and `ravi-todo.txt` owned by `ravi`, both with the group `webteam`.
- `sudo runuser -u ravi -- rm -f /srv/webteam/asha-notes.txt` fails with `Operation not permitted`.

**Clean up**

This removes everything the users-and-permissions labs created. Make sure no terminal is still logged in as `asha` or `ravi` (type `exit` in any that are), then run:

```bash
sudo rm -rf /srv/webteam
sudo rm /etc/sudoers.d/ravi
sudo visudo -c
sudo userdel -r asha
sudo userdel -r ravi
sudo groupdel webteam
```

- `sudo visudo -c` should still say `parsed OK` for every file that is left.
- `userdel -r` removes each user and their home folder. A message like `userdel: asha mail spool (/var/mail/asha) not found` is normal: there was no mailbox to remove.
- `groupdel` prints nothing.

Check that they are gone: `getent passwd asha ravi` and `getent group webteam` print nothing, and `ls /srv` no longer lists `webteam`.

Stop the Codespace: open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter. Keep it: the software installation labs use it next.
