# Essential modules: packages, services, files, users and commands

There are thousands of Ansible modules, but day-to-day server work uses about a dozen of them. Learn these well and you can describe most of what a Linux server needs.

## Packages

| Module | Use |
|---|---|
| `ansible.builtin.package` | install or remove packages with whatever manager the host uses (apt, dnf...) |
| `ansible.builtin.apt` | Debian and Ubuntu features: `update_cache`, `cache_valid_time`, `.deb` files |
| `ansible.builtin.dnf` | Fedora, RHEL, Rocky and Alma features: repos, groups, `security` updates |

```yaml
- name: nginx is installed
  ansible.builtin.package:
    name: nginx
    state: present
```

`state: present` installs if missing; `absent` removes; `latest` upgrades every run (not idempotent over time, so prefer pinned versions or `present`). Most package modules take a list in `name`, which is faster than a loop.

## Services


Not every container image or minimal server runs systemd. The generic service module picks the right backend for the host, which is why it's a good default; reach for systemd_service when you need a systemd-only feature, such as reloading unit files after you add one.
`ansible.builtin.service` works with any init system; `ansible.builtin.systemd_service` adds systemd features such as `daemon_reload` and `masked`.

```yaml
- name: nginx is running and starts at boot
  ansible.builtin.service:
    name: nginx
    state: started
    enabled: true
```

States are `started`, `stopped`, `restarted` and `reloaded`. Only `started` and `stopped` are idempotent; restarts usually belong in handlers.

## Files

| Module | Use |
|---|---|
| `ansible.builtin.copy` | put a file on the host, from a local `src` or inline `content` |
| `ansible.builtin.template` | render a Jinja2 template, then copy the result |
| `ansible.builtin.file` | directories, symlinks, permissions, ownership, `state: absent` to delete |
| `ansible.builtin.lineinfile` | make sure one line is present (or absent) in a file |
| `ansible.builtin.blockinfile` | manage a marked block of lines in a file |
| `ansible.builtin.fetch` | copy a file from the host back to the control node |

```yaml
- name: SSH refuses password logins
  ansible.builtin.lineinfile:
    path: /etc/ssh/sshd_config
    regexp: '^#?PasswordAuthentication'
    line: PasswordAuthentication no
    validate: /usr/sbin/sshd -t -f %s
```

`regexp` finds the line to replace; `validate` tests the new file before it replaces the real one. For anything more than a few lines, a template is easier to maintain than many `lineinfile` tasks.

## Users and access

- `ansible.builtin.user`: create, change or remove accounts (`name`, `groups`, `shell`, `state`).
- `ansible.builtin.group`: groups.
- `ansible.posix.authorized_key`: add an SSH public key to a user's `authorized_keys` (from the ansible.posix collection).

## Information and checks


These modules are often used together with `register`: check something first, then decide what to do. For example, `stat` a file, and only download a large archive when it isn't already there, or call `uri` after a deployment and fail the play if the site doesn't answer with status 200.
- `ansible.builtin.setup`: gather facts.
- `ansible.builtin.stat`: does a file exist, what are its size and checksum?
- `ansible.builtin.uri`: call a URL and check the status code, for example after a deployment.
- `ansible.builtin.get_url`: download a file; `ansible.builtin.unarchive`: unpack an archive.

## command, shell and raw

| Module | Runs | Use it when |
|---|---|---|
| `ansible.builtin.command` | a program, **without** a shell | no module does the job; no pipes or redirects needed |
| `ansible.builtin.shell` | a command through `/bin/sh` | you need pipes, `>`, `&&` or environment variables |
| `ansible.builtin.raw` | a command over SSH, **no Python** needed | bootstrapping Python on a fresh host |

`command` is safer because nothing is interpreted by a shell. All three report `changed` on every run, because Ansible can't know what the command did. Make them honest:

```yaml
- name: Initialise the app database once
  ansible.builtin.command:
    cmd: /opt/app/bin/init-db
    creates: /var/lib/app/.initialised
```

`creates` skips the task when that file already exists; `removes` runs it only when a file exists. For read-only commands, add `changed_when: false`.

## Try it

1. `ansible web -b -m ansible.builtin.package -a 'name=tree state=present'`
2. `ansible web -b -m ansible.builtin.copy -a 'content="Managed by Ansible\n" dest=/etc/motd'`
3. `ansible web -m ansible.builtin.stat -a 'path=/etc/motd'` and read `size`.
4. Run step 2 again: `SUCCESS`, not `CHANGED`.
5. Clean up: remove the package with `state=absent` and the file with `ansible.builtin.file` and `state=absent`.

## Common mistakes

- Using `shell` for jobs a module does (installing packages, creating users, editing files).
- `lineinfile` without `regexp`, which adds a second line instead of replacing the first.
- `state: restarted` in a normal task, so the service restarts on every run.
- Forgetting that `copy` with `content` needs a trailing newline if the file should end with one.

## Key terms

- **package / service / copy / file / template**: the core server modules.
- **lineinfile / blockinfile**: small, targeted edits to existing files.
- **creates / removes**: arguments that make command tasks idempotent.
