# Automount: autofs and systemd automount

A server mounts three NFS shares at boot. One morning the file server is down, and every client waits at boot for shares nobody needs yet. An **automounter** solves this: it mounts a filesystem only when someone first opens its path, and unmounts it again after a quiet period. Nothing is mounted at boot, so a missing server can't hold the boot up.

## Two ways to do it

| | autofs | systemd automount |
|---|---|---|
| Package | `autofs` (Ubuntu and RHEL family) | part of systemd |
| Configured in | `/etc/auto.master` and map files | `/etc/fstab` options or unit files |
| Good for | many shares, wildcard maps such as home directories | one or two known mounts |
| Idle timeout | `--timeout=60` in the master map | `x-systemd.idle-timeout=60` |

## autofs: the master map

`/etc/auto.master` lists the folders that autofs watches. Each line is a **mount point**, a **map file** and optional options:

```text
/mnt/nfs   /etc/auto.nfs   --timeout=60
```

Instead of editing `/etc/auto.master`, you can drop a file ending in `.autofs` into `/etc/auto.master.d/`; the default master map includes that folder. Its lines use the same format.

## autofs: map files

The **map file** says what to mount under that folder. In an **indirect map** each line is a key (a sub-folder name), mount options and the source:

```text
# /etc/auto.nfs
share    -rw,sync    node1:/srv/share
docs     -ro         node1:/srv/docs
```

With the master line above, opening `/mnt/nfs/share` mounts `node1:/srv/share` there. autofs owns `/mnt/nfs`: you don't create `share` yourself.

A **direct map** mounts at full paths instead. Its master line uses `/-` as the mount point:

```text
# /etc/auto.master.d/direct.autofs
/-   /etc/auto.direct
# /etc/auto.direct
/srv/reports   -ro   node1:/srv/reports
```

**Wildcard maps** handle many similar mounts with one line. This is the usual way to mount users' home directories from NFS:

```text
# /etc/auto.master.d/home.autofs
/nfshome   /etc/auto.home
# /etc/auto.home
*    -rw    node1:/home/&
```

`*` matches any key, and `&` is replaced by that key, so opening `/nfshome/alice` mounts `node1:/home/alice`.

## Start and test autofs

```bash
sudo apt install -y autofs          # or: sudo dnf install -y autofs
sudo systemctl enable --now autofs
sudo systemctl reload autofs        # after any map change
ls /mnt/nfs                         # empty: nothing is mounted yet
ls /mnt/nfs/share                   # this access mounts it
mount | grep /mnt/nfs
```

The `mount | grep` output shows two lines: an `autofs` line for `/mnt/nfs` (the trigger, with `timeout=60` in its options) and an `nfs4` line for `/mnt/nfs/share` (the real mount). Listing `/mnt/nfs` stays empty until a key is used, because autofs does not "browse" by default. Always test by opening the full path, for example with `cd` or `ls`.

## systemd automount from fstab

systemd can do the same for a single mount. Add `x-systemd.automount` to the fstab options:

```text
node1:/srv/share  /mnt/share  nfs  _netdev,x-systemd.automount,x-systemd.idle-timeout=60  0 0
```

```bash
sudo systemctl daemon-reload
sudo systemctl start mnt-share.automount
ls /mnt/share                 # mounts on first access
findmnt /mnt/share
```

systemd creates two units from this line: `mnt-share.mount` and `mnt-share.automount` (the names come from the path; `systemd-escape -p --suffix=mount /mnt/share` prints one). At boot only the automount unit starts. `x-systemd.idle-timeout=60` unmounts the share after 60 idle seconds.

You can also write the two units yourself in `/etc/systemd/system/`: a `.mount` unit with `What=`, `Where=`, `Type=` and `Options=`, and an `.automount` unit with `Where=` and `TimeoutIdleSec=`, then enable the `.automount` unit. The file name must match the path.

## Timeouts

- autofs: `--timeout=60` on the master line, or the global `timeout` in `/etc/autofs.conf`.
- systemd: `x-systemd.idle-timeout=60` in fstab, or `TimeoutIdleSec=60` in an `.automount` unit.

A mount that is in use (a shell `cd`'d into it, an open file) is never unmounted by the timeout.

## Which one to choose

Use autofs when you need several shares under one folder, wildcard maps or home directories, because one map file handles them all. Use `x-systemd.automount` when there is a single known mount and you don't want another service. Both are fine in the exam unless the task names one; if it names autofs, the grader may check the autofs service and its maps.

## Worked example

On node2, automount node1's share on `/mnt/nfs/share` with a 60-second timeout:

```bash
sudo apt install -y autofs nfs-common
echo "/mnt/nfs /etc/auto.nfs --timeout=60" | sudo tee /etc/auto.master.d/nfs.autofs
echo "share -rw,sync node1:/srv/share" | sudo tee /etc/auto.nfs
sudo systemctl restart autofs
ls /mnt/nfs/share
mount | grep /mnt/nfs
```

The last command shows the `autofs` trigger and the `nfs4` mount. Wait more than a minute without using it, and the `nfs4` line is gone.

## Try it

1. On a client that can reach an NFS export, install `autofs`.
2. Create `/etc/auto.master.d/try.autofs` with `/mnt/auto /etc/auto.try --timeout=30` and `/etc/auto.try` with one key pointing at the export.
3. Restart autofs, run `ls /mnt/auto` (empty), then `ls /mnt/auto/<key>` and `mount | grep /mnt/auto`.
4. Leave the folder, wait a minute, and run `mount | grep /mnt/auto` again.
5. Clean up: delete both files and run `sudo systemctl restart autofs`.

## Exam tips (STO)

- Test autofs by opening the full path. An empty `ls` of the parent folder is normal.
- A map file that you name in `/etc/auto.master.d/` must end in `.autofs`, or it is ignored.
- Reload or restart autofs after every map change.
- For `x-systemd.automount`, run `systemctl daemon-reload` and start the `.automount` unit (or reboot) before testing.
- The syntax is in `man 5 auto.master`, `man 5 autofs` and `man systemd.automount`.

## Key terms

- **Automounter**: a service that mounts a filesystem on first access and unmounts it when idle.
- **Master map**: `/etc/auto.master`, which lists the folders autofs manages.
- **Indirect map**: a map whose keys are sub-folder names under one mount point.
- **Direct map**: a map whose keys are full paths, used with `/-`.
- **Wildcard map**: a map line with `*` and `&` that matches any key.
