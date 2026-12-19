# Special permissions and shared folders: setgid, sticky bit and ACLs

Asha and Ravi build the website together, so they need one folder where both can create and edit files. With ordinary permissions this goes wrong quickly. Asha's new files belong to her private group, so Ravi can't edit them, and anyone who can write in the folder can also delete a teammate's work. Linux has three extra tools for this job: the **setgid** bit, the **sticky bit** and **access control lists** (ACLs).

## setuid, in one sentence

The **setuid** bit on a program makes it run with the rights of the file's owner instead of the person who starts it. That is how `/usr/bin/passwd`, owned by root, can update `/etc/shadow` for an ordinary user:

```text
$ ls -l /usr/bin/passwd
-rwsr-xr-x 1 root root 64152 May 30  2024 /usr/bin/passwd
```

The `s` in the owner's execute position is setuid. Leave it to the programs that ship with it. Adding it to your own programs turns any bug in them into a way to become root, and Linux ignores it on scripts anyway.

## setgid on a folder: one group for everything inside

The **setgid** bit on a **folder** changes who owns new files. Normally a new file gets the creator's primary group. Inside a setgid folder, new files and folders get the **folder's group** instead, and new subfolders inherit the setgid bit too.

```bash
sudo mkdir /srv/webteam
sudo chown root:webteam /srv/webteam
sudo chmod 2770 /srv/webteam
```

The leading `2` is setgid. `770` gives the owner and the group full access and others nothing. Now every file Asha or Ravi creates there belongs to `webteam`.

Group ownership is half the job. Whether teammates can **edit** each other's files also depends on the creator's umask: with `0002`, new files are `rw-rw-r--` and the group can write; with `0022`, they are `rw-r--r--` and the group can only read.

## The sticky bit: only the owner can delete

In a folder where the whole group can write, anyone in the group can delete or rename anyone's file. The write permission on the folder is what allows it, not the file's own permissions. The **sticky bit** on a folder adds a rule: only the file's owner, the folder's owner or root may delete or rename an entry.

The system's shared `/tmp` folder uses it, so users can't delete each other's temporary files:

```text
$ ls -ld /tmp
drwxrwxrwt 12 root root 4096 Dec 19 09:00 /tmp
```

Add it with `chmod +t` or a leading `1` in octal. The two bits combine: `2` + `1` = `3`, so `chmod 3770` is setgid plus sticky.

## Reading s and t in ls -l

The special bits borrow the execute positions:

| Position | Lower case | Upper case |
|---|---|---|
| Owner execute | `s`: setuid and x | `S`: setuid without x |
| Group execute | `s`: setgid and x | `S`: setgid without x |
| Others execute | `t`: sticky and x | `T`: sticky without x |

| Command | `ls -ld` shows |
|---|---|
| `chmod 2770 dir` | `drwxrws---` |
| `chmod 2775 dir` | `drwxrwsr-x` |
| `chmod 3770 dir` | `drwxrws--T` |
| `chmod 1777 dir` | `drwxrwxrwt` |

An upper-case `T` in `drwxrws--T` is not a mistake: others have no `x`, so the sticky bit shows as `T`.

## ACLs: one extra user or group

Ordinary permissions allow one owner and one group. An **ACL** (access control list) adds entries for more users or groups. For example, a reviewer who isn't in the team can be given read access to the folder:

```bash
sudo setfacl -m u:reviewer:rx /srv/webteam    # add or modify an entry
getfacl /srv/webteam                          # show all entries
sudo setfacl -x u:reviewer /srv/webteam       # remove that entry
sudo setfacl -b /srv/webteam                  # remove all extra entries
```

`-m` means modify, `u:` names a user and `g:` a group. When a file or folder has ACL entries, `ls -l` adds a `+` after the permission string, as in `drwxrws--T+`. That `+` tells you to run `getfacl` before you trust the string. Two more things to know: the commands come from the `acl` package, which may need installing, and ACLs need filesystem support. Common Linux filesystems such as ext4 and XFS support them, but some others don't, and `setfacl` then reports `Operation not supported`.

## Worked example: the team folder

On a small Ubuntu web server, the team folder is set up and checked like this:

```text
$ sudo mkdir -p /srv/webteam
$ sudo chown root:webteam /srv/webteam
$ sudo chmod 3770 /srv/webteam
$ ls -ld /srv/webteam
drwxrws--T 2 root webteam 4096 Dec 19 09:10 /srv/webteam
$ sudo -u asha touch /srv/webteam/home.html
$ sudo -u ravi rm -f /srv/webteam/home.html
rm: cannot remove '/srv/webteam/home.html': Operation not permitted
```

The `s` shows setgid, so `home.html` belongs to `webteam`. The `T` shows the sticky bit, so Ravi can't delete Asha's file.

## Try it

You need a Linux machine where you can use `sudo`, and a group you belong to. `id -gn` prints your primary group's name.

1. Create a practice folder with setgid and check it:

   ```bash
   sudo mkdir /srv/practice
   sudo chown root:"$(id -gn)" /srv/practice
   sudo chmod 2775 /srv/practice
   ls -ld /srv/practice
   ```

   The group position shows `rws`.
2. Add the sticky bit with `sudo chmod +t /srv/practice` and run `ls -ld` again. The last letter is now `t`.
3. Look at `/tmp` and `/usr/bin/passwd` with `ls -ld` and find the `t` and the `s`.
4. Clean up: `sudo rm -r /srv/practice`.

## Common mistakes

- Setting setgid on the folder but forgetting `chgrp`, so files still go to the wrong group.
- Expecting setgid to make files group-writable. The umask decides that.
- Reading `T` or `S` as a typo. Upper case only means the execute bit underneath is off.
- Assuming `chmod 770` clears setgid on a folder. GNU `chmod` keeps it; use `chmod g-s`.
- Ignoring the `+` in `ls -l` and missing an ACL entry that grants extra access.

## Key terms

- **setuid**: a bit that makes a program run as its owner.
- **setgid on a folder**: new files and folders inside take the folder's group.
- **Sticky bit**: in a folder, only an entry's owner, the folder's owner or root can delete or rename it.
- **ACL**: an access control list, extra permission entries for named users or groups.
- **getfacl and setfacl**: the commands that show and change ACLs.
