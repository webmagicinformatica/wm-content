# Lab: Create your own Ubuntu server and stop a runaway process

**Goal**

You will create your own Ubuntu server, `web01`, as a small virtual machine on your computer, log in to it, start a program that eats a whole CPU, find it with `top` and `pgrep`, and stop it cleanly with `kill`.

**Where and cost**

- **Environment:** your own computer (Windows, macOS or Linux) running **Multipass**, a free tool from Canonical that creates Ubuntu virtual machines. From now on, every lab runs on `web01` instead of the Codespace, because a Codespace has no systemd and the next labs need it.
- **Time:** about 15 minutes, most of it the first download.
- **Cost:** free. The virtual machine uses 2 GB of your computer's memory while it runs and up to 10 GB of disk space.

**Before you start**

- Check the system requirements on `https://canonical.com/multipass/install` for your operating system. On Windows, Multipass needs a supported hypervisor, and the page explains which editions work and how to turn it on.
- You need administrator rights on your computer to install Multipass.
- **Your Codespace is no longer needed.** If you finished the labs on installing software, you can delete it: go to `https://github.com/codespaces`, click the **...** menu next to it and choose **Delete**. Copy anything you want to keep first.

## Install Multipass and launch web01

1. Open `https://canonical.com/multipass/install` and follow the steps for your system:
   - **Windows** and **macOS**: download and run the installer.
   - **Linux**: in a terminal, run:

   ```bash
   sudo snap install multipass
   ```

2. Open a terminal on your computer: **PowerShell** on Windows, **Terminal** on macOS or Linux. Every `multipass` command in this lab is the same on all three.
3. Check that Multipass works:

   ```bash
   multipass version
   ```

   It prints a `multipass` line and a `multipassd` line, each with a version number.
4. Launch the server. This creates an Ubuntu virtual machine named `web01` with 2 GB of memory and a 10 GB disk, using the current Ubuntu LTS (long-term support) release:

   ```bash
   multipass launch --name web01 --memory 2G --disk 10G
   ```

   The first time, Multipass downloads the Ubuntu image, which can take a few minutes. It ends with `Launched: web01`.
5. List your servers:

   ```bash
   multipass list
   ```

   You see one row: the name `web01`, the state `Running`, an IPv4 address and the Ubuntu release. `multipass info web01` shows more, including memory and disk use.

## Log in and look around

1. Open a shell on the server:

   ```bash
   multipass shell web01
   ```

   The prompt changes to `ubuntu@web01:~$`. You are now user `ubuntu` on the server, and this user can run `sudo` without a password.
2. Check which system you are on:

   ```bash
   cat /etc/os-release
   ```

   The `PRETTY_NAME` line shows Ubuntu with a version ending in `LTS`. Note the version for your notes.
3. Check how many CPUs the server has:

   ```bash
   nproc
   ```

   It prints `1` unless you gave Multipass more CPUs. Remember this number for the next step.

## Start a runaway process and find it

1. Start a program that uses a whole CPU and never stops. `yes` prints `y` forever, and `> /dev/null` throws the output away:

   ```bash
   yes > /dev/null &
   ```

   The shell prints a job number and a PID, such as `[1] 2345`, and gives you the prompt back at once.
2. Watch it in `top`:

   ```bash
   top
   ```

   `yes` is at or near the top of the list, with `%CPU` close to `100.0`. On a 1-CPU server, the `%Cpu(s)` line shows almost no idle time (`id`). Press `q` to quit.
3. Find its PID by name:

   ```bash
   pgrep -a yes
   ```

   It prints one line: the PID and `yes`.
4. Look at its details. Replace `2345` with your PID:

   ```bash
   ps -o pid,ppid,user,stat,%cpu,cmd -p 2345
   ```

   The `USER` is `ubuntu`, `STAT` starts with `R` (running), and the `PPID` is your shell. Check with `echo $$`, which prints your shell's PID.

## Stop it with SIGTERM

1. Send it the polite signal, SIGTERM. Again, use your PID:

   ```bash
   kill 2345
   ```

   `kill` prints nothing itself. Straight away, or when you next press Enter, the shell reports `[1]+  Terminated              yes > /dev/null`.
2. Confirm it is gone:

   ```bash
   pgrep yes
   ```

   It prints nothing, because no process matches.
3. Practise job control too. Start `sleep 300`, press **Ctrl+Z**, and run `jobs`. You see `[1]+  Stopped                 sleep 300`. Run `bg` to let it continue in the background, then `kill %1` to stop it. The shell reports `Terminated` for it, straight away or after you next press Enter, and `jobs` then prints nothing.
4. Leave the server with `exit`. You are back in your computer's terminal.

**Check your work**

From your computer's terminal:

- `multipass list` shows `web01` with the state `Running`.
- `multipass exec web01 -- pgrep yes` prints nothing. (`multipass exec` runs one command on the server without opening a shell.)

**Clean up**

Keep `web01`: every lab from here on uses it. You can leave it running, or stop it to free your computer's memory:

```bash
multipass stop web01
```

Start it again with `multipass start web01` before the next lab. Its address can change after a restart, so run `multipass info web01` to see the current one when you need it.
