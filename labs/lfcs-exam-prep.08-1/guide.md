# Lab: SSH on a new port, for one group, through a client config

**Goal**

On node2, make OpenSSH listen on port 2222 as well as port 22 and accept logins only from members of the group `sshusers` (and from `ubuntu`, which Multipass needs). On node1, add a `Host lab2` entry so that `ssh lab2` reaches node2 on the new port.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Both servers are running (`multipass list`), and `ssh node2 hostname` from node1 works with the key from the first lab.
- Multipass reaches each server over SSH on port 22 as `ubuntu`. Everything in this lab keeps port 22 and the `ubuntu` user working, so you can always get back in with `multipass shell node2`.
- Keep one shell on node2 open for the whole lab. A session that is already open is not affected by the changes, so it is your way back if something goes wrong.

## Create the group and the drop-in on node2

1. Open a shell on node2 from your computer and become root:

   ```bash
   multipass shell node2
   sudo -i
   ```

2. Create the group and add `ubuntu` to it:

   ```bash
   groupadd sshusers
   usermod -aG sshusers ubuntu
   getent group sshusers
   ```

   The last command prints `sshusers:x:1002:ubuntu` (the GID may differ).

3. Look at the files sshd already reads. The main file includes the drop-in folder at its top, and the first value read for a keyword wins:

   ```bash
   grep -n Include /etc/ssh/sshd_config
   ls /etc/ssh/sshd_config.d/
   ```

   You see `Include /etc/ssh/sshd_config.d/*.conf` and files such as `50-cloud-init.conf` and `60-cloudimg-settings.conf`.

4. Write your drop-in with a low number so it is read first:

   ```bash
   cat > /etc/ssh/sshd_config.d/10-lab.conf <<'EOF'
   # LFCS lab: keep port 22 (Multipass uses it) and add 2222
   Port 22
   Port 2222
   # Only members of these groups may log in; ubuntu is the ubuntu user's own group
   AllowGroups sshusers ubuntu
   EOF
   ```

   `Port` lines add up, and once any `Port` line exists the default port 22 is no longer implied. That is why `Port 22` is written out. `AllowGroups` matches a user's primary group and supplementary groups, so `ubuntu` matches twice here, which does no harm.

## Test the configuration and restart SSH

1. Check the syntax and the settings sshd will really use:

   ```bash
   sshd -t
   sshd -T | grep -Ei '^(port|allowgroups)'
   ```

   `sshd -t` prints nothing when the file is valid. `sshd -T` prints `port 22`, `port 2222` and `allowgroups sshusers` and `allowgroups ubuntu` (one line each). If `sshd -t` prints an error, fix the file before going on.

2. Find out whether SSH uses socket activation on this release:

   ```bash
   systemctl is-enabled ssh.socket
   ```

3. Apply the change:
   - If it printed `enabled`, systemd holds the listening ports, so rebuild the socket from the new settings:

     ```bash
     systemctl daemon-reload
     systemctl restart ssh.socket
     ```

   - If it printed `disabled` or the unit does not exist, restart the service: `systemctl restart ssh`.

   On a RHEL-family server the service is `sshd`, and a new port also needs `semanage port -a -t ssh_port_t -p tcp 2222` and `firewall-cmd --permanent --add-port=2222/tcp` followed by `firewall-cmd --reload`. node2 has no active firewall yet, so nothing else is needed here.

4. Check both ports:

   ```bash
   ss -tlnp | grep -E ':(22|2222)\b'
   ```

   You see LISTEN lines for `0.0.0.0:22`, `0.0.0.0:2222` and their `[::]` versions. With socket activation the process column shows `systemd`, and `sshd` as well once a connection has been made.

5. Leave this root shell open, and from your computer check that Multipass still gets in:

   ```bash
   multipass exec node2 -- hostname
   ```

   It prints `node2` (or `node2.lab.example` if you set the full name in an earlier lab).

## Add a client Host block on node1

1. Open a shell on node1 as `ubuntu` (not root: the key from the first lab belongs to `ubuntu`):

   ```bash
   multipass shell node1
   ```

2. Add the block to your client config and protect the file:

   ```bash
   cat >> ~/.ssh/config <<'EOF'
   Host lab2
       HostName node2
       Port 2222
       User ubuntu
   EOF
   chmod 600 ~/.ssh/config
   ```

   If your key from the first lab is not one of the default names (such as `~/.ssh/id_ed25519`), add a line `IdentityFile ~/.ssh/YOUR_KEY` to the block.

3. Connect through the new port:

   ```bash
   ssh lab2 hostname
   ```

   The first time, ssh asks you to confirm the host key for `[node2]:2222`, because known hosts are stored per host and port. Type `yes`. It then prints node2's host name.

## Prove that the group limit works (optional)

1. On node2, as root, create a user who is not in `sshusers`, and give node1's key to it:

   ```bash
   useradd -m -s /bin/bash tester
   install -d -m 700 -o tester -g tester /home/tester/.ssh
   install -m 600 -o tester -g tester /home/ubuntu/.ssh/authorized_keys /home/tester/.ssh/authorized_keys
   ```

2. From node1, try to log in as `tester`:

   ```bash
   ssh -o BatchMode=yes tester@node2 true
   ```

   It fails with `Permission denied (publickey)`, even though the key is right.

3. On node2, read the reason in the journal:

   ```bash
   journalctl -u ssh --since "-5min" | grep -i "not allowed"
   ```

   You see a line like `User tester from 192.168.64.4 not allowed because none of user's groups are listed in AllowGroups`.

4. Remove the test user: `userdel -r tester`.

**Check your work**

- On node1, `ssh lab2 hostname` prints node2's host name.
- On node2, `ss -tlnp | grep 2222` shows a LISTEN line on port 2222 (process `systemd` and `sshd` with socket activation, `sshd` without it).
- `ssh node2 hostname` from node1 and `multipass shell node2` still work on port 22.

**Clean up**

Keep the drop-in and the `Host lab2` block: port 22 still works, which the next labs use, and the nftables lab keeps both ports open. If you prefer to remove it, run on node2 as root:

```bash
rm /etc/ssh/sshd_config.d/10-lab.conf
sshd -t
systemctl daemon-reload
systemctl restart ssh.socket      # or: systemctl restart ssh, if ssh.socket is not enabled
```

Then delete the `Host lab2` block from `~/.ssh/config` on node1. Type `exit` to leave each shell.
