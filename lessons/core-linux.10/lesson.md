# SSH: keys, config and secure access

You log in to a server many times a day. Typing a password each time is slow, and a server that accepts passwords is a target: automated bots try common passwords against every internet-facing SSH server, all day. SSH keys fix both problems. Once a key is set up, `ssh web` logs you in at once, and you can turn password login off completely.

## How SSH works

SSH (Secure Shell) gives you an encrypted terminal on another machine. The **client** is the `ssh` command on your computer. The **server** is a program called `sshd`, which listens on TCP port 22.

When you connect, two things are proved:

1. **The server proves who it is** with its **host key**. On your first connection, the client cannot know that key yet, so it asks you:

   ```text
   The authenticity of host '203.0.113.10 (203.0.113.10)' can't be established.
   ED25519 key fingerprint is SHA256:mpyCHIYWvwE7zB2vYJjmdVCB+XHfh8f1YNVozcQ4/eQ.
   Are you sure you want to continue connecting (yes/no/[fingerprint])?
   ```

   If you type `yes`, the client saves the key in `~/.ssh/known_hosts` and checks it on every later visit. If the key ever changes, you see a large `REMOTE HOST IDENTIFICATION HAS CHANGED` warning. Stop and find out why: the server may have been rebuilt, or someone may be in the middle. If you know it was rebuilt, remove the old entry with `ssh-keygen -R 203.0.113.10` and connect again.
2. **You prove who you are**, with a password or, better, with a key.

## Key pairs

A key pair is two files that belong together:

- The **private key** stays on your computer and is never shared or copied to a server.
- The **public key** (the `.pub` file) can be given to any server you want to log in to.

Think of the public key as a lock you fit on the server's door. You can fit the same lock on many doors, and only your private key opens it.

Create a pair with `ssh-keygen`. The `ed25519` type is short, fast and the usual choice today:

```bash
ssh-keygen -t ed25519 -C "asha@laptop"
```

`-C` adds a comment so you can recognise the key later. Press Enter to accept the default file, `~/.ssh/id_ed25519`, or give another name with `-f`. Then choose a **passphrase**, which encrypts the private key on disk, so a stolen copy of the file is useless on its own. `ssh-add` loads the key into **ssh-agent**, a helper program that remembers it so you type the passphrase once per session, not at every login.

## Putting the public key on the server

The server keeps the public keys allowed to log in to an account in that account's `~/.ssh/authorized_keys` file, one key per line.

The easy way is `ssh-copy-id`, which logs in once (usually with a password) and appends your key:

```bash
ssh-copy-id -i ~/.ssh/id_ed25519.pub asha@203.0.113.10
```

If `ssh-copy-id` is not available (Windows does not include it), add the key by hand. Copy the single line from your `.pub` file, then on the server:

```bash
mkdir -p ~/.ssh
echo 'ssh-ed25519 AAAAC3Nza...rest-of-key asha@laptop' >> ~/.ssh/authorized_keys
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
```

Use `>>` to append. A single `>` would replace the file and remove every other key in it.

**Permissions matter.** `sshd` refuses to use `authorized_keys` if other users could change it or its folder. You then get `Permission denied (publickey)`, and the server log says `bad ownership or modes`. Keep `~/.ssh` at `700` (only you) and `authorized_keys` at `600`. Your private key must be `600` too; if it is readable by others, the client prints `UNPROTECTED PRIVATE KEY FILE` and will not use it.

## The client config file

Typing `ssh -i ~/.ssh/id_ed25519 asha@203.0.113.10` every time is tedious. `~/.ssh/config` lets you give a server a short name:

```text
Host web
    HostName 203.0.113.10
    User asha
    IdentityFile ~/.ssh/id_ed25519
```

- `Host` is the short name you will type.
- `HostName` is the real address or DNS name.
- `User` is the account on the server.
- `IdentityFile` is the private key to use.

Now `ssh web` is enough. `scp`, `rsync` and Git over SSH read the same file, so `scp notes.txt web:` works too. Add `Port 2222` if the server listens on another port.

## Turning off password login

Once your key works, stop the server from accepting passwords. Do it in this order so you cannot lock yourself out:

1. Log in with your key and **keep that session open** until the end.
2. Create a settings file in the server's drop-in folder (one `sudo` line, using `tee` to write as root):

   ```bash
   printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\n' | sudo tee /etc/ssh/sshd_config.d/01-no-passwords.conf
   ```

   `sshd` uses the **first** value it finds for each setting, and it reads these files in name order, so a name starting `01-` wins over later files.
3. Check the syntax with `sudo sshd -t` (no output means no errors) and the value in force with `sudo sshd -T | grep -i passwordauthentication`, which should print `passwordauthentication no`.
4. Restart the service: `sudo systemctl restart ssh` on Debian and Ubuntu, `sudo systemctl restart sshd` on the RHEL family. Open sessions stay connected.
5. From a **new** terminal, test both sides. `ssh web` should still log you in, and `ssh -o PubkeyAuthentication=no web` should now fail with `Permission denied (publickey)`.

Only close the first session when both tests pass.

## Worked example

Asha sets up key login to a new server at `203.0.113.10`, where she can still log in as `asha` with a password:

```bash
ssh-keygen -t ed25519 -C "asha@laptop"
ssh-copy-id -i ~/.ssh/id_ed25519.pub asha@203.0.113.10
ssh asha@203.0.113.10
```

The first command creates the pair. The second asks her to accept the host key and enter her password one last time, then appends the key. The third logs in without a password prompt (or asks only for the key's passphrase). She adds a `Host web` block to `~/.ssh/config`, turns off password login with the steps above, and confirms from a new terminal that `ssh web` works and a password-only attempt is refused.

## Try it

You need a Linux server or virtual machine that you can already log in to.

1. Make a practice key: `ssh-keygen -t ed25519 -f ~/.ssh/practice_ed25519 -C "practice"`.
2. Install it with `ssh-copy-id -i ~/.ssh/practice_ed25519.pub <user>@<server>`, or add the `.pub` line to `~/.ssh/authorized_keys` on the server by hand.
3. Log in with it: `ssh -i ~/.ssh/practice_ed25519 <user>@<server>`. On the server, run `ls -ld ~/.ssh` and `ls -l ~/.ssh/authorized_keys` and check the `700` and `600` permissions.
4. Add a `Host practice` block to `~/.ssh/config` with `HostName`, `User` and `IdentityFile`, then run `ssh practice hostname`.
5. Clean up: remove the `practice` line from the server's `authorized_keys`, delete the `Host practice` block, and run `rm ~/.ssh/practice_ed25519 ~/.ssh/practice_ed25519.pub`.

## Common mistakes

- Copying the private key to the server instead of the `.pub` file.
- Using `>` instead of `>>` and wiping the other keys in `authorized_keys`.
- Leaving `~/.ssh` or `authorized_keys` writable by others, so `sshd` ignores the key.
- Closing your only session before testing a new login after an `sshd` change.
- Typing `yes` to a changed host key warning without finding out why it changed.

## Key terms

- **sshd**: the SSH server program.
- **Host key**: the key a server uses to prove its identity; clients remember it in `known_hosts`.
- **Private key / public key**: the secret half you keep, and the half you give to servers.
- **authorized_keys**: the file listing the public keys allowed to log in to an account.
- **Passphrase**: a password that protects a private key file.
- **ssh-agent**: a helper that holds unlocked keys for your session.
