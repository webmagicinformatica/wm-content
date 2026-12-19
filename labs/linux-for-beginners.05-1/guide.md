# Lab: Install, inspect and remove packages with apt

**Goal**

You will refresh apt's package lists, search for and install two small tools, use one of them on your `~/shop` folder, find out which files a package installed and which package owns a file, and then remove a package and the dependencies it no longer needs.

**Where and cost**

- **Environment:** your GitHub Codespace from the earlier labs. It runs Ubuntu, so the package manager is apt. You use `sudo`, which works without a password there.
- **Time:** about 12 minutes.
- **Cost:** free within the Codespaces free monthly usage. Stop the Codespace at the end.

**Before you start**

- You need the Codespace you have used since **Lab: Open a Linux terminal in a Codespace**, with the `~/shop` folder you built in the labs on files and folders.
- When apt asks `Do you want to continue? [Y/n]`, press Enter to accept the default, yes.
- The Codespace image already includes many tools. If a package you install is already there, apt says so; both outcomes are described below.

## Open your Codespace and refresh the lists

1. Go to `https://github.com/codespaces` and click your Codespace's name. Open a terminal if none is open (**Terminal > New Terminal**) and run `cd ~`.
2. Refresh the package lists:

   ```bash
   sudo apt update
   ```

   Read the output from top to bottom:
   - Lines starting with `Get:` download a fresh index; lines starting with `Hit:` mean the index had not changed. Each one names a repository and a suite, such as `noble-updates`.
   - `Reading package lists... Done` means apt has read the new lists.
   - The last line says either how many packages can be upgraded or `All packages are up to date.`

   Nothing was installed or upgraded. `update` only refreshes the lists.

## Search for and install two tools

1. Search for the `tree` package. A plain search matches descriptions too, so ask for names only:

   ```bash
   apt search --names-only '^tree$'
   ```

   You see `tree/noble-updates` (or a similar suite), a version and the description `displays an indented directory tree, in color`. If the line ends in `[installed]`, it is already on your system. apt may also print a warning that it "does not have a stable CLI interface"; that note is for scripts and you can ignore it here.
2. Install `tree` and `htop`:

   ```bash
   sudo apt install tree htop
   ```

   - If they are new, apt lists them under `The following NEW packages will be installed:`, possibly with a few libraries they depend on, then shows `Unpacking` and `Setting up` lines for each.
   - If they are already there, apt prints `tree is already the newest version` and the same for `htop`, then `0 newly installed`. That is fine.
3. Use `tree` on your project folder:

   ```bash
   tree ~/shop
   ```

   You see `/home/codespace/shop` with its folders `backup`, `config`, `logs` and `site` drawn as a tree, the files inside them, and `current -> site` for the symbolic link. The last line counts the directories and files.
4. Look at `htop` for a moment: run `htop`, watch the list of processes, then press `q` to quit.

## Inspect a package

1. Show the details of the `tree` package:

   ```bash
   apt show tree
   ```

   Find `Version`, `Depends` (only `libc6`, the basic C library) and `APT-Sources`, the repository it came from.
2. List every file the package installed:

   ```bash
   dpkg -L tree
   ```

   You see about a dozen paths, including `/usr/bin/tree` (the program) and `/usr/share/man/man1/tree.1.gz` (its man page).
3. Ask the opposite question: which package owns a file?

   ```bash
   dpkg -S /usr/bin/tree
   ```

   It prints `tree: /usr/bin/tree`: the package name, a colon and the path.
4. Note the answer:

   ```bash
   echo "/usr/bin/tree is owned by the package: tree" >> ~/notes.txt
   ```

## Remove a package and its leftovers

1. Remove `htop`:

   ```bash
   sudo apt remove htop
   ```

   apt lists `htop` under `The following packages will be REMOVED:`. It may also say that some packages "were automatically installed and are no longer required", such as `libnl-3-200`, and suggest `apt autoremove`.
2. Check its status:

   ```bash
   dpkg -l htop
   ```

   You see either `dpkg-query: no packages found matching htop`, or a line starting with `rc` (removed, config files kept) or `un` (not installed). What matters is that it no longer starts with `ii`.
3. Remove the dependencies nothing needs any more:

   ```bash
   sudo apt autoremove
   ```

   apt either lists the packages it removes, such as the `libnl` libraries, or prints `0 upgraded, 0 newly installed, 0 to remove`. Both are fine: autoremove only removes packages that were installed automatically and are no longer needed.

**Check your work**

You are done when:

- `tree --version` prints a version line starting with `tree v`;
- `dpkg -l htop` shows no line starting with `ii`;
- `tail -n 1 ~/notes.txt` shows that `/usr/bin/tree` is owned by the package `tree`.

**Clean up**

Keep `tree` installed. Stop the Codespace, but keep it: the next lab continues in it. Open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter, or use the **...** menu next to your Codespace on `https://github.com/codespaces` and choose **Stop codespace**.
