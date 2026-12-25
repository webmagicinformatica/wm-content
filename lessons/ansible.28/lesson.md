# Privilege escalation: become methods, users and safe sudo

Ansible connects as an ordinary user, then runs some tasks as root or another account. That is **privilege escalation**, and Ansible calls it **become**. It's like borrowing the site manager's keys for a job: you sign them out for the task, then hand them back.

## Turning it on

`become` is off by default. Set it where it belongs:

```yaml
- name: Configure the database server
  hosts: db
  become: true                      # every task in this play runs as root
  tasks:
    - name: Read the app's own settings as the app user
      ansible.builtin.command: cat /opt/app/settings.yml
      become_user: deploy           # this task runs as deploy instead
      changed_when: false
```

You can also set it on a block or a single task, with the inventory variable `ansible_become: true`, under `[privilege_escalation]` in `ansible.cfg` (`become = True`), or with `-b` on the command line. Like other settings, the most specific place wins: a task's `become: false` beats the play's `become: true`.

## become_user and become_method

- **become_user** chooses the target account. The default is `root`. Use another account when a tool expects to run as its owner, such as `postgres` for PostgreSQL commands or an application user for its own files.
- **become_method** chooses how. The default is `sudo`; `su`, `doas`, `pbrun`, `runas` (Windows) and others are plugins. List them with `ansible-doc -t become -l`.

## Passwords

If sudo asks for a password, give it with `--ask-become-pass` (`-K`), or set `ansible_become_password` from a Vault-encrypted file. Never put it in plain text in the inventory. Many automation setups instead allow the automation user to run sudo without a password, protected by key-only SSH.

Passwordless sudo for the automation user is a trade-off: it removes a password that would otherwise have to be stored somewhere, and it moves the protection to the SSH key. Guard that key carefully: store it as a pipeline secret or in an agent, never in the repository, and use a different key for each environment.


## Becoming an unprivileged user

Ansible copies each module to a temporary file and runs it. When you connect as `ansible` and become `deploy`, the file belongs to `ansible`, and `deploy` must be able to read it. Ansible handles this with POSIX **ACLs** (`setfacl`), so install the `acl` package on the managed hosts. Without it, you get `Failed to set permissions on the temporary files Ansible needs to create when becoming an unprivileged user`. Turning on **pipelining** (`pipelining = True` under `[ssh_connection]`) avoids the temporary file for most modules, and makes runs faster too.

Becoming root never has this problem, because root can read anything.

On a host without ACL tools, the error message itself shows what Ansible tried, for example `chmod: invalid mode: 'A+user:deploy:rx:allow'`, a macOS-style fallback that Linux doesn't understand. Installing `acl` with the `ansible.builtin.package` module, as root, fixes it for every later run. Ansible may also warn that it created the target user's `~/.ansible/tmp` folder with mode `0700`; that warning is harmless for a single target user.


## An automation user

A common, safe setup on each server:

```text
# /etc/sudoers.d/ansible  (always edit with visudo -f)
ansible ALL=(ALL) NOPASSWD: ALL
```

- A dedicated `ansible` account with **key-only** SSH: no password, a key per environment.
- `PermitRootLogin no` and `PasswordAuthentication no` in `sshd_config`.
- Sudo through a file in `/etc/sudoers.d/`, written with Ansible's `validate: visudo -cf %s` so a typo can't lock you out.

Restricting sudo to a list of commands sounds safer, but Ansible runs modules through Python, so a command list rarely works and can give a false sense of security. Limit **who** can use the key and **where** it works instead.

```yaml
- name: The automation user may use sudo
  ansible.builtin.copy:
    dest: /etc/sudoers.d/ansible
    content: "ansible ALL=(ALL) NOPASSWD: ALL\n"
    owner: root
    group: root
    mode: "0440"
    validate: visudo -cf %s
```

## Least privilege in sensitive environments

- Set `become: true` on the tasks that need it rather than the whole play, so reading files, checking services and calling APIs run as the ordinary user.
- Use `become_user` for application tasks instead of doing everything as root.
- Audit: sudo logs every command to the system log, so become leaves a trail.

## Try it

1. Run `ansible web -a 'whoami'`, then `ansible web -b -a 'whoami'`, then `ansible web -b --become-user deploy -a 'whoami'`.
2. Run `ansible-doc -t become -l` to see the methods.
3. Look at the sudo rule on a lab host with `ansible web -b -a 'ls /etc/sudoers.d'`.

## Common mistakes

- `become: true` on everything, including tasks that only read.
- Becoming an unprivileged user on hosts without the `acl` package.
- Writing sudoers files without `validate`.
- A become password in plain text in the inventory.

## Key terms

- **become**: run a task as another user, root by default.
- **become_user**: the account to become.
- **become_method**: how to become it, sudo by default.
