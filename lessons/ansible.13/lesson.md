# Idempotency in practice: changed_when, failed_when and safe commands

**Idempotent** means safe to repeat: running a task a second time leaves the system the same, and Ansible reports `ok` instead of `changed`. Most modules are idempotent because they compare the current state with the state you asked for. The `changed` count in the recap is only useful if every task tells the truth, so this lesson is about the tasks that don't, and how to fix them.

## Why command and shell always say changed

`ansible.builtin.command` and `ansible.builtin.shell` run whatever you give them. Ansible can't know whether `useradd`, `./install.sh` or `systemctl daemon-reload` changed anything, so it assumes they did, every time. A playbook full of these reports changes on every run and hides the change that matters.

There are three fixes, best first.

Prefer `command` over `shell` when you can. `command` runs the program directly, without a shell, so pipes, redirects and variables like `$HOME` aren't interpreted, which removes a whole class of quoting and injection bugs. Use `shell` only when you really need a pipe or a redirect.

## Fix 1: use a real module

Almost every common command has a module: `ansible.builtin.user` instead of `useradd`, `ansible.builtin.package` instead of `apt install`, `ansible.builtin.lineinfile` instead of `echo >>`, `ansible.builtin.systemd_service` with `daemon_reload: true` instead of `systemctl daemon-reload`. Modules check before they act and report honestly. Search the documentation before you reach for `command`.

Modules also give you check mode and diff mode for free, and their arguments are validated, so a typo fails loudly before anything runs. A shell one-liner gives you none of that. Keep `command` and `shell` for the few jobs no module covers, such as running a vendor's installer or an application's own migration tool, and always pair them with one of the next two fixes.

## Fix 2: creates and removes

When a command produces a file, tell Ansible:

```yaml
- name: The app is unpacked
  ansible.builtin.command:
    cmd: tar -xzf /tmp/app.tar.gz -C /opt/app
    creates: /opt/app/VERSION
```

If `/opt/app/VERSION` exists, the task is skipped and reports `ok`. `removes` is the opposite: run only if the file exists. Both also let check mode predict the task.

## Fix 3: changed_when with register

`register` saves a task's result in a variable. `changed_when` decides from that result whether anything changed.

```yaml
- name: Read the kernel version
  ansible.builtin.command: uname -r
  register: kernel
  changed_when: false        # read-only: never a change

- name: Show it
  ansible.builtin.debug:
    msg: "Kernel {{ kernel.stdout }}"

- name: Enable the site
  ansible.builtin.command: /usr/local/bin/enable-site demo
  register: enable
  changed_when: "'already enabled' not in enable.stdout"
```

A registered result has fields such as `rc` (the return code), `stdout`, `stderr`, `stdout_lines`, `changed` and `failed`. Read-only commands get `changed_when: false`. Commands that say what they did get a test on their output or return code.

## failed_when: define failure yourself

By default a non-zero return code fails the task. Some commands use return codes differently. `grep` returns 1 when it finds nothing, which isn't an error for a check:

```yaml
- name: Look for the old setting
  ansible.builtin.command: grep -q '^OldSetting' /etc/app.conf
  register: old
  changed_when: false
  failed_when: old.rc not in [0, 1]
```

Now only return code 2 or higher (a real error, such as a missing file) fails the task, and `old.rc == 0` tells later tasks whether the setting was found. `failed_when` also accepts a list of conditions, all of which must be true for a failure.

## state: latest drifts

`state: latest` upgrades a package whenever a newer version is published, so the same playbook does different things next month, and it reports `changed` at unpredictable times. For servers you care about, use `state: present`, pin a version (`name: nginx=1.24.*` on apt, `nginx-1.26.*` on dnf), and upgrade on purpose with a separate playbook.

## The two-run test

Run every playbook twice. The second run must show `changed=0`. If it doesn't, find the task that lied and fix it with one of the three fixes. Add this test to CI and you'll catch regressions early.

## Try it

1. Write a task that runs `uname -r` with `command`. Run the playbook twice and see `changed` both times.
2. Add `register` and `changed_when: false`, and print the result with `debug`.
3. Write a `grep -q` check with `failed_when: result.rc not in [0, 1]` and test it with a pattern that isn't in the file.
4. Clean up: remove the practice tasks from your playbook.

## Common mistakes

- Using `shell` with `echo >>` to add a line: it appends a duplicate on every run. Use `lineinfile`.
- `ignore_errors: true` to hide a failing command instead of `failed_when` that says what failure means.
- Forgetting `register`, then testing a variable that doesn't exist in `changed_when`.
- Using `state: latest` in production and wondering why a quiet run upgraded half the fleet.

## Key terms

- **Idempotent**: safe to repeat with the same result.
- **register**: saves a task's result in a variable.
- **changed_when / failed_when**: conditions that decide a task's changed and failed status.
