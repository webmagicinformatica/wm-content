# Lab: Inspect repositories and install a downloaded .deb

**Goal**

You will read the files that tell apt where its software comes from, see which signing key each repository uses, check where a package's versions come from with `apt policy`, then download a package file, look inside it, install it with its dependencies, run it and remove it again.

**Where and cost**

- **Environment:** your GitHub Codespace from the earlier labs, running Ubuntu.
- **Time:** about 12 minutes.
- **Cost:** free within the Codespaces free monthly usage. Stop the Codespace at the end.

**Before you start**

- Finish **Lab: Install, inspect and remove packages with apt** first. This lab uses the package lists it refreshed and the `tree` package it installed.
- Nothing in this lab adds a repository or a key. You only read them.

## Read the sources and the keys

1. Open your Codespace from `https://github.com/codespaces`, open a terminal if needed, and run `cd ~`.
2. List the repository files:

   ```bash
   ls /etc/apt/sources.list.d/
   ```

   You see `ubuntu.sources`. You may see other files too, added by tools that come with the Codespace image; they can end in `.list` or `.sources`.
3. Read Ubuntu's own sources file:

   ```bash
   cat /etc/apt/sources.list.d/ubuntu.sources
   ```

   It starts with comment lines beginning with `#`. Below them are blocks in the deb822 format, one field per line: `Types: deb`, `URIs:` with an `ubuntu.com` address, `Suites:` such as `noble noble-updates noble-backports`, `Components:` and `Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg`. A second block covers the security updates.
4. If another file was listed in step 2, read it with `cat` too. A `.list` file has one line per repository, starting with `deb`, and its key appears inside square brackets as `signed-by=`.
5. Look at the old main file and the keys:

   ```bash
   cat /etc/apt/sources.list
   ls /etc/apt/keyrings /usr/share/keyrings
   ```

   `sources.list` holds only comments, saying that Ubuntu's sources have moved to `ubuntu.sources`. If it is missing, `cat` says `No such file or directory`, which is also fine. The `ls` shows the key files; `ubuntu-archive-keyring.gpg` is the one named by `Signed-By`. `/etc/apt/keyrings` may be empty.

## Check where a package comes from

1. Ask apt about a package you have:

   ```bash
   apt policy tree
   ```

   `Installed:` and `Candidate:` show the same version. In the version table, `***` marks the installed version, `500` lines show the Ubuntu repository it comes from, and `100 /var/lib/dpkg/status` means "installed on this machine".
2. Now one you do not have:

   ```bash
   apt policy cowsay
   ```

   You see `Installed: (none)` and a `Candidate:` version from the `noble/universe` repository. That is the version `apt install` would choose. If `Candidate` is `(none)`, run `sudo apt update` and try again.

## Download and inspect a package file

1. Download the package file into your home folder, without installing it:

   ```bash
   apt download cowsay
   ls -l cowsay_*.deb
   ```

   apt prints one `Get:` line and `Fetched`, then `ls` shows a file such as `cowsay_3.03+dfsg2-8_all.deb`, under 20 KB. `all` means it works on any processor type.
2. Look inside it:

   ```bash
   dpkg -I cowsay_*.deb
   ```

   You see `new Debian package` and a list of fields: `Package: cowsay`, its `Version`, and `Depends:`, which names `libtext-charwidth-perl` and Perl. Those are what apt will need to install alongside it.

## Install it, run it and remove it

1. Install the file. Start the name with `./` so apt treats it as a file, not as a package name:

   ```bash
   sudo apt install ./cowsay_*.deb
   ```

   apt lists `cowsay` under the new packages, together with any dependency that is missing, and sets them up. A line starting with `N:` that says the download is "performed unsandboxed as root" is a harmless note about file permissions in your home folder.
2. Run it. The program is installed in `/usr/games`, which may not be on your search path, so use the full path:

   ```bash
   /usr/games/cowsay Hello from apt
   ```

   A cow made of text characters says "Hello from apt" in a speech bubble.
3. Run `apt policy cowsay` again. Now `Installed:` shows the version and `***` marks it.
4. Remove it, and the dependency it no longer needs:

   ```bash
   sudo apt remove cowsay
   sudo apt autoremove
   ```

   The first command lists `cowsay` under the packages to be removed. The second removes `libtext-charwidth-perl` if it was installed only for cowsay, or reports `0 to remove`.

**Check your work**

You are done when:

- you saw a `Candidate:` version for `cowsay` in `apt policy cowsay`;
- the `.deb` file installed and `/usr/games/cowsay` printed the cow;
- `dpkg -l cowsay` now prints `no packages found matching cowsay`, or a line that does not start with `ii`.

**Clean up**

1. Delete the downloaded file:

   ```bash
   rm ~/cowsay_*.deb
   ```

2. Stop the Codespace. Open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter, or use the **...** menu next to it on `https://github.com/codespaces` and choose **Stop codespace**.

The next labs run on your own Ubuntu server instead of the Codespace. Once you are sure you no longer need anything in the Codespace, you can delete it from the same **...** menu with **Delete**.
