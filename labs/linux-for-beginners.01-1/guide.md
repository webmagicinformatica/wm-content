# Lab: Open a Linux terminal in a Codespace

**Goal**

You will create a free Linux environment in your browser with GitHub Codespaces, read its prompt, and find out who you are, which machine you are on, which distribution and kernel it runs and which shell you are using. You will save the answers in a small notes file.

**Where and cost**

- **Environment:** a GitHub Codespace made from GitHub's **Blank** template. It is an Ubuntu-based Linux container that opens in your browser with an editor and a terminal. You work as the user `codespace`, who can use `sudo` without a password.
- **Time:** about 10 minutes.
- **Cost:** free on a personal GitHub account, within the Codespaces free monthly usage. A running Codespace uses that allowance, so stop it at the end of every lab. For the current free usage and how billing works, check the GitHub Codespaces billing documentation ("About billing for GitHub Codespaces" in GitHub Docs).

**Before you start**

- You need a free GitHub account. Sign in at `https://github.com`.
- Use a modern browser on any computer. Nothing is installed on your computer.
- You will use this same Codespace for every lab up to and including the labs on installing software. Keep it: stop it at the end of each lab, but do not delete it.

## Create the Codespace

1. Go to `https://github.com/codespaces/templates`.
2. Find the template named **Blank** and click **Use this template**.
3. Wait while GitHub builds the Codespace. This can take a minute or two. An editor that looks like Visual Studio Code opens in your browser.
4. Look for the terminal panel at the bottom of the window. If there is none, open the menu (the three-line icon at the top left) and choose **Terminal > New Terminal**.

## Read the prompt

1. Look at the line where the cursor is waiting. It looks similar to this, with your own GitHub user name:

   ```text
   @your-username ➜ /workspaces/codespaces-blank $
   ```

   This prompt is customised. It shows your GitHub user name, an arrow, and the current folder. It may also show a branch name in brackets. It still ends with `$`, which means you are a normal user, not root.
2. Move to your home folder:

   ```bash
   cd ~
   ```

   The folder part of the prompt changes to `~`, which is short for your home folder.

## Who and where am I?

1. Run these three commands one at a time:

   ```bash
   whoami
   hostname
   pwd
   ```

   - `whoami` prints `codespace`. That is your Linux user name inside the Codespace, which is different from your GitHub user name in the prompt.
   - `hostname` prints the machine's name, a generated name such as `codespaces-` followed by letters and numbers.
   - `pwd` prints `/home/codespace`, the full path of your home folder.

## Which distribution and kernel?

1. Print the file that describes the distribution:

   ```bash
   cat /etc/os-release
   ```

   You see about a dozen lines. Look for `NAME="Ubuntu"` and a `VERSION` line such as `24.04.x LTS (Noble Numbat)`. A newer Ubuntu release is fine; the commands in these labs work the same.
2. Print the kernel version:

   ```bash
   uname -r
   ```

   You see one line with a version number, something like `6.8.0-1030-azure`. The numbers on your screen will differ. A Codespace is a container, so this is the kernel of the virtual machine it runs on. That is why it does not match the Ubuntu version.

## Which shell? Save your answers

1. Print your login shell:

   ```bash
   echo $SHELL
   ```

   You should see `/bin/bash`, the bash shell.
2. Save your answers in a file called `notes.txt` in your home folder. Copy and run these lines one at a time:

   ```bash
   echo "User: $(whoami)" > ~/notes.txt
   echo "Distribution: $(grep PRETTY_NAME /etc/os-release)" >> ~/notes.txt
   echo "Kernel: $(uname -r)" >> ~/notes.txt
   echo "Shell: $SHELL" >> ~/notes.txt
   ```

   They print nothing. `$( )` runs the command inside the brackets and puts its output into the line. `>` creates the file (or replaces it), and `>>` adds a line to the end of it. You will learn these in detail later; for now, copy them exactly.

**Check your work**

Run:

```bash
cat ~/notes.txt
```

You are done when it prints four lines: `User: codespace`, a `Distribution:` line that contains `Ubuntu` and its version, a `Kernel:` line with the version from `uname -r`, and `Shell: /bin/bash`.

**Clean up**

Stop the Codespace so it stops using your free monthly usage, but keep it: the next labs continue in it, and they use `~/notes.txt`.

- In the Codespace, open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter.
- Or go to `https://github.com/codespaces`, click the **...** menu next to your Codespace and choose **Stop codespace**.

Next time, go to `https://github.com/codespaces` and click your Codespace's name to open it again. GitHub deletes a stopped Codespace automatically if you do not use it for a while (30 days by default), so try to keep working through the labs at a steady pace.
