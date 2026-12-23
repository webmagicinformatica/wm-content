# Network block devices: NBD and iSCSI

A database on node2 needs its own disk, but all the spare storage is on node1. NFS would share files, and many databases expect a real disk with a filesystem they control. A **network block device** gives node2 exactly that: a disk that lives on another machine but appears locally as `/dev/nbd0`, ready for `mkfs` and `mount`.

## File share or block device

| | File share (NFS, SMB) | Block device (NBD, iSCSI) |
|---|---|---|
| What is shared | files and folders | a whole disk, as raw blocks |
| Filesystem lives on | the server | the client |
| Clients at once | many | one at a time (unless a cluster filesystem is used) |
| The client sees | a mounted folder | a new disk, such as `/dev/nbd0` or `/dev/sdb` |

The last point matters: two clients that mount the same block device with an ordinary filesystem such as ext4 will corrupt it, because neither knows what the other has cached.

## NBD: the server

**NBD** (Network Block Device) is the simplest option. The server exports a file or a disk; the client's kernel turns it into a block device. On Ubuntu install `nbd-server` (from the universe repository); on the RHEL family the NBD tools come from extra repositories such as EPEL, so check what your system offers.

The configuration is `/etc/nbd-server/config` (see `man 5 nbd-server`). It has a `[generic]` section for the server and one section per export; the section name is the export's name:

```ini
[generic]
    user = nbd
    group = nbd
    allowlist = true

[disk1]
    exportname = /srv/nbd/disk1.img
```

`exportname` is the full path of the file or device to share, and the file must be readable and writable by the `nbd` user. `allowlist = true` lets clients ask for the list of exports. The server listens on TCP port 10809.

```bash
sudo mkdir -p /srv/nbd
sudo truncate -s 500M /srv/nbd/disk1.img
sudo chown nbd:nbd /srv/nbd/disk1.img
sudo systemctl restart nbd-server
```

Another server is `qemu-nbd`, from the QEMU tools. It can export a disk image, including QEMU's qcow2 format, and it can also attach an image as a local `/dev/nbdX` device with `--connect`. Its options are in `man qemu-nbd`.

## NBD: the client

The client needs the `nbd` kernel module and the `nbd-client` package:

```bash
sudo modprobe nbd
nbd-client -l node1                       # list exports: disk1
sudo nbd-client node1 /dev/nbd0 -N disk1  # connect
lsblk /dev/nbd0                           # a 500M disk
```

`-N` (or `-name`) chooses the export by name; the man page also accepts it before the host. From here, `/dev/nbd0` is a disk like any other:

```bash
sudo mkfs.ext4 /dev/nbd0
sudo mkdir -p /mnt/nbd
sudo mount /dev/nbd0 /mnt/nbd
```

To disconnect, **unmount first**, then `sudo nbd-client -d /dev/nbd0`. Disconnecting a mounted device loses any writes that were still in memory.

## iSCSI: the same idea, more features

**iSCSI** carries SCSI disk commands over TCP. It is common in data centres and supported by most storage arrays. Learn the words:

- **Target**: the server that offers storage.
- **Initiator**: the client that uses it. Each has a name in `/etc/iscsi/initiatorname.iscsi`.
- **IQN** (iSCSI Qualified Name): the format of those names, such as `iqn.2024-01.com.example:storage1`.
- **LUN** (logical unit number): one disk offered by a target. A target can offer several.

On the client, install `open-iscsi` (Ubuntu) or `iscsi-initiator-utils` (RHEL family), then discover and log in with `iscsiadm`:

```bash
sudo iscsiadm -m discovery -t sendtargets -p 192.0.2.10
sudo iscsiadm -m node -T iqn.2024-01.com.example:storage1 -p 192.0.2.10 --login
lsblk                                   # a new disk, such as /dev/sdb
```

`--logout` with the same `-T` and `-p` disconnects. A target on Linux is usually set up with `targetcli`, which is beyond what most tasks ask.

## Persistent and safe

- In `/etc/fstab`, give network disks the `_netdev` option (and `nofail` if the server may be missing), and name the filesystem by UUID:

  ```text
  UUID=8c1d...  /mnt/nbd  ext4  defaults,_netdev,nofail  0 0
  ```

- For NBD, `/etc/nbdtab` can store the connection (`nbd0 node1 disk1`), so `nbd-client nbd0` reconnects it; see `man 5 nbdtab`. For iSCSI, `iscsiadm` records each target, and its `node.startup` setting decides whether it logs in at boot.
- Always unmount before you disconnect, and connect each block device to one client only.

## Worked example

node1 exports `disk1` (500 MB) as above. On node2:

```bash
sudo apt install -y nbd-client
sudo modprobe nbd
sudo nbd-client node1 /dev/nbd0 -N disk1
sudo mkfs.ext4 /dev/nbd0
sudo mount --mkdir /dev/nbd0 /mnt/nbd
lsblk /dev/nbd0          # nbd0  500M  disk  /mnt/nbd
```

`mount --mkdir` creates the mount point if it is missing (util-linux 2.38 and later; on older systems run `mkdir -p` first). Writes to `/mnt/nbd` now travel over the network to the file on node1.

## Try it

1. On node1, install `nbd-server`, create a 200 MB image, add a `[try]` export to `/etc/nbd-server/config` and restart `nbd-server`.
2. On node2, install `nbd-client`, run `sudo modprobe nbd` and `nbd-client -l node1`.
3. Connect `/dev/nbd1` to the `try` export, make ext4 on it and mount it on `/mnt/try`.
4. Clean up: on node2 `sudo umount /mnt/try` and `sudo nbd-client -d /dev/nbd1`; on node1 delete the `[try]` section, restart `nbd-server` and delete the image.

## Exam tips (STO)

- If the task says "block device", the result is checked with `lsblk`: the remote disk must appear as a device, with a filesystem and a mount point if asked.
- Load the module first (`modprobe nbd`); without it there is no `/dev/nbd0`.
- Unmount before `nbd-client -d` or `iscsiadm --logout`.
- Use `_netdev` for network disks in fstab.
- The syntax is in `man nbd-client`, `man 5 nbd-server`, `man 5 nbdtab` and `man iscsiadm`.

## Key terms

- **Block device**: a disk-like device used through blocks, which the client formats itself.
- **NBD**: Network Block Device, a simple protocol for sharing a disk or image over TCP.
- **Export**: a named disk or file that an NBD server offers.
- **iSCSI target / initiator**: the server that offers disks and the client that uses them.
- **LUN**: one disk offered by an iSCSI target.
