# Minimizing the host OS footprint: packages, services, ports and users

An attacker escapes a container onto a node and finds a full toolkit waiting: compilers, `curl`, `nmap`, an FTP server someone installed two years ago, and an old user account with a weak password. None of it was needed to run pods. Every one of those things made the attacker's next step easier. A node's job is narrow, so its software should be too.

## What it is and why it matters

A Kubernetes node needs very little: the **kubelet**, a **container runtime** (containerd or CRI-O), networking components, an SSH server or another way for administrators to log in, and the operating system's basics. Everything else is **attack surface**:

- **Packages** can have vulnerabilities and give attackers tools (compilers, network scanners, download tools).
- **Services** run code all the time, often as root, and may listen on the network.
- **Open ports** are doors anyone on the network can knock on.
- **User accounts** are credentials that can be guessed or stolen.
- **Kernel modules** for unused protocols add kernel code an attacker can reach.

Removing what you don't need is cheaper and more reliable than monitoring it forever.

## Services

```bash
systemctl list-units --type=service --state=running
systemctl status <name>                    # what is it, which package?
systemctl disable --now <name>             # stop it and keep it from starting at boot
systemctl mask <name>                      # stop anything from starting it
```

Look for things like web servers, FTP or Samba servers, print services, and desktop or Bluetooth services on a server image. Don't touch `kubelet`, `containerd`, `systemd-*` services, `sshd` (unless the task says so) or networking.

## Packages

```bash
apt list --installed | grep -i <name>      # Debian and Ubuntu
dpkg -S /usr/sbin/vsftpd                   # which package owns this file?
apt purge -y <package> && apt autoremove -y
snap list                                   # Ubuntu snaps are separate
dnf list installed / dnf remove <package>  # Red Hat family
```

`purge` also removes the package's configuration files, which is what you want for something that should never come back.

## Ports

```bash
ss -tlnp                                    # TCP listeners and their processes
ss -ulnp                                    # UDP listeners
lsof -i :21                                 # what is on port 21?
```

Every listener should be explainable: the kubelet on 10250, the API server on 6443 (control plane), etcd on 2379-2380, the CNI's own ports, SSH on 22. For anything else, find the process, then the package or service, and remove it.

## Users

```bash
getent passwd | awk -F: '$7 !~ /(nologin|false)$/ {print $1, $7}'   # accounts with a login shell
userdel -r olduser                                                  # remove an account and its home
usermod -L -s /usr/sbin/nologin svcuser                             # lock an account you must keep
```

Service accounts on the OS should have `nologin` shells. People should have named accounts, not shared ones.

## Kernel modules

The kernel loads modules for network protocols and file systems on demand. Some rarely used protocols, such as DCCP and SCTP, have had serious vulnerabilities, and a container can sometimes trigger the kernel to load a module just by opening a socket of that type. If no workload needs them, stop them from loading:

```bash
lsmod | grep -E 'dccp|sctp'                          # loaded now?
echo "blacklist dccp" >> /etc/modprobe.d/k8s-hardening.conf
echo "install dccp /bin/true" >> /etc/modprobe.d/k8s-hardening.conf
```

The `install ... /bin/true` line stops the module loading even when something asks for it explicitly; the `blacklist` line only stops automatic loading by alias.

## Keeping it small over time

Removing software once is not enough; nodes drift. Good habits:

- Build nodes from a minimal image with a script or an image pipeline, rather than changing running nodes by hand. Replace nodes instead of patching them in place where you can.
- Keep the remaining packages patched with the distribution's security updates.
- Review `systemctl list-units` and `ss -tlnp` output in your regular node checks, and alert on new listeners.
- Don't install debugging tools on nodes "just in case". Use a debug container (`kubectl debug node/<name> -it --image=busybox`) when you need one, and remove it after.

## Container-optimised operating systems

Some operating systems are built only to run containers: **Bottlerocket**, **Flatcar Container Linux** and **Talos Linux** are examples. They ship a minimal, often read-only root filesystem, no package manager, and few or no interactive logins, so most of this work is done for you. Managed Kubernetes services usually offer node images of this kind.

## A worked example

On `worker1`, `ss -tlnp` shows a listener on port 21 owned by `vsftpd`. Nothing in the cluster uses FTP.

```bash
systemctl disable --now vsftpd
apt purge -y vsftpd
ss -tlnp | grep :21          # nothing
```

Then check that the node is still Ready and its pods are running.

## Try it

1. On a test node, run `systemctl list-units --type=service --state=running` and explain each service.
2. Run `ss -tlnp` and match every listener to a component.
3. Install a harmless package you don't need (for example `apt install -y vsftpd`), find it with `ss`, then disable and purge it.
4. Clean up: confirm the package is gone with `dpkg -l | grep vsftpd`.

## Exam tips

- A task may name a service or package to remove, or ask you to find "an unnecessary service listening on port X". `ss -tlnp` gives you the process name.
- Use `systemctl disable --now` so the service is stopped now and after a reboot; then remove the package if the task asks.
- Don't remove anything the cluster needs: kubelet, containerd, the CNI, SSH.
- Check the node and its pods afterwards.

## Key terms

- **Attack surface**: everything an attacker can try to use or reach.
- **systemctl disable --now**: stop a service and keep it from starting at boot.
- **apt purge**: remove a package and its configuration files.
- **Container-optimised OS**: a minimal operating system built only to run containers.
