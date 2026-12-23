# Virtual machines with libvirt: virt-install, virsh and autostart

A task says: "On node1, create a virtual machine named `tiny` from the disk image `/var/lib/libvirt/images/tiny.qcow2` with 256 MB of memory and one vCPU, and make sure it starts when the host boots." There is no graphical tool in the exam, so you need the two command-line tools of libvirt: `virt-install` to create the machine and `virsh` to manage it.

## The libvirt stack

- **KVM** is the part of the Linux kernel that runs virtual machines with hardware support. It appears as the device `/dev/kvm`.
- **QEMU** emulates the machine itself: disks, network cards, the console. With KVM it is fast; without KVM it can still run a machine in software emulation, which is slow but fine for a tiny test system.
- **libvirt** is the management layer: a daemon that stores each machine's definition as XML and starts QEMU for you. Ubuntu runs the single `libvirtd` daemon; RHEL 9 and later use modular daemons such as `virtqemud`, one per driver.
- **virsh** is the command-line client, and **virt-install** creates new machines.

| | Ubuntu | RHEL family |
|---|---|---|
| Packages | `libvirt-daemon-system`, `libvirt-clients`, `virtinst`, and the QEMU system package for your CPU (`qemu-system-x86` or `qemu-system-arm`) | `qemu-kvm`, `libvirt`, `virt-install` |
| Daemon | `libvirtd` | modular daemons such as `virtqemud` |

Run `virsh` as root (`sudo -i` or `sudo virsh`). As an ordinary user, virsh connects to a private per-user session (`qemu:///session`) and you won't see the system's machines, which live under `qemu:///system`.

## Is hardware virtualisation available?

```bash
ls -l /dev/kvm
grep -Ec '(vmx|svm)' /proc/cpuinfo
```

If `/dev/kvm` exists, KVM is ready. On Intel and AMD processors, a count above 0 from `grep` means the CPU has the extensions (`vmx` for Intel, `svm` for AMD). Inside a lab VM, such as a Multipass server, `/dev/kvm` is often missing because the host does not pass nested virtualisation through. Then add `--virt-type qemu` to `virt-install` to use software emulation.

## Creating a VM from an existing disk

`--import` skips the installer and boots straight from a disk image you already have, such as a small cloud image:

```bash
virt-install --name tiny \
  --memory 256 --vcpus 1 \
  --disk path=/var/lib/libvirt/images/tiny.qcow2,format=qcow2 \
  --import --os-variant linux2022 \
  --network network=default \
  --virt-type qemu --noautoconsole
```

- `--memory` is in MiB and `--vcpus` is the number of virtual CPUs.
- `--disk path=...` points at the image. Keep images in `/var/lib/libvirt/images/`, where libvirt has permission to use them.
- `--os-variant` tells libvirt which defaults suit the guest. `virt-install --osinfo list` shows the names; the generic `linux2022` works for a recent Linux.
- `--network network=default` connects the VM to libvirt's NAT network.
- `--noautoconsole` returns your prompt instead of attaching to the VM's console.

## Managing VMs with virsh

| Command | What it does |
|---|---|
| `virsh list --all` | lists all VMs, running and shut off |
| `virsh start tiny` | boots it |
| `virsh shutdown tiny` | asks the guest to shut down cleanly |
| `virsh destroy tiny` | pulls the plug at once (the definition and disk stay) |
| `virsh reboot tiny` | asks the guest to reboot |
| `virsh autostart tiny` | starts it when the host boots; `--disable` turns that off |
| `virsh dominfo tiny` | state, memory, vCPUs and `Autostart: enable` or `disable` |
| `virsh console tiny` | attaches to the serial console; leave with Ctrl+] |
| `virsh undefine tiny --remove-all-storage` | deletes the VM and its disks |

Note that `destroy` does not delete anything: it only forces the VM off. `undefine` removes the definition.

## Changing a VM

- **Memory:** `virsh setmaxmem tiny 512M --config` raises the ceiling in the saved definition; `virsh setmem tiny 512M --config` sets the memory it boots with. Changes with `--config` apply from the next start. The maximum is usually changed while the VM is shut off.
- **vCPUs:** `virsh setvcpus tiny 2 --config --maximum` raises the limit, then `virsh setvcpus tiny 2 --config` sets the count.
- **Anything else:** `virsh edit tiny` opens the VM's XML in an editor and checks it when you save. `virsh dumpxml tiny` prints it.

Check the result with `virsh dominfo tiny` after the next start.

## Networks and storage pools

- `virsh net-list --all` lists virtual networks; `default` is a NAT network, and `virsh net-start default` and `virsh net-autostart default` bring it up.
- `virsh pool-list --all` lists storage pools, the places libvirt keeps disk images, such as `/var/lib/libvirt/images`.

## Worked example

```bash
sudo -i
virsh list --all            # tiny   shut off
virsh autostart tiny
virsh start tiny
virsh dominfo tiny | grep -E 'State|Autostart'
exit
```

`dominfo` shows `State: running` and `Autostart: enable`, which is exactly what a grader checks. Read the syntax of every option in `man virsh` and `man virt-install`.

## Try it

The lab on importing a tiny VM walks through the full setup on node1. If you already have libvirt installed and a VM:

1. `sudo virsh list --all` and note its name.
2. `sudo virsh dominfo NAME` and read the `Autostart` line.
3. `sudo virsh autostart NAME`, then `dominfo` again.
4. Clean up: `sudo virsh autostart --disable NAME` if you don't want it started at boot.

## Exam tips

- **[OD]** Use `virsh` as root, or you see an empty per-user list instead of the system's VMs.
- **[OD]** "Start at boot" means `virsh autostart NAME`; check it with `virsh dominfo NAME`.
- **[OD]** For an existing disk image, use `virt-install --import`; add `--virt-type qemu` when `/dev/kvm` is missing.
- **[OD]** Memory and vCPU changes that must last need `--config`; check them after the next start.

## Key terms

- **KVM**: the Linux kernel's hardware-assisted virtualisation, exposed as `/dev/kvm`.
- **Domain**: libvirt's word for a virtual machine.
- **Autostart**: a libvirt flag that starts a domain when the host boots.
- **Storage pool**: a place, such as a directory, where libvirt manages disk images.
