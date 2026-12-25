# Ad hoc commands: quick tasks, become and parallel runs

It's late on a Friday and someone asks: "Which of our servers still need a reboot after Tuesday's kernel update?" You don't need a playbook for that question. You need one command that asks every server at once. That is an **ad hoc command**.

## The form


The pattern works exactly as in a playbook, so everything you know about groups, unions and exclusions applies. Quote the arguments with single quotes so your shell passes them to Ansible unchanged, especially when they contain spaces, `$` signs or wildcards.
```bash
ansible <pattern> -m <module> -a '<arguments>'
```

- **pattern**: which hosts (`all`, `web`, `web1`, `'web:!web2'`).
- **-m**: the module, ideally by its FQCN. If you leave `-m` out, Ansible uses `ansible.builtin.command`.
- **-a**: the module's arguments, as `key=value` pairs or, for command, the command line itself.

```bash
ansible all -m ansible.builtin.ping
ansible web -a 'uptime'
ansible db -m ansible.builtin.setup -a 'filter=ansible_distribution*'
```

## Everyday ad hoc jobs

| Job | Command |
|---|---|
| Is everything reachable? | `ansible all -m ansible.builtin.ping` |
| How busy are the servers? | `ansible all -a 'uptime'` |
| Disk space | `ansible all -a 'df -h /'` |
| Restart a service | `ansible web -b -m ansible.builtin.service -a 'name=nginx state=restarted'` |
| Copy a file | `ansible web -b -m ansible.builtin.copy -a 'src=motd dest=/etc/motd'` |
| Install an urgent fix | `ansible all -b -m ansible.builtin.package -a 'name=openssl state=latest'` |

## Privilege escalation

Many jobs need root. Ad hoc commands use the same **become** system as playbooks:

- `-b` (`--become`): run the module with sudo (the default become method).
- `--become-user postgres`: become a user other than root.
- `-K` (`--ask-become-pass`): ask for the sudo password when the login user needs one.

Without `-b`, a package install fails with a permissions error, which is a useful safety net.

## Controlling the run


Start small when a command changes something. Run it against one host with `--limit`, read the result, then widen the pattern. With `--check` first, you can see which hosts would change before any of them does.
- `-f 20` (`--forks`): work on 20 hosts at once instead of the configured default.
- `-v` to `-vvvv`: more detail; `-vvv` shows the connection, `-vvvv` adds connection plugin debugging.
- `-i inventory.yml`: use a different inventory for this command.
- `--limit web1`: narrow the pattern further.
- `-C` (`--check`): ask modules what they *would* change, without changing anything.
- `--diff` (`-D`): show file differences for modules that support it.

The one-line output option `-o` is deprecated in ansible-core 2.22 (the oneline callback will be removed in 2.23), so don't build scripts on it.

## Idempotency still applies

Run a package install twice:

```bash
ansible web -b -m ansible.builtin.package -a 'name=htop state=present'
```

The first run reports `CHANGED` on each host; the second reports `SUCCESS` with `"changed": false`. Modules behave the same way whether they are called ad hoc or from a playbook. The command module is the exception: it reports `CHANGED` every time, because Ansible can't know what the command did.

## ansible-console

`ansible-console web` opens an interactive shell where each line runs a module against the selected hosts: type `ping`, `command uptime` or `cd db` to switch hosts. It's handy for exploring; nothing you type is saved as code.

## When to stop using ad hoc commands

Ad hoc commands are for questions and urgent one-off actions. Anything you will repeat, want reviewed, need to document or schedule belongs in a **playbook** in Git. A good rule: if you're about to run the same ad hoc command a second time, write it down as a task.

## Try it

1. Run `ansible all -a 'uptime'` and read the load averages.
2. Run `ansible all -m ansible.builtin.setup -a 'filter=ansible_kernel'` to compare kernels.
3. Run `ansible web -b -m ansible.builtin.package -a 'name=tree state=present' --check` and see the predicted change.
4. Run it without `--check`, then again, and compare `CHANGED` with `SUCCESS`.
5. Clean up: `ansible web -b -m ansible.builtin.package -a 'name=tree state=absent'`.

## Common mistakes

- Forgetting `-b` and reading the "permission denied" error as a broken module.
- Using `shell` features (pipes, `>`) with the default command module; use `-m ansible.builtin.shell` for those.
- Running `state=latest` across the whole fleet without testing on one host first: use `--limit`.
- Keeping important changes only in your shell history.

## Key terms

- **Ad hoc command**: one module run against a pattern from the command line.
- **become (-b)**: privilege escalation, sudo by default.
- **forks (-f)**: how many hosts are handled at once.
- **ansible-console**: an interactive shell for running modules.
