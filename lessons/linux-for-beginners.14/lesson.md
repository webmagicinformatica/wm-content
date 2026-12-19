# Firewalls on a Linux server: ufw and firewalld

A small web server needs exactly two doors open to the world: port 22 for SSH, so you can manage it, and port 80 (and 443 for HTTPS) for visitors. Everything else, such as a database or a test program you started and forgot, should be unreachable from outside. A **host firewall** makes that true even when a program listens on every address by mistake.

Think of the firewall as a security guard with a list of the doors visitors may use. Anyone who asks for a door that is not on the list is turned away.

## What a host firewall does

A host firewall runs on the server itself and checks every network packet against a list of rules. The usual starting point is:

- **Deny incoming** by default: nobody can start a connection to the server unless a rule allows it.
- **Allow outgoing** by default: the server can still reach DNS, package mirrors and other services.
- The firewall is **stateful**: it remembers connections, so replies to the server's own outgoing requests are let back in, and connections you allowed keep working.

Then you add one **allow** rule for each service the server really offers.

## ufw on Ubuntu

**ufw** (Uncomplicated Firewall) is Ubuntu's simple firewall tool. It is installed but **inactive** on a new server: `sudo ufw status` prints `Status: inactive`.

Packages can register **application profiles**, named sets of ports. `sudo ufw app list` shows them; on a server with SSH and nginx you see `OpenSSH`, `Nginx Full`, `Nginx HTTP` and `Nginx HTTPS`. `sudo ufw app info OpenSSH` shows that the profile means `22/tcp`.

The safe order is: **allow SSH first, then other services, then enable**.

```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw show added
sudo ufw enable
```

- Each `allow` prints `Rules updated` and `Rules updated (v6)`: ufw writes matching rules for IPv4 and IPv6.
- `sudo ufw show added` lists the rules you added, even while the firewall is off, so you can check that SSH is there before you switch it on.
- `sudo ufw enable` asks `Command may disrupt existing ssh connections. Proceed with operation (y|n)?` when you run it over SSH. Answer `y`. It then prints `Firewall is active and enabled on system startup`.

Check the result:

```text
$ sudo ufw status verbose
Status: active
Logging: on (low)
Default: deny (incoming), allow (outgoing), disabled (routed)
New profiles: skip

To                         Action      From
--                         ------      ----
22/tcp (OpenSSH)           ALLOW IN    Anywhere
80/tcp                     ALLOW IN    Anywhere
22/tcp (OpenSSH (v6))      ALLOW IN    Anywhere (v6)
80/tcp (v6)                ALLOW IN    Anywhere (v6)
```

The `Default:` line confirms deny incoming and allow outgoing. `routed` is about forwarding traffic for other machines, which a simple server does not do.

To remove a rule, either repeat it after `delete`, which removes the IPv4 and IPv6 versions together:

```bash
sudo ufw delete allow 80/tcp
```

or list the rules with numbers and delete one by its number:

```bash
sudo ufw status numbered
sudo ufw delete 2
```

ufw asks you to confirm a numbered delete. The numbers change after every delete, so run `status numbered` again before deleting another.

## firewalld on the RHEL family

Rocky Linux, AlmaLinux, Fedora and RHEL use **firewalld**, managed with `firewall-cmd`. It is usually running from the start.

firewalld groups rules into **zones**. A zone is a level of trust with its own list of allowed services, and each network interface belongs to one zone. On a server, the default zone is usually `public`, which allows SSH and a few other services.

```bash
sudo firewall-cmd --get-active-zones
sudo firewall-cmd --list-all
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --reload
```

The key idea is the difference between **runtime** and **permanent** rules:

- Without `--permanent`, a change takes effect immediately but is lost at the next reload or reboot.
- With `--permanent`, the change is saved but does **not** take effect until you run `sudo firewall-cmd --reload`.

So the usual pattern is `--permanent`, then `--reload`. Use `--add-port=8080/tcp` for a port with no service name, and `--remove-service=http` to take a rule away.

## Underneath and in front

Both ufw and firewalld are front ends. The real filtering is done by **netfilter** in the Linux kernel, configured through **nftables** on current systems. `sudo nft list ruleset` shows the full, low-level result. Use one front end per server; two tools writing rules at once is confusing at best.

On a cloud server there is usually another firewall **in front of** the machine: a cloud firewall, often called a security group, set in the provider's console. A connection must pass both. If ufw allows port 80 but the cloud firewall does not, visitors still cannot connect, and the reverse is also true.

## How not to lock yourself out

Most firewall accidents on servers are self-inflicted: you enable the firewall without an SSH rule and can no longer log in.

- Allow SSH **before** you enable the firewall, and check with `sudo ufw show added`.
- Keep your current session open. Because the firewall is stateful, that session may keep working even after a mistake, which can hide it.
- Test with a **new** SSH connection from another terminal before you close the old one.
- Know your way back in without SSH, such as the provider's web console.

## Worked example

You set up the firewall on a small Ubuntu web server over SSH:

```text
$ sudo ufw allow OpenSSH
Rules updated
Rules updated (v6)
$ sudo ufw allow 80/tcp
Rules updated
Rules updated (v6)
$ sudo ufw enable
Command may disrupt existing ssh connections. Proceed with operation (y|n)? y
Firewall is active and enabled on system startup
```

From a second terminal on your laptop you log in again, which proves SSH still works, and load the site, which proves port 80 is open. A test program listening on port 8000 is now unreachable from outside, because nothing allows 8000.

## Try it

You need an Ubuntu machine with ufw. These commands only read settings and change nothing.

1. Run `sudo ufw status verbose` and note whether the firewall is active.
2. Run `sudo ufw app list`, then `sudo ufw app info OpenSSH`.
3. Preview a rule without applying it: `sudo ufw --dry-run allow 80/tcp`. Find the line containing `--dport 80 -j ACCEPT`.
4. Look underneath: `sudo nft list ruleset | head -20`.

Nothing was created, so there is nothing to clean up.

## Common mistakes

- Running `ufw enable` before `ufw allow OpenSSH`.
- Using firewalld's `--permanent` and forgetting `--reload`, or the reverse, and losing the rule at the next reboot.
- Opening a port in the host firewall and forgetting the cloud firewall in front.
- Deleting several numbered ufw rules without listing them again in between.
- Trusting an old SSH session as proof that new connections still work.

## Key terms

- **Host firewall**: rules on the server itself that decide which packets may pass.
- **Default policy**: what happens to traffic no rule matches, such as deny incoming.
- **Stateful**: remembering connections, so replies and existing sessions are allowed.
- **Application profile**: a named set of ports in ufw, such as `OpenSSH`.
- **Zone**: in firewalld, a set of rules for the interfaces assigned to it.
- **Runtime and permanent**: firewalld's active rules and its saved rules.
