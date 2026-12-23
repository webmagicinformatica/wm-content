# OpenSSH in depth: sshd_config options, client config, jump hosts and tunnels

An exam task reads: "On node2, SSH must also listen on port 2222, and only members of group `sshusers` may log in. From node1, the command `ssh lab2` must reach it." That is three jobs in one: a server setting, a policy on who may log in, and a client shortcut. Each has a file, a test and a way to verify it.

## Server settings: sshd_config and drop-ins

The SSH server, `sshd`, reads `/etc/ssh/sshd_config`. On current Ubuntu and RHEL-family systems that file starts with:

```text
Include /etc/ssh/sshd_config.d/*.conf
```

So the cleanest change is your own **drop-in** file, for example `/etc/ssh/sshd_config.d/10-lab.conf`. Two rules decide what happens:

- Drop-ins are read in name order, before the rest of the main file, because the `Include` line sits at the top.
- For most keywords, **the first value sshd reads wins**. A setting in `10-lab.conf` beats the same keyword in `50-cloud-init.conf` and in the main file. That is why drop-ins use a low number when they must win.

A few keywords add up instead of replacing each other. `Port` and `ListenAddress` can appear several times, and sshd listens on all of them. Once you write any `Port` line, the default port 22 is no longer implied, so write `Port 22` as well if you want to keep it.

Always test before you restart:

```bash
sudo sshd -t                     # silent when the syntax is fine
sudo sshd -T | grep -Ei '^(port|allowgroups)'   # the settings sshd will really use
```

How you apply the change depends on the system:

| System | Apply most changes | After changing Port or ListenAddress |
|---|---|---|
| RHEL family | `systemctl restart sshd` | the same |
| Ubuntu with `ssh.socket` enabled | `systemctl restart ssh` | `systemctl daemon-reload`, then `systemctl restart ssh.socket` |
| Ubuntu without socket activation | `systemctl restart ssh` | the same |

Check which case you have with `systemctl is-enabled ssh.socket`. With socket activation, systemd opens the listening port itself, so a new port only appears after the socket unit is rebuilt.

## Server options worth knowing

| Option | What it does |
|---|---|
| `Port 2222` | Listen on this port (repeat for more ports) |
| `ListenAddress 10.99.0.2` | Listen only on this address |
| `PermitRootLogin no` | No root logins; `prohibit-password` allows root with keys only |
| `PasswordAuthentication no` | Keys only |
| `AllowUsers alice ubuntu` | Only these users may log in |
| `AllowGroups sshusers` | Only members of these groups may log in |

If you set both `AllowUsers` and `AllowGroups`, a user must match both lists. A refused user still sees a normal "Permission denied", and the reason ("not allowed because none of user's groups are listed in AllowGroups") goes to the server's log, so read it with `journalctl -u ssh` on Ubuntu or `journalctl -u sshd` on RHEL.

A **Match block** changes settings for some connections only:

```text
Match Address 10.99.0.0/24
    PasswordAuthentication yes
```

Every line after `Match` belongs to it until the next `Match` line or the end of the file, so put Match blocks last.

## A new port also needs SELinux and the firewall

On a RHEL-family system with SELinux enforcing, sshd is only allowed to bind ports labelled `ssh_port_t`. Label the new port, then open it in firewalld:

```bash
sudo semanage port -a -t ssh_port_t -p tcp 2222
sudo firewall-cmd --permanent --add-port=2222/tcp
sudo firewall-cmd --reload
```

Without the label, sshd fails to start on that port and the journal shows a permission error. On Ubuntu, open the port in ufw or nftables if a firewall is active.

## Client side: ~/.ssh/config

The client reads `~/.ssh/config` first, then `/etc/ssh/ssh_config`, which includes `/etc/ssh/ssh_config.d/*.conf`. Here too the first value wins, so put specific `Host` blocks first and a general `Host *` block last.

```text
Host lab2
    HostName node2
    Port 2222
    User ubuntu
    IdentityFile ~/.ssh/id_ed25519
```

Now `ssh lab2` means "connect to node2 on port 2222 as ubuntu with this key". Keep the file at mode 600; ssh refuses a config file that other users can write to.

## Jump hosts and tunnels

**ProxyJump** reaches a host through another one, which is common when only a bastion host is reachable:

```bash
ssh -J ubuntu@node1 ubuntu@10.99.0.2
```

In a config file the same is `ProxyJump node1` inside the target's `Host` block.

**Port forwarding** carries another TCP connection inside SSH:

- `ssh -L 8080:localhost:80 node2` opens port 8080 on your machine. Connections to it come out on node2 and go to `localhost:80`, which means node2 itself.
- `ssh -R 9000:localhost:3000 node2` opens port 9000 on node2 (on its loopback address by default). Connections to it come back through the tunnel to port 3000 on your machine.
- Add `-N` when you only want the tunnel and no remote command.

## Permissions that break key login

With the default `StrictModes yes`, sshd ignores your keys when the files around them are too open:

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
```

Your home directory must not be writable by the group or others either. On the client, a private key readable by others is refused with "UNPROTECTED PRIVATE KEY FILE". When a key login suddenly asks for a password, check these modes first and read the server's journal.

## Worked example

The task from the start, on node2:

```bash
sudo groupadd sshusers
sudo usermod -aG sshusers ubuntu
printf 'Port 22\nPort 2222\nAllowGroups sshusers\n' | sudo tee /etc/ssh/sshd_config.d/10-lab.conf
sudo sshd -t
sudo systemctl daemon-reload
sudo systemctl restart ssh.socket      # Ubuntu with socket activation
ss -tln | grep -E ':(22|2222)\b'
```

Then add the `Host lab2` block on node1 and run `ssh lab2 hostname`. Keep your current session open until a new login works.

## Try it

1. On a test server, open two SSH sessions. You will make changes in one and test in the other.
2. Create `/etc/ssh/sshd_config.d/10-lab.conf` with `Port 22` and `Port 2222`.
3. Run `sudo sshd -t`, apply the change for your system, and check with `ss -tln`.
4. On your client, add a `Host` block for port 2222 and connect with its short name.
5. Clean up: delete the drop-in, apply again, and remove the `Host` block.

## Exam tips

- Write the change as a drop-in with a low number, run `sshd -t`, and confirm with `sshd -T` before restarting.
- Keep `Port 22` when you add a port: losing SSH on the task host can cost you the task.
- On Ubuntu with `ssh.socket`, a port change needs `daemon-reload` and a socket restart; on RHEL, add the SELinux port label and the firewall rule.
- Prove the result the way a grader would: `ss -tln`, a real login, and `sshd -T`.
- The syntax is in `man 5 sshd_config` and `man 5 ssh_config`.

## Key terms

- **Drop-in**: a small file in a `.d` folder that adds to or overrides a main configuration file.
- **Socket activation**: systemd listens on the port and starts the service when a connection arrives.
- **ProxyJump**: connecting to a host through an intermediate SSH host.
- **Local forward (-L)**: a port on your machine that leads to a destination reached from the server.
- **Remote forward (-R)**: a port on the server that leads back to a destination reached from your machine.
