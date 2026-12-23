# Lab: Import and manage a tiny VM with libvirt

**Goal**

On node1 you will install libvirt, download a very small test image (CirrOS), import it as a virtual machine named `tiny` with `virt-install --import`, and manage it with `virsh`: make it start at boot, shut it down and start it again.

**Where and cost**

- **Environment:** your lab server node1 (Ubuntu, Multipass on your computer). The VM runs inside node1, so it is a VM inside a VM.
- **Time:** about 15 minutes. Software emulation is slow, so the tiny VM takes a minute or two to boot.
- **Cost:** free. The CirrOS image is a small download.

**Before you start**

- node1 has 2 GB of memory from the lab that built it; the VM uses 256 MB of it.
- Open a root shell on node1:

  ```bash
  multipass shell node1
  sudo -i
  ```

## Install libvirt and check the daemon

1. Check whether hardware virtualisation reaches node1:

   ```bash
   ls -l /dev/kvm
   uname -m
   ```

   Inside a Multipass server, `ls` usually reports `No such file or directory`: your computer does not pass KVM through to node1. That's fine; you will use software emulation with `--virt-type qemu`. `uname -m` prints `x86_64` on Intel or AMD computers and `aarch64` on Apple silicon or other Arm computers. Note it for the next step.

2. Install the packages. On `x86_64`:

   ```bash
   apt update
   apt install -y libvirt-daemon-system libvirt-clients virtinst qemu-system-x86 qemu-utils
   ```

   On `aarch64`, install the Arm emulator and its UEFI firmware instead of `qemu-system-x86`:

   ```bash
   apt update
   apt install -y libvirt-daemon-system libvirt-clients virtinst qemu-system-arm qemu-efi-aarch64 qemu-utils
   ```

3. Check that the libvirt daemon runs and that `virsh` can reach it:

   ```bash
   systemctl is-active libvirtd
   virsh list --all
   ```

   The first command prints `active`. (If your release uses libvirt's modular daemons instead, check `systemctl status virtqemud`.) `virsh list --all` prints an empty table with the headings `Id`, `Name` and `State`.

4. Check the default NAT network:

   ```bash
   virsh net-list --all
   ```

   `default` should be `active` with autostart `yes`. If it is inactive, run `virsh net-start default` and `virsh net-autostart default`.

## Download the CirrOS image

1. CirrOS publishes its images at `https://download.cirros-cloud.net/`. This guide uses version 0.6.2; open that page to see if there is a newer version and change `VER` if you like. The file name contains the architecture, which matches `uname -m`:

   ```bash
   cd /var/lib/libvirt/images
   VER=0.6.2
   ARCH=$(uname -m)
   curl -fL -o tiny.qcow2 "https://download.cirros-cloud.net/${VER}/cirros-${VER}-${ARCH}-disk.img"
   ```

   curl shows a progress bar and saves `tiny.qcow2`, a file of a few tens of megabytes. Keeping images in `/var/lib/libvirt/images` means libvirt has permission to use them.

2. Check the image format:

   ```bash
   qemu-img info tiny.qcow2
   ```

   It shows `file format: qcow2` and a small virtual size.

## Create the VM with virt-install

1. Import the disk as a new VM with 256 MB of memory and one vCPU. `--import` boots straight from the disk with no installer, and `--virt-type qemu` uses software emulation because `/dev/kvm` is missing:

   ```bash
   virt-install --name tiny \
     --memory 256 --vcpus 1 \
     --disk path=/var/lib/libvirt/images/tiny.qcow2,format=qcow2 \
     --import --os-variant linux2022 \
     --network network=default \
     --virt-type qemu --noautoconsole
   ```

   It ends with `Domain creation completed.` If `/dev/kvm` existed in the first step, you may leave out `--virt-type qemu` to use KVM. If virt-install reports that `linux2022` is unknown, run `virt-install --osinfo list | grep -i linux20` and use a name from that list.

2. List the VMs:

   ```bash
   virsh list --all
   ```

   `tiny` appears with the state `running`.

3. Optional: watch it boot on its serial console:

   ```bash
   virsh console tiny
   ```

   After a minute or two you see a `login:` prompt. CirrOS prints its default user name and password on the console just before the prompt. Leave the console with **Ctrl+]**.

## Autostart, shut down and start again

1. Make the VM start whenever node1 boots:

   ```bash
   virsh autostart tiny
   virsh dominfo tiny | grep -E 'State|Autostart'
   ```

   `autostart` prints `Domain 'tiny' marked as autostarted`, and `dominfo` shows `Autostart:      enable`.

2. Ask the guest to shut down cleanly:

   ```bash
   virsh shutdown tiny
   sleep 60; virsh list --all
   ```

   `tiny` shows `shut off`. An emulated guest that is still booting may ignore the request. If it is still `running` after a minute, force it off with `virsh destroy tiny`; that only cuts the power, and the VM definition and its disk stay.

3. Start it again:

   ```bash
   virsh start tiny
   virsh list --all
   ```

   `start` prints `Domain 'tiny' started` and the list shows `running`.

**Check your work**

As root on node1:

```bash
virsh list --all
virsh dominfo tiny
```

- `virsh list --all` shows `tiny` with the state `running`.
- `virsh dominfo tiny` shows `State: running` and `Autostart: enable`.

**Clean up**

No later lab uses the VM, so remove it and its disk:

```bash
virsh destroy tiny
virsh undefine tiny --remove-all-storage
virsh list --all
```

`destroy` stops it, and `undefine --remove-all-storage` deletes the definition and `tiny.qcow2`. On an `aarch64` node1, add `--nvram` to the `undefine` command so the VM's UEFI variables file is removed too. The list is empty afterwards.

If node1 is short of memory for later labs, remove the libvirt packages as well:

```bash
apt purge -y libvirt-daemon-system libvirt-clients virtinst
apt autoremove -y
```

Type `exit` twice to leave node1.
