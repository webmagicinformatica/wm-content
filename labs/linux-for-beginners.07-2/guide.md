# Lab: Log in to your server with an SSH key

**Goal**

You will make an SSH key pair on your own computer, put the public key on `web01`, log in with it, and add a short `web01` entry to your SSH config file so that `ssh web01` is all you need to type.

**Where and cost**

- **Environment:** your Ubuntu server `web01` in Multipass, and a terminal on your own computer (Terminal on macOS or Linux, PowerShell on Windows).
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Continue with `web01` from **Lab: Trace a broken connection to your web server**. If it is stopped, run `multipass start web01`.
- Run `multipass info web01` and note the `IPv4` address.
- You need the `ssh` and `ssh-keygen` commands on your computer. macOS and Linux include them. On Windows 10 and 11 they come with the **OpenSSH Client**; if PowerShell says `ssh` is not recognised, open **Settings**, search for **Optional features**, and add **OpenSSH Client**.
- The `ubuntu` account on web01 has no password, and the server already refuses password logins. A key is the only way in over SSH.

## Make a key pair on your computer

1. Create the `.ssh` folder if it does not exist yet, then make the key.

   macOS or Linux:

   ```bash
   mkdir -p ~/.ssh && chmod 700 ~/.ssh
   ssh-keygen -t ed25519 -f ~/.ssh/web01_ed25519 -C "web01 lab key"
   ```

   Windows PowerShell:

   ```powershell
   New-Item -ItemType Directory -Force -Path $HOME\.ssh
   ssh-keygen -t ed25519 -f $HOME\.ssh\web01_ed25519 -C "web01 lab key"
   ```

2. When asked for a passphrase, you can press Enter twice to leave it empty for this practice server. For servers that matter, set a passphrase.

   The output says `Your identification has been saved in ...web01_ed25519` (the private key) and `Your public key has been saved in ...web01_ed25519.pub`, then shows a fingerprint and a small picture made of characters.
3. Show the public key:

   macOS or Linux:

   ```bash
   cat ~/.ssh/web01_ed25519.pub
   ```

   Windows PowerShell:

   ```powershell
   Get-Content $HOME\.ssh\web01_ed25519.pub
   ```

   It is one line that starts with `ssh-ed25519`, then a long string, then `web01 lab key`. Select the whole line and copy it. Never copy the file without `.pub`: that is your private key.

## Add the public key on web01

1. Open a shell on the server with `multipass shell web01`.
2. Look at what is already there:

   ```bash
   ls -la ~/.ssh
   ```

   You see `authorized_keys`. It already holds one key: the one Multipass uses for `multipass shell`. Keep it.
3. Append your key. Type `echo '`, paste your copied line, then type `' >> ~/.ssh/authorized_keys` and press Enter. The command looks like this, with your own key:

   ```bash
   echo 'ssh-ed25519 AAAAC3Nza...paste-your-own-key-here... web01 lab key' >> ~/.ssh/authorized_keys
   ```

   Use `>>` (append). A single `>` would delete the Multipass key.
4. Set and check the permissions:

   ```bash
   chmod 700 ~/.ssh
   chmod 600 ~/.ssh/authorized_keys
   ls -ld ~/.ssh
   ls -l ~/.ssh/authorized_keys
   wc -l ~/.ssh/authorized_keys
   ```

   You should see `drwx------` for the folder, `-rw-------` for the file, and `2` lines in it.
5. Show the server's host key fingerprint, so you can check it in the next part:

   ```bash
   ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
   ```

   It prints `256 SHA256:` followed by a string, then `(ED25519)`. Leave this shell open.

## Log in with ssh -i

1. On your computer, open a new terminal and store the address (use your own):

   macOS or Linux:

   ```bash
   WEB01=192.168.64.5
   ssh -i ~/.ssh/web01_ed25519 "ubuntu@$WEB01"
   ```

   Windows PowerShell:

   ```powershell
   $WEB01 = "192.168.64.5"
   ssh -i $HOME\.ssh\web01_ed25519 "ubuntu@$WEB01"
   ```

2. The first time, SSH asks: `The authenticity of host '192.168.64.5 (192.168.64.5)' can't be established.` and shows an `ED25519 key fingerprint is SHA256:...`. Compare it with the fingerprint web01 printed. If they match, type `yes` and press Enter.
3. You are logged in without a password, and the prompt shows `ubuntu@web01:~$`. Type `exit` to come back to your computer.

## Add a web01 entry to your SSH config

1. Add a `Host web01` block to `~/.ssh/config`. These commands create the file if it does not exist and add to it if it does.

   macOS or Linux (in the same terminal, so `$WEB01` is still set):

   ```bash
   cat >> ~/.ssh/config <<EOF
   Host web01
       HostName $WEB01
       User ubuntu
       IdentityFile ~/.ssh/web01_ed25519
   EOF
   chmod 600 ~/.ssh/config
   ```

   Windows PowerShell:

   ```powershell
   Add-Content -Path $HOME\.ssh\config -Value "Host web01", "    HostName $WEB01", "    User ubuntu", "    IdentityFile ~/.ssh/web01_ed25519"
   ```

2. Check the file. On macOS or Linux run `cat ~/.ssh/config`; on Windows run `Get-Content $HOME\.ssh\config`. The `HostName` line must show your real address, not `$WEB01`.
3. Log in with the short name:

   ```bash
   ssh web01
   ```

   There is no host key question this time, because the address is already in `known_hosts`. Type `exit`.

If `ssh web01` stops working after `web01` restarts, its address may have changed. Run `multipass info web01` and update the `HostName` line in the config file.

**Check your work**

You are done when `ssh web01 hostname` on your computer prints `web01` without asking for a password.

**Clean up**

Keep the key and the config entry: later labs use `ssh web01`. Type `exit` in the web01 shell. You can leave `web01` running, or stop it with `multipass stop web01`.
