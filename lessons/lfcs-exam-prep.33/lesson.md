# NFS: export a folder and mount it on another server

Two web servers must serve the same uploaded files. Copying files between them gets out of step within minutes. With **NFS** (Network File System), one server shares a folder and the other mounts it, so both see the same files at the same moment. The exam asks for both halves: an export on one host and a permanent mount on another.

## Packages and the service

| | Ubuntu | RHEL family (Rocky Linux, AlmaLinux) |
|---|---|---|
| Server package | `nfs-kernel-server` | `nfs-utils` |
| Client package | `nfs-common` | `nfs-utils` |
| Service | `nfs-server` | `nfs-server` |

```bash
sudo apt install -y nfs-kernel-server     # Ubuntu server
sudo dnf install -y nfs-utils             # RHEL family, client and server
sudo systemctl enable --now nfs-server
```

On Ubuntu the package starts the service for you; on the RHEL family you enable it yourself.

## /etc/exports

Each line of `/etc/exports` shares one folder: the path, then one or more clients, each followed directly by its options in brackets.

```text
/srv/share   node2(rw,sync,no_subtree_check)
/srv/docs    192.0.2.0/24(ro)  node2(rw)
```

A client can be a host name, an IP address, a network such as `192.0.2.0/24`, or `*` for everyone. **There must be no space between the client and the bracket.** `node2 (rw)` means "node2 with default options, and everyone else read-write", a classic mistake.

| Option | Meaning |
|---|---|
| `rw` / `ro` | read-write / read-only (`ro` is the default) |
| `sync` | the server confirms a write only after it is on disk (the default, and the safe choice) |
| `root_squash` | root on the client becomes the unprivileged user `nobody` on the server (the default) |
| `no_root_squash` | client root stays root on the server: use only when you must |
| `all_squash` | every client user becomes `nobody` |
| `no_subtree_check` | skips a slow check; the default on current versions, often written anyway |

**Root squashing** protects the server: whoever is root on a client machine is not automatically root on the server's files. A side effect is that files created by root on the client are owned by `nobody` on the server, and root on the client may be refused where a normal user is allowed.

## Apply and check the exports

```bash
sudo exportfs -rav         # re-read /etc/exports and print each export
sudo exportfs -v           # what is exported now, with all options
showmount -e node1         # what a client sees from node1
```

`-r` re-exports everything to match the file, `-a` acts on all exports and `-v` prints them. You don't need to restart the service after editing `/etc/exports`.

## Mount on the client

```bash
sudo mkdir -p /mnt/share
sudo mount -t nfs node1:/srv/share /mnt/share
findmnt /mnt/share          # FSTYPE shows nfs4
```

For a permanent mount, add a line to `/etc/fstab`:

```text
node1:/srv/share  /mnt/share  nfs  defaults,_netdev  0 0
```

`_netdev` marks the mount as needing the network, so it is mounted after the network is up and unmounted before it goes down. systemd already treats `nfs` as a network filesystem, but `_netdev` makes the intent clear and also covers filesystems it can't recognise. Test with `findmnt --verify` and `mount -a`, as for any fstab line.

## Firewall and SELinux

- **firewalld** (RHEL family): `sudo firewall-cmd --permanent --add-service=nfs`, then `sudo firewall-cmd --reload`. For `showmount` and NFS version 3 clients, also add the `rpc-bind` and `mountd` services.
- **ufw** (Ubuntu, when enabled): allow port 2049/tcp from the client, for example `sudo ufw allow from 192.0.2.20 to any port 2049 proto tcp`.
- **SELinux** (RHEL family): the booleans `nfs_export_all_rw` and `nfs_export_all_ro` let the NFS server share any folder. Check them with `getsebool -a | grep nfs_export`, and turn one on permanently with `sudo setsebool -P nfs_export_all_rw on` if a policy has turned it off.

## SMB/CIFS in one minute

Windows file shares use **SMB** (the Linux filesystem type is `cifs`). Install `cifs-utils`, keep the login in a root-only file, and mount:

```bash
sudo mount -t cifs //fileserver.example.com/team /mnt/team -o credentials=/root/.smbcred
```

`/root/.smbcred` holds `username=...` and `password=...` lines and must be `chmod 600`. In fstab the type is `cifs` and the options include `credentials=` and `_netdev`.

## Troubleshooting

| Symptom | Likely cause and check |
|---|---|
| `mount.nfs: access denied by server` | the client doesn't match the export: check `exportfs -v` and the client name or address |
| `Permission denied` when writing | `root_squash` or folder permissions: check the owner of the folder on the server |
| `Stale file handle` | the export or the filesystem behind it changed while mounted: unmount and mount again |
| Mount hangs | firewall or the service: `rpcinfo -p node1` should list `nfs`, and `systemctl status nfs-server` |

## Worked example

On **node1**, share `/srv/share` with node2:

```bash
sudo apt install -y nfs-kernel-server
sudo mkdir -p /srv/share
sudo chown nobody:nogroup /srv/share
echo "/srv/share node2(rw,sync,no_subtree_check)" | sudo tee -a /etc/exports
sudo exportfs -rav                       # exporting node2:/srv/share
```

On **node2**, mount it and write a file as root:

```bash
sudo apt install -y nfs-common
sudo mount -t nfs node1:/srv/share /mnt
echo hello | sudo tee /mnt/from-node2.txt
```

Back on node1, `ls -l /srv/share` shows `from-node2.txt` owned by `nobody`: root squashing at work. (On the RHEL family the group is `nobody` instead of `nogroup`.)

## Try it

1. On node1, install the server package, create `/srv/try`, export it to node2 read-only and run `sudo exportfs -rav`.
2. On node2, run `showmount -e node1`, then mount the export on `/mnt` and list it.
3. Try `sudo touch /mnt/x` and read the error: the export is read-only.
4. Clean up: on node2 `sudo umount /mnt`; on node1 delete the line from `/etc/exports`, run `sudo exportfs -rav` again, and remove `/srv/try`.

## Exam tips (STO)

- Check for a space between the client and its options in `/etc/exports`; `exportfs -v` shows what the server really did.
- After editing exports, run `exportfs -rav`; no restart is needed.
- Make client mounts permanent in fstab with `_netdev`, and test with `mount -a`.
- On a RHEL-family host, open the firewall (`nfs` service) and check the SELinux booleans.
- The syntax is in `man 5 exports` and `man 5 nfs`.

## Key terms

- **NFS**: a protocol for sharing folders over the network.
- **Export**: a folder an NFS server shares, defined in `/etc/exports`.
- **Root squashing**: mapping the client's root user to `nobody` on the server.
- **_netdev**: an fstab option that marks a mount as needing the network.
- **Stale file handle**: an error when the server's export changed under a mounted client.
