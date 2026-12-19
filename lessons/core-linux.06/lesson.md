# Permissions and ownership: chmod, chown, umask

You copy a script to a server, run it, and get `Permission denied`. Or a web application can't read its own configuration file, even though the file is clearly there. Every file and folder on Linux carries an owner, a group and a short permission string, and Linux checks them on every access. Once you can read that string, most permission errors take a minute to fix.

## Reading a permission string

`ls -l` shows the permissions in the first column:

```text
$ ls -l deploy.sh
-rwxr-x--- 1 asha webteam 220 Dec 18 09:00 deploy.sh
```

Split `-rwxr-x---` into four parts:

| Part | Here | Meaning |
|---|---|---|
| Type | `-` | `-` file, `d` folder (directory), `l` symbolic link |
| Owner (u) | `rwx` | `asha` can read, write and run it |
| Group (g) | `r-x` | members of `webteam` can read and run it |
| Others (o) | `---` | everyone else can do nothing |

Think of three sets of keys: one for the owner, one for the team and one for everyone else. Linux uses **only one set** for each person. If you are the owner, it checks the owner part and stops. If not, and you are in the file's group, it checks the group part. Otherwise it checks the others part. The root user skips most of these checks.

## r, w and x on files and folders

The same letters mean different things on a folder:

| Letter | On a file | On a folder |
|---|---|---|
| r (read) | read the contents | list the names inside |
| w (write) | change the contents | create, delete and rename entries inside (needs x too) |
| x (execute) | run it as a program | enter it and reach the files inside by name |

Two results surprise people. First, to delete a file you need write permission on the **folder**, not on the file. Second, you need `x` on **every** folder along a path to reach a file. A folder with `r` but no `x` lets you see the names inside but not open any of the files.

## chmod: changing permissions

`chmod` has two styles. **Symbolic** mode names who (`u`, `g`, `o`, or `a` for all) and what to change:

```bash
chmod u+x deploy.sh        # add execute for the owner
chmod g-w notes.txt        # remove write from the group
chmod o= secrets.txt       # others get nothing
chmod u=rw,g=r,o= app.conf # set all three exactly
```

**Octal** mode gives each part a digit made by adding read 4, write 2 and execute 1:

| Octal | String | Typical use |
|---|---|---|
| `755` | `rwxr-xr-x` | programs and public folders |
| `644` | `rw-r--r--` | ordinary files anyone may read |
| `640` | `rw-r-----` | files the owner edits and the group reads |
| `600` | `rw-------` | private files, such as an SSH private key |
| `700` | `rwx------` | a private script or folder |

For example, `6` is 4 + 2, read and write, and `5` is 4 + 1, read and execute. Symbolic mode is best for a small change; octal mode sets everything at once.

## chown and chgrp: changing ownership

```bash
sudo chown asha deploy.sh           # new owner
sudo chown asha:webteam deploy.sh   # new owner and group
chgrp webteam notes.txt             # new group only
```

Only root can give a file to another user, so `chown` usually needs `sudo`. The owner of a file can change its group with `chgrp`, but only to a group they belong to.

`-R` applies a change to a folder and everything inside it. Use it with care: `chmod -R 755` on a folder of documents makes every file executable, and a `chown -R` on the wrong path can break a system. Check the path twice before pressing Enter.

## umask: the default permissions

New files start from `666` (`rw-rw-rw-`) and new folders from `777`. The **umask** lists the bits to take away:

| umask | New file | New folder |
|---|---|---|
| `022` | `644` (`rw-r--r--`) | `755` (`rwxr-xr-x`) |
| `002` | `664` (`rw-rw-r--`) | `775` (`rwxrwxr-x`) |
| `077` | `600` (`rw-------`) | `700` (`rwx------`) |

Run `umask` to see yours; on Ubuntu it is commonly `0022` or `0002`. `umask 027` changes it for the current shell only. To keep a change, put the `umask` line in `~/.bashrc`.

## Worked example: a Permission denied checklist

A user `ravi` gets `Permission denied` reading `/srv/reports/q4.txt`. Work through it in order:

```text
$ id ravi
uid=1002(ravi) gid=1002(ravi) groups=1002(ravi),1003(webteam)
$ namei -l /srv/reports/q4.txt
f: /srv/reports/q4.txt
drwxr-xr-x root root    /
drwxr-xr-x root root    srv
drwxr-x--- asha webteam reports
-rw------- asha webteam q4.txt
```

1. **Who is asking?** `id` shows ravi is in `webteam`.
2. **Can he reach it?** `namei -l` lists every folder on the path. He has `x` on each one, through the group part of `reports`.
3. **Which part applies?** He isn't the owner, he is in the group, so the group part counts: `---` on the file.
4. **Fix the smallest thing:** `chmod g+r /srv/reports/q4.txt`, run by asha or with sudo, gives `rw-r-----` (`640`).

## Try it

1. Make a practice folder and a file:

   ```bash
   mkdir -p ~/perm-practice && cd ~/perm-practice
   echo 'echo hello' > hello.sh
   ls -l hello.sh
   ```

2. Try `./hello.sh`. You get `Permission denied`, because there is no `x`.
3. Run `chmod u+x hello.sh`, then `./hello.sh`. It prints `hello`.
4. Run `chmod 600 hello.sh` and `ls -l hello.sh`. The string is `-rw-------`.
5. Check your umask with `umask`, then `touch new.txt` and `ls -l new.txt` to see the result.
6. Clean up: `cd ~ && rm -r ~/perm-practice`.

## Common mistakes

- Running `chmod 777` to "fix" an error. It gives everyone write access; find the one missing permission instead.
- Forgetting the folders: a readable file inside a folder without `x` is still out of reach.
- Expecting the group part to apply to the owner. The owner always gets the owner part.
- Using `chmod -R` with octal modes on folders full of files, making them all executable.
- Changing a file's group to one you aren't in, which fails with `Operation not permitted`.

## Key terms

- **Permission string**: the ten characters `ls -l` shows: type, then owner, group and others.
- **Owner and group**: the user and group a file belongs to.
- **Octal mode**: permissions as three digits built from 4 (read), 2 (write) and 1 (execute).
- **umask**: the permission bits removed from new files and folders.
- **Execute on a folder**: permission to enter it and reach the files inside.
