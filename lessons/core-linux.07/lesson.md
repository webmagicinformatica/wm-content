# Packages: apt and dnf

You need a small tool on a server, say `tree` to draw a folder as a tree. On your laptop you might download an installer from a website. On Linux you almost never do that. You ask the **package manager**, and it finds the tool, checks it, installs it with everything it needs, and keeps it updated afterwards. A package manager is like an app store for the command line, with a list of software it refreshes from shops it trusts.

## Packages, repositories and dependencies

- A **package** is one file that holds a program's files plus information about it: its name, version, description and what else it needs. Debian-family systems use `.deb` packages; Red Hat-family systems use `.rpm` packages.
- A **repository** is a server that stores packages and an index of them. Your distribution runs its own repositories, and each machine has a list of the repositories it uses.
- A **dependency** is another package that a package needs in order to work, such as a shared library. The package manager works out the dependencies and installs them for you.

The package manager keeps a local copy of each repository's index, the **package lists**. It decides what to install from that copy, so the copy has to be fresh.

## apt on Debian and Ubuntu

| Command | What it does |
|---|---|
| `sudo apt update` | Downloads fresh package lists. Installs nothing |
| `sudo apt upgrade` | Installs newer versions of the packages you already have |
| `sudo apt install tree` | Installs a package and its dependencies |
| `sudo apt remove tree` | Removes the package but keeps its system-wide config files |
| `sudo apt purge tree` | Removes the package and its config files |
| `sudo apt autoremove` | Removes dependencies that were installed automatically and are no longer needed |
| `apt search tree` | Searches package names and descriptions |
| `apt show tree` | Shows one package's version, size, dependencies and description |

Two pairs are easy to mix up:

- **`update` vs `upgrade`**: `update` only refreshes the lists, so apt knows what is new. `upgrade` actually installs the new versions. Run them in that order: `sudo apt update && sudo apt upgrade`.
- **`remove` vs `purge`**: `remove` leaves configuration files in `/etc` behind, so a reinstall picks up your old settings. `purge` deletes them too. Neither touches files in users' home folders.

`sudo apt full-upgrade` is like `upgrade`, but it may also remove packages when that is needed to finish the upgrade.

## dnf on RHEL, Fedora, Rocky Linux and AlmaLinux

| Command | What it does |
|---|---|
| `sudo dnf install tree` | Installs a package and its dependencies |
| `sudo dnf upgrade` | Installs newer versions of installed packages |
| `sudo dnf remove tree` | Removes the package, and dependencies nothing else needs |
| `dnf search tree` | Searches names and descriptions |
| `dnf info tree` | Shows one package's details |
| `dnf check-update` | Lists available updates without installing them |

There is no separate "refresh the lists" step: dnf refreshes its repository data by itself when the copy is old. Be careful with `dnf update`. It is another name for `dnf upgrade`, so it **installs** updates, unlike `apt update`.

## What is installed, and who owns this file?

| Question | Debian family | Red Hat family |
|---|---|---|
| List installed packages | `dpkg -l` or `apt list --installed` | `rpm -qa` |
| Which files did a package install? | `dpkg -L tree` | `rpm -ql tree` |
| Which package owns this file? | `dpkg -S /usr/bin/tree` | `rpm -qf /usr/bin/tree` |

`dpkg` and `rpm` are the low-level tools underneath. They work on packages that are already installed or on a package file, but they do not download anything or resolve dependencies. `apt` and `dnf` do that part.

In `dpkg -l` output, the first two letters are the status. `ii` means installed. `rc` means removed, but its config files are still there, so `apt purge` would finish the job.

## Scripts and -y

apt and dnf ask "Do you want to continue? [Y/n]" before they install or remove anything extra. In a script there is nobody to answer, so add `-y` to say yes in advance. In scripts, use `apt-get` rather than `apt`. They accept the same everyday commands, but `apt` is designed for people and warns that its output may change between versions.

```bash
sudo apt-get update
sudo apt-get install -y tree
```

## Worked example

On an Ubuntu machine:

```bash
$ sudo apt update
...
Reading package lists... Done
$ sudo apt install tree
The following NEW packages will be installed:
  tree
...
Setting up tree (2.1.1-2ubuntu3.24.04.2) ...
$ dpkg -S /usr/bin/tree
tree: /usr/bin/tree
$ sudo apt remove tree
```

On a Rocky Linux machine, the same task is:

```bash
sudo dnf install tree
rpm -qf /usr/bin/tree
sudo dnf remove tree
```

Version numbers in your output will differ.

## Try it

You need a Debian or Ubuntu machine where you can use `sudo`.

1. Run `sudo apt update` and read the last lines.
2. Run `apt show tree`, then `sudo apt install tree`.
3. Run `tree /etc/apt` to see it work, then `dpkg -L tree`.
4. Run `dpkg -S /usr/bin/tree` to confirm the owner.
5. Clean up: `sudo apt remove tree`, then `sudo apt autoremove`. Skip this step if `tree` was already installed before you began.

## Common mistakes

- Installing without `apt update` on a new machine and getting "Unable to locate package". Refresh the lists first.
- Expecting `apt update` to install updates. It only refreshes the lists; `upgrade` installs.
- Running `dnf update` to "refresh the lists". On dnf, it installs updates.
- Using `remove` when you wanted a clean slate. Use `purge` to delete the config files too.
- Leaving out `-y` in a script, so it waits forever for an answer.

## Key terms

- **Package**: a file holding a program, its version and the list of what it depends on.
- **Repository**: a server that stores packages and an index of them.
- **Dependency**: another package a package needs in order to work.
- **Package lists**: the local copy of each repository's index, refreshed by `apt update`.
- **Purge**: removing a package together with its configuration files.
- **Autoremove**: removing automatically installed dependencies that nothing needs any more.
