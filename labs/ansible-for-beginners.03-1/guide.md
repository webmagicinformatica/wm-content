# Lab: Ad hoc commands across the fleet

**Goal:** use ad hoc commands to ask questions of every server at once and to make real changes: install a package, create a user, write a file, set permissions and edit a configuration line, first previewing with check mode and diff. You will also see why `command` and `shell` behave differently, and how `creates` makes a command idempotent.

**Where and cost:** your `ansible-lab` Codespace with the fleet running. No cloud account, no cost beyond the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible all -m ansible.builtin.ping
  ```

  All three hosts answer `pong`.
- If you built the fleet before the Rocky Linux Dockerfile included `procps-ng`, add it to the `dnf -y install` line in `fleet/Dockerfile.rocky` and run `cd fleet && docker compose up -d --build && cd ..`, so the `uptime` command exists on db1.

## 1. Read module documentation

1. Open the documentation for the package module:

   ```bash
   ansible-doc ansible.builtin.package
   ```

   Find `name` and `state` under OPTIONS (required options are marked with `=`), scroll to ATTRIBUTES to see that check mode is supported, and look at EXAMPLES. Press `q` to leave.
2. Get short snippets for three more modules:

   ```bash
   ansible-doc -s ansible.builtin.service
   ansible-doc -s ansible.builtin.user
   ansible-doc -s ansible.builtin.copy
   ```

   Each prints a task skeleton listing every option with a one-line description.

## 2. Ask questions of every server

3. Check the load and the free disk space on every node:

   ```bash
   ansible all -a 'uptime'
   ansible all -a 'df -h /'
   ```

   No `-m` means the `ansible.builtin.command` module. Each host prints its own output under a header like `web1 | CHANGED | rc=0 >>`. Command always reports CHANGED because Ansible can't know whether a command changed anything.
4. Compare facts across the fleet with the setup module and a filter:

   ```bash
   ansible all -m ansible.builtin.setup -a 'filter=ansible_distribution,ansible_distribution_version,ansible_kernel'
   ```

   web1 and web2 report `Ubuntu` and `24.04`, db1 reports `Rocky` and `10.x`, and all three report the same kernel: containers share the Codespace's kernel.
5. Run with one fork, then watch the order:

   ```bash
   ansible all -a 'uptime' -f 1
   ```

   With one fork Ansible works on one host at a time, so the answers arrive one by one in inventory order. With the default from `ansible.cfg` (10) they arrive in whatever order the hosts finish.

## 3. Change something, twice

6. Try to install a package without privilege escalation:

   ```bash
   ansible all -m ansible.builtin.package -a 'name=tree state=present'
   ```

   Every host fails. Read the messages: on the Ubuntu nodes apt can't open its lock file (`Permission denied`), and on db1 dnf can't write its history database (`readonly database`). Installing packages needs root, and you didn't ask for it.
7. Add `-b` (become, using sudo):

   ```bash
   ansible all -b -m ansible.builtin.package -a 'name=tree state=present'
   ```

   Each host reports `CHANGED`. The package module used apt on the Ubuntu nodes and dnf on db1.
8. Run exactly the same command again:

   ```bash
   ansible all -b -m ansible.builtin.package -a 'name=tree state=present'
   ```

   Each host reports `SUCCESS` with `"changed": false`: the module checked first and found nothing to do.

## 4. Users, files and permissions

9. Create a `deploy` user everywhere:

   ```bash
   ansible all -b -m ansible.builtin.user -a 'name=deploy shell=/bin/bash state=present'
   ```

   The JSON result includes return values such as `"home": "/home/deploy"` and the new `uid`.
10. Write a message of the day with inline content:

    ```bash
    ansible all -b -m ansible.builtin.copy -a 'content="Managed by Ansible. Ask the platform team before editing.\n" dest=/etc/motd'
    ```

11. Create an application folder owned by `deploy`:

    ```bash
    ansible all -b -m ansible.builtin.file -a 'path=/opt/app state=directory owner=deploy group=deploy mode=0750'
    ```

    The result shows `"mode": "0750"` and `"owner": "deploy"`. Run steps 10 and 11 again: both report `SUCCESS`.

## 5. Preview a change with check mode and diff

12. Preview a hardening change to the SSH server configuration without making it:

    ```bash
    ansible all -b -m ansible.builtin.lineinfile \
      -a "path=/etc/ssh/sshd_config regexp='^#?PasswordAuthentication' line='PasswordAuthentication no' validate='/usr/sbin/sshd -t -f %s'" \
      --check --diff
    ```

    Each host shows a diff: the line `-#PasswordAuthentication yes` would become `+PasswordAuthentication no`, and the result says `"changed": true`, but nothing was written. `regexp` finds the existing line, commented out or not; `validate` makes the SSH daemon test the new file before it replaces the real one.
13. Run it for real by repeating the command without `--check --diff`, then once more. The first run reports `CHANGED`, the second `SUCCESS`. (The SSH daemon reads the change the next time it restarts; the lab user logs in with a key, so it is unaffected.)

## 6. command, shell and creates

14. Try a pipe with the command module:

    ```bash
    ansible web1 -a 'grep ansible /etc/passwd | wc -l'
    ```

    It fails: `command` doesn't use a shell, so `|` and `wc` were passed to grep as file names, and grep complains it can't find them.
15. Run the same line with the shell module:

    ```bash
    ansible web1 -m ansible.builtin.shell -a 'grep ansible /etc/passwd | wc -l'
    ```

    It prints `1`. Use `shell` only when you need pipes, redirects or variables.
16. Make a shell command run only once with `creates`:

    ```bash
    ansible web -b -m ansible.builtin.shell -a 'date > /opt/app/installed.txt creates=/opt/app/installed.txt'
    ansible web -b -m ansible.builtin.shell -a 'date > /opt/app/installed.txt creates=/opt/app/installed.txt'
    ```

    The first run reports `CHANGED`. The second reports `SUCCESS` with `skipped, since /opt/app/installed.txt exists`: the command didn't run.

## Check your work

- A second run of every state-changing command (package, user, copy, file, lineinfile) reports `SUCCESS` with `"changed": false`.
- `ansible all -a 'id deploy'` prints a uid for `deploy` on all three nodes.
- `--check --diff` showed the `PasswordAuthentication` line change before it was made, and `ansible all -b -a 'grep ^PasswordAuthentication /etc/ssh/sshd_config'` now prints `PasswordAuthentication no` everywhere.

## Clean up

Remove the test package and file; keep the `deploy` user, `/opt/app` and the SSH setting, which later labs build on:

```bash
ansible all -b -m ansible.builtin.package -a 'name=tree state=absent'
ansible web -b -m ansible.builtin.file -a 'path=/opt/app/installed.txt state=absent'
```

Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
