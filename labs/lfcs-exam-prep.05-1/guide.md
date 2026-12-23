# Lab: Package detective on Ubuntu (and Rocky)

**Goal**

On node1 you will answer three exam-style package questions: which package owns the SSH server program, how to keep a package at its current version, and which package provides a missing command. If you built rocky1, you will repeat the same questions with rpm and dnf.

**Where and cost**

- **Environment:** your lab server node1 (Ubuntu, Multipass on your computer); optionally rocky1 (Rocky Linux).
- **Time:** about 12 minutes, plus 5 for the optional Rocky Linux part.
- **Cost:** free. The packages come from the distributions' own repositories.

**Before you start**

Open a root shell on node1:

```bash
multipass shell node1
sudo -i
apt update
```

`apt update` refreshes the package lists so the installs below find current versions.

## Who owns /usr/sbin/sshd

1. Ask the package database:

   ```bash
   dpkg -S /usr/sbin/sshd
   ```

   It prints `openssh-server: /usr/sbin/sshd`: the package name, a colon, and the path. If it prints `no path found matching pattern`, try `dpkg -S /sbin/sshd`, because the database may record the path without `/usr`.

2. Write only the package name to the answer file, as an exam task expects:

   ```bash
   dpkg -S /usr/sbin/sshd | cut -d: -f1 > /root/owner.txt
   cat /root/owner.txt
   ```

   It prints `openssh-server`.

3. List the files that package installed:

   ```bash
   dpkg -L openssh-server
   ```

   You see `/usr/sbin/sshd`, the systemd units such as `/usr/lib/systemd/system/ssh.service`, and documentation under `/usr/share/doc/openssh-server`. Its configuration files are listed with `dpkg-query -W -f='${Conffiles}\n' openssh-server`.

## Install tree and hold it

1. Install the package:

   ```bash
   apt install -y tree
   tree -L 1 /etc/ssh
   ```

   `tree` draws the folder with its files.

2. See the installed and candidate versions:

   ```bash
   apt-cache policy tree
   ```

   `Installed:` and `Candidate:` show the same version, and the version table shows which repository it came from.

3. Hold it, so `apt upgrade` leaves it alone:

   ```bash
   apt-mark hold tree
   apt-mark showhold
   ```

   `apt-mark hold` prints `tree set on hold.`, and `showhold` prints `tree`.

## Find the package that provides dig

1. Check whether the command is already there:

   ```bash
   command -v dig
   ```

   - If it prints `/usr/bin/dig`, dig is installed. Find its package with `dpkg -S /usr/bin/dig` and go to step 4.
   - If it prints nothing, continue with step 2.

2. Install `apt-file` and build its index. It searches the file lists of every package in the repositories, installed or not:

   ```bash
   apt install -y apt-file
   apt-file update
   ```

3. Search for a file whose path ends in `/bin/dig`:

   ```bash
   apt-file search --regexp '/bin/dig$'
   ```

   It prints a line such as `bind9-dnsutils: /usr/bin/dig`. The name before the colon is the package. Install it, using the name you saw:

   ```bash
   apt install -y bind9-dnsutils
   ```

4. Test it:

   ```bash
   dig +short example.com
   ```

   It prints one or more IP addresses for `example.com`.

## Optional: the same on rocky1

On rocky1, open a root shell with `sudo -i` and run:

```bash
rpm -qf /usr/sbin/sshd
rpm -qf --qf '%{NAME}\n' /usr/sbin/sshd
rpm -ql openssh-server | head
```

The first command prints the full name with version and release; the second prints only `openssh-server`.

```bash
dnf provides '*/bin/dig'
dnf install -y bind-utils
```

`dnf provides` lists `bind-utils` as the package that contains `/usr/bin/dig`.

```bash
dnf install -y tree 'dnf-command(versionlock)'
dnf versionlock add tree
dnf versionlock list
```

`versionlock list` shows a `tree` entry with its version. Remove the lock afterwards with `dnf versionlock delete tree`.

**Check your work**

On node1:

```bash
cat /root/owner.txt
apt-mark showhold
dig +short example.com
```

- `/root/owner.txt` holds `openssh-server`, the owner of `/usr/sbin/sshd`.
- `apt-mark showhold` lists `tree`.
- `dig +short example.com` answers with at least one address.

**Clean up**

Release the hold and keep the package installed:

```bash
apt-mark unhold tree
apt-mark showhold
```

`unhold` prints `Canceled hold on tree.` and `showhold` now prints nothing. Keep `tree`, `apt-file` and `dig` installed; they are useful in later labs. On rocky1, run `dnf versionlock delete tree` if you added the lock. Type `exit` twice to leave node1.
