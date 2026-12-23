# Recover a system that won't boot: GRUB, rescue and emergency targets, root password

A server stops halfway through booting, or nobody remembers the root password. You have a console, but no shell. Recovery is a matter of stepping in at the right stage of the boot, with the right kernel parameter, and knowing what to do once you are in.

## The boot path

1. **Firmware** (BIOS or UEFI) tests the hardware and starts the boot loader.
2. **GRUB** shows a menu of kernels and loads the chosen kernel and its **initramfs**, a small temporary root filesystem with the drivers needed to find the real one.
3. The **kernel** starts, the initramfs mounts the real root filesystem, and control passes to **systemd** (process 1).
4. systemd starts the **default target**, usually `multi-user.target` on a server (`systemctl get-default` shows it).

Each step gives you a place to intervene. The most useful one is the GRUB menu, because anything you add to the kernel command line there changes how the rest of the boot goes.

## Editing a boot entry for one boot

- RHEL-family systems show the GRUB menu for a few seconds. Ubuntu servers often hide it: press **Esc** (UEFI) or hold **Shift** (BIOS) while the machine starts.
- Highlight the entry and press **e**.
- Find the line that starts with `linux` (it holds the kernel and its parameters), move to its end, and add your parameter after a space.
- Press **Ctrl+X** (or F10) to boot. The change applies to this boot only.

## Making a kernel parameter persistent

| System | How |
|---|---|
| Ubuntu | Add it to `GRUB_CMDLINE_LINUX` in `/etc/default/grub`, then run `sudo update-grub`. Files in `/etc/default/grub.d/` are read afterwards and can override that file. |
| RHEL family | `sudo grubby --update-kernel=ALL --args="PARAM"` changes every installed kernel's entry; `--remove-args` removes one, and `sudo grubby --info=DEFAULT` shows the result. Editing `/etc/default/grub` and running `grub2-mkconfig -o /boot/grub2/grub.cfg` is the older way; check the distribution's documentation for your version. |

Check after the next boot with `cat /proc/cmdline`.

## Rescue and emergency targets

Add one of these to the `linux` line:

| Parameter | What you get | Use it when |
|---|---|---|
| `systemd.unit=rescue.target` | Single-user mode: local filesystems mounted, almost no services, no network | A service or a setting breaks the normal boot, but the disks are fine |
| `systemd.unit=emergency.target` | The minimum: the root filesystem mounted **read-only**, nothing else | Rescue mode fails too, often because of a bad `/etc/fstab` line |

Both ask for the **root password** before giving you a shell. On a system where root has no password (the Ubuntu default), they cannot log you in, and you use the `init=/bin/bash` method below. In emergency mode, run `mount -o remount,rw /` before you change any file, and `systemctl default` (or `reboot`) when you have finished.

## Resetting a forgotten root password

**RHEL family (`rd.break`).** This stops the boot inside the initramfs, before the real root filesystem is in use. The real root is mounted read-only at `/sysroot`.

```bash
# add rd.break to the end of the linux line, then Ctrl+X
mount -o remount,rw /sysroot
chroot /sysroot
passwd root
touch /.autorelabel
exit
exit
```

The `touch /.autorelabel` line matters. No SELinux policy is loaded at this stage, so the new `/etc/shadow` is written without its proper label, and with SELinux enforcing nobody could log in. The autorelabel fixes every label during the next boot, which then reboots once more by itself.

**Other systems (`init=/bin/bash`).** This tells the kernel to start a root shell instead of systemd, with the root filesystem read-only. It works on Ubuntu and on most other distributions.

```bash
# add init=/bin/bash to the end of the linux line, then Ctrl+X
mount -o remount,rw /
passwd root          # or: passwd ubuntu
sync
reboot -f
```

`reboot -f` is needed because systemd is not running to handle a normal reboot. If the system runs SELinux enforcing, also run `touch /.autorelabel` before `sync`, for the same reason as above.

Anyone with console access can do this, which is why consoles must be physically protected, and why some sites set a GRUB password.

## When the hardware is the problem

- `dmesg -T --level=err,warn` and `journalctl -k -p err` show kernel errors. Lines like `I/O error, dev sda, sector ...` or a filesystem error point to a failing disk.
- `journalctl -k -b -1` shows the kernel messages from the previous boot, if the journal is kept on disk.
- `sudo smartctl -H /dev/sda` (package `smartmontools`) asks the disk for its own health verdict; `smartctl -a` prints every attribute.
- After a bad kernel update, choose the previous kernel in the GRUB menu (under "Advanced options" on Ubuntu). On RHEL, `grubby --set-default /boot/vmlinuz-VERSION` makes it the default.

## Practise safely

Practise these on a VM with a console and a snapshot, such as your Rocky Linux lab VM. Take a snapshot in VirtualBox or UTM first. Multipass servers have no console, so never practise GRUB edits on node1 or node2: you could not reach the menu, and a node that stops in emergency mode is hard to get back.

## Worked example

You need to reset root's password on a Rocky Linux VM. At the GRUB menu you press **e**, add `rd.break` to the `linux` line, and press **Ctrl+X**. At the `switch_root:/#` prompt you remount `/sysroot` read-write, `chroot` into it, run `passwd root`, `touch /.autorelabel`, and `exit` twice. The VM relabels, reboots, and accepts the new password.

## Try it

On rocky1, after taking a snapshot:

1. Run `cat /proc/cmdline` and `systemctl get-default`.
2. Reboot, press **e** at the menu, add `systemd.unit=rescue.target`, and boot with **Ctrl+X**. Log in as root and run `systemctl list-units --type=service --state=running`.
3. Run `systemctl default` to continue to the normal target.
4. Reboot again and reset root's password with `rd.break` as shown above.
5. Clean up: nothing was added permanently; delete the snapshot when you no longer need it.

## Exam tips

- Know both password-reset methods by heart, including `touch /.autorelabel` on SELinux systems.
- A parameter typed at the GRUB menu lasts one boot. If a task says "persistent", use `grubby` or `/etc/default/grub` plus `update-grub`, then check `/proc/cmdline`.
- Choose emergency mode when `/etc/fstab` is the suspect, and remember that its root filesystem starts read-only.
- Never reboot the exam's base system. Reboot a task host only when the task needs it.

## Key terms

- **initramfs**: a small temporary root filesystem the kernel uses to find and mount the real one.
- **Kernel command line**: parameters passed to the kernel by GRUB, shown in `/proc/cmdline`.
- **Rescue target**: single-user mode with local filesystems mounted.
- **Emergency target**: a minimal shell with a read-only root filesystem.
- **rd.break**: a parameter that stops the boot inside the initramfs.
