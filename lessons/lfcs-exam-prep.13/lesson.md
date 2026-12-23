# Package detective work: who owns a file, verify, hold and downgrade

A task says: "Find which package installed `/usr/sbin/sshd` and write its name to `/root/owner.txt`." Another says: "Install `dig`, and make sure the `tree` package is never upgraded." None of these is about installing software in general. They are about asking the package database questions: who owns this file, what would provide that command, has anything changed, and which version should stay. Ubuntu and the RHEL family ask the same questions with different tools.

## Which package owns a file

| Question | Ubuntu (dpkg, apt) | RHEL family (rpm, dnf) |
|---|---|---|
| Which installed package owns this file? | `dpkg -S /usr/sbin/sshd` | `rpm -qf /usr/sbin/sshd` |
| Which package would provide it? | `apt-file search --regexp '/dig$'` | `dnf provides '*/bin/dig'` |
| List a package's files | `dpkg -L openssh-server` | `rpm -ql openssh-server` |
| Only its configuration files | `dpkg-query -W -f='${Conffiles}\n' openssh-server` | `rpm -qc openssh-server` |

`dpkg -S` prints `openssh-server: /usr/sbin/sshd`. `rpm -qf` prints the full name with version, such as `openssh-server-` followed by the version and release; add `--qf '%{NAME}\n'` to print the name only. On current systems `/bin` is a link to `/usr/bin`, and the package database may record either path, so if `dpkg -S` finds nothing, try the other form of the path.

`apt-file` is a separate package with its own index: run `sudo apt install apt-file` and `sudo apt-file update` first. On Ubuntu, simply typing a missing command often prints a suggestion too ("can be installed with sudo apt install ..."). `dnf provides` works straight away, because dnf downloads the file lists from the repositories.

## Verifying installed files

Package databases store a checksum for each file, so you can ask what has changed since installation.

- `rpm -V openssh-server` prints nothing when all files match. Otherwise each line shows letters such as `S` (size), `5` (checksum) and `T` (modification time), a `c` for configuration files, and the path. `rpm -Va` checks every package.
- On Ubuntu, `dpkg --verify openssh-server` uses a similar format, and the `debsums` package gives `debsums -c` (list changed files) and `debsums -s PACKAGE` (report only problems).

A changed configuration file is normal. A changed binary in `/usr/bin` is worth investigating.

## Package information and history

- `apt show tree` and `dnf info tree` describe a package: version, size, dependencies and repository.
- `apt-cache policy tree` shows the installed version, the **candidate** (what an upgrade would install) and every version available from each repository. `apt list -a tree` gives a shorter list.
- `dnf history` lists every transaction with a number; `dnf history info 12` shows what it changed and `sudo dnf history undo 12` reverses it. On Ubuntu, `/var/log/apt/history.log` keeps a similar record.

## Holding and choosing versions

To stop a package being upgraded:

```bash
sudo apt-mark hold tree        # Ubuntu
apt-mark showhold              # lists: tree
sudo apt-mark unhold tree
```

```bash
sudo dnf install 'dnf-command(versionlock)'   # RHEL family: adds the plugin
sudo dnf versionlock add tree
dnf versionlock list
sudo dnf versionlock delete tree
```

To install a particular version, take the exact version string from `apt-cache policy` or `dnf list --showduplicates tree`, then run `sudo apt install tree=VERSION` or `sudo dnf install tree-VERSION`. Going back to an older version is a downgrade: apt needs `--allow-downgrades` when you name the older version, and dnf has `sudo dnf downgrade tree`. A held package must be unheld before apt will change it.

## Repository files

| | Ubuntu | RHEL family |
|---|---|---|
| Where | `/etc/apt/sources.list.d/*.sources` (deb822) and older `*.list` files | `/etc/yum.repos.d/*.repo` |
| Turn a source off | `Enabled: no` | `enabled=0` |
| Signature checks | `Signed-By:` key file | `gpgcheck=1` and `gpgkey=` |
| List what is used | `apt-cache policy` | `dnf repolist` (`--all` for disabled ones) |

Current Ubuntu releases keep their own sources in `/etc/apt/sources.list.d/ubuntu.sources`. Never turn signature checks off to make an error go away; fix the key instead. The formats are in `man 5 sources.list` and `man 5 dnf.conf`.

## Cleaning up

`sudo apt autoremove` and `sudo dnf autoremove` remove dependencies nothing needs any more. `sudo apt clean` and `sudo dnf clean all` empty the download caches, which can free space on a full `/var`.

## Try it

On an Ubuntu server:

1. `dpkg -S /usr/sbin/sshd`, then `dpkg -L openssh-server | head`.
2. `dpkg --verify openssh-server`. It prints nothing, or only configuration files you changed.
3. `sudo apt install -y tree`, then `sudo apt-mark hold tree` and `apt-mark showhold`.
4. `apt-cache policy tree` and read the installed and candidate versions.
5. Clean up: `sudo apt-mark unhold tree` and, if you don't want it, `sudo apt remove -y tree`.

## Exam tips

- **[OD]** "Which package owns this file" is `dpkg -S` or `rpm -qf`; "which package provides this command" is `apt-file search` or `dnf provides`.
- **[OD]** Write only what the task asks for to the answer file: the package name, not the whole output line, unless the task says otherwise.
- **[OD]** Holds are checked with `apt-mark showhold` or `dnf versionlock list`; run the check yourself before moving on.
- **[OD]** Repository syntax is in `man 5 sources.list` and `man 5 dnf.conf`; `/etc/yum.repos.d/` and `/etc/apt/sources.list.d/` have working examples to copy.

## Key terms

- **Package database**: the record of installed packages, their files and checksums, kept by dpkg or rpm.
- **Candidate version**: the version apt would install or upgrade to now.
- **Hold (version lock)**: a mark that stops the package manager from changing a package's version.
- **deb822**: the multi-line `Key: value` format used by `.sources` files.
