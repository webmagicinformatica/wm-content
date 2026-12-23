# Lab: Build node1 and node2 and practise the exam's ssh routine

**Goal**

You will build the lab that every later lab uses: two Ubuntu servers, `node1` and `node2`, that know each other by name, with an SSH key that lets user `ubuntu` on `node1` log in to `node2`. Then you will practise the routine of every exam task: ssh to the named host, `sudo -i`, make a change, verify it, and `exit` back.

**Where and cost**

- **Environment:** your own computer (Windows, macOS or Linux) running **Multipass**, a free tool from Canonical that creates Ubuntu virtual machines.
- **Time:** about 15 minutes, most of it the first image download.
- **Cost:** free. While both servers run they use 4 GB of your computer's memory and up to 30 GB of disk space.

**Before you start**

- Check the requirements on `https://canonical.com/multipass/install`. On Windows, Multipass needs a supported hypervisor (the software that runs virtual machines); the page explains which Windows editions work and how to turn it on. You need administrator rights to install it.
- A computer with 8 GB of memory or more is comfortable. Close large programs if you have less.
- Commands in grey boxes run either in your **computer's terminal** (PowerShell on Windows, Terminal on macOS or Linux) or **inside a server**. Each step says which.

## Install Multipass and launch two servers

1. Install Multipass from `https://canonical.com/multipass/install`:
   - **Windows** and **macOS**: download and run the installer. (On macOS with Homebrew, `brew install --cask multipass` also works.)
   - **Linux**: in a terminal, run `sudo snap install multipass`.
2. In your computer's terminal, check it works:

   ```bash
   multipass version
   ```

   It prints a `multipass` line and a `multipassd` line, each with a version number.
3. Launch the two servers. Each gets 2 GB of memory and a 15 GB disk, with the current Ubuntu LTS release:

   ```bash
   multipass launch --name node1 --memory 2G --disk 15G
   multipass launch --name node2 --memory 2G --disk 15G
   ```

   Each ends with `Launched: node1` or `Launched: node2`. The first launch downloads the image and can take a few minutes. If you see an error about an unknown option, your Multipass is old: update it from the install page and try again.
4. List them:

   ```bash
   multipass list
   ```

   Both show `Running`, an IPv4 address and the Ubuntu release. Write down both addresses, for example `192.168.64.5` for `node1` and `192.168.64.6` for `node2`. Yours will differ.

   **If both servers show the same address** (such as `10.0.2.15`), they are on separate private networks and cannot reach each other. This happens on some setups, for example Windows with the VirtualBox driver. Delete them (`multipass delete --purge node1 node2`), run `multipass networks` to see the networks you can bridge to, and launch again with `--network <name>` added to each command, using a name from that list. Then use the address each server gets on that network.

## Put both names in /etc/hosts

Do these steps on **each** server, `node1` first, then `node2`.

1. Open a shell on the server from your computer's terminal:

   ```bash
   multipass shell node1
   ```

   The prompt changes to `ubuntu@node1:~$`.
2. Find the server's own address and interface name. The interface name varies (`ens3`, `enp0s1`, `eth0` and others):

   ```bash
   ip -br a
   ```

   The address on the line that is not `lo` matches the one `multipass list` showed.
3. Check whether cloud-init rewrites `/etc/hosts` at boot:

   ```bash
   head -n 5 /etc/hosts
   ```

   If the top of the file says it is managed by cloud-init (`manage_etc_hosts`), changes to `/etc/hosts` are lost at the next boot: make the same change in the template file the message names as well. On a standard Multipass server there is no such message.
4. Add both names, replacing the two addresses with yours:

   ```bash
   printf '%s node1\n%s node2\n' 192.168.64.5 192.168.64.6 | sudo tee -a /etc/hosts
   ```

   `tee -a` appends, and echoes the two lines it added.
5. Test name resolution:

   ```bash
   getent hosts node1 node2
   ping -c1 node2
   ```

   `getent` prints both addresses with their names, and `ping` ends with `1 received`.
6. Type `exit` to leave the server, then repeat steps 1 to 5 with `multipass shell node2`.

## Create an SSH key on node1 and trust it on node2

1. Open a shell on `node1` (`multipass shell node1`) and create a key pair for user `ubuntu`, with no passphrase:

   ```bash
   ssh-keygen -t ed25519 -N '' -f ~/.ssh/id_ed25519
   ```

   It prints where it saved the private key and `id_ed25519.pub`. Type `exit`.
2. Copy the public key to `node2` through your computer. In your computer's terminal, in your home folder:

   ```bash
   multipass transfer node1:/home/ubuntu/.ssh/id_ed25519.pub node1.pub
   multipass transfer node1.pub node2:/home/ubuntu/node1.pub
   ```

   Both commands print nothing when they succeed. (On Linux, Multipass can only read and write files inside your home folder, so run them there.)
3. Add the key to `node2`'s list of allowed keys:

   ```bash
   multipass shell node2
   cat ~/node1.pub >> ~/.ssh/authorized_keys
   rm ~/node1.pub
   tail -n 1 ~/.ssh/authorized_keys
   exit
   ```

   The last line shown starts with `ssh-ed25519` and ends with `ubuntu@node1`. Use `>>`: a single `>` would delete the key Multipass itself uses.

   **Fallback:** if `multipass transfer` fails, run `cat ~/.ssh/id_ed25519.pub` on `node1`, copy the line, and on `node2` run `echo 'PASTE-THE-LINE-HERE' >> ~/.ssh/authorized_keys`.
4. Test from `node1`:

   ```bash
   multipass shell node1
   ssh node2 hostname
   ```

   The first time, SSH asks whether you trust `node2`'s host key. Type `yes` and press Enter. It then prints `node2` without asking for a password.

## Practise the exam routine

Stay on `node1`. This is exactly what you will do for every exam task.

1. Connect to the named host and check the prompt shows `ubuntu@node2`:

   ```bash
   ssh node2
   ```

2. Become root. The prompt changes to `root@node2:~#`:

   ```bash
   sudo -i
   ```

3. Make the change, then verify it:

   ```bash
   echo "node2 is ready" > /root/ready.txt
   cat /root/ready.txt
   ```

4. Type `exit` to leave the root shell, then `exit` again to leave `node2`. The prompt is back to `ubuntu@node1:~$`.

**Check your work**

On `node1`, as `ubuntu`:

```bash
ssh node2 cat /root/ready.txt
ssh node2 sudo cat /root/ready.txt
ping -c1 node2
```

- The first command fails with `Permission denied`, because `ubuntu` cannot read root's home.
- The second prints `node2 is ready`.
- `ping` ends with `1 received`.

If all three behave like this, your lab is ready.

**Clean up**

Keep both servers: every lab uses them. When you finish for the day, free your computer's memory from your computer's terminal:

```bash
multipass stop node1 node2
```

Start them again with `multipass start node1 node2`. Run `multipass list` after a start: the addresses usually stay the same, but if one changes, update `/etc/hosts` on both servers. You can delete `node1.pub` from your home folder.
