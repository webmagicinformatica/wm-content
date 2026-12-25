# Modules: the unit of work, FQCNs, idempotency and ansible-doc

Imagine you ask a colleague to make sure a user called `deploy` exists on a server. One colleague types `useradd deploy` every time, and the second time it fails with "user already exists". Another checks first, creates the user only if it's missing, and tells you whether anything changed. Ansible modules work like the second colleague.

## What a module is

A **module** is a small program that does one job on a managed node: install a package, copy a file, manage a user, start a service, call an API. Every task in a playbook and every ad hoc command runs exactly one module. Ansible copies the module to the host, runs it with the task's arguments, and reads the **JSON** it returns.

## Modules are declarative

You don't tell a module the steps; you describe the result you want:

```yaml
- name: The deploy user exists
  ansible.builtin.user:
    name: deploy
    shell: /bin/bash
    state: present
```

The module looks at the host first. If the user already exists with that shell, it reports `ok` and changes nothing. If not, it makes the change and reports `changed`. That built-in check is what makes playbooks **idempotent**: safe to run again and again. Most modules use `state` for the main decision: `present` or `absent`, `started` or `stopped`, `directory` or `file`.

## Fully qualified collection names

Modules live in **collections**, and each has a **fully qualified collection name (FQCN)**:

| FQCN | Collection |
|---|---|
| `ansible.builtin.user` | ansible.builtin (part of ansible-core) |
| `ansible.posix.authorized_key` | ansible.posix |
| `community.general.ufw` | community.general |
| `community.docker.docker_container` | community.docker |

Short names such as `user` still work for builtin modules, but two collections can contain modules with the same short name. Writing the FQCN is unambiguous, documents where the module comes from, and is what ansible-lint expects.

## Reading the documentation with ansible-doc

Every module ships with its documentation, readable offline:

```bash
ansible-doc -l                         # list all installed modules
ansible-doc -l ansible.builtin         # only one collection
ansible-doc ansible.builtin.user       # full documentation
ansible-doc -s ansible.builtin.user    # a short snippet to paste into a playbook
```

A module's page has these parts:

- **OPTIONS**: every argument, with its type, whether it is required (`= ` marks a required option) and its default.
- **ATTRIBUTES**: whether the module supports **check mode** (a dry run) and **diff** mode (showing changes), and on which platforms.
- **NOTES** and **SEE ALSO**: limits and related modules.
- **EXAMPLES**: real YAML you can copy and adapt.
- **RETURN VALUES**: the keys the module adds to its JSON result, such as `uid` and `home` for the user module.

Every result also has common keys: `changed`, `failed`, and often `msg`.

## Modules vs command, shell and raw

`ansible.builtin.command` and `ansible.builtin.shell` run any command you give them. They are flexible but not idempotent by themselves: Ansible can't know what the command did, so it reports `changed` every time. `ansible.builtin.raw` sends a command over SSH without needing Python, which is mainly useful to install Python on a fresh host.

Prefer a real module whenever one exists. Use commands only for things no module covers, and make them honest with `creates`, `removes` or `changed_when`.

## Modules and plugins

Modules run on the managed node. **Plugins** run on the control node and extend Ansible itself: connection plugins (ssh, docker), inventory plugins, lookup plugins (read files or secrets), filter plugins (transform data in templates) and callback plugins (format output). `ansible-doc -t lookup -l` lists lookup plugins, and the same works for other plugin types.

## Try it

1. Run `ansible-doc ansible.builtin.user` and find the `state` option and its default.
2. Scroll to ATTRIBUTES and check whether `check_mode` is supported.
3. Run `ansible-doc -s ansible.builtin.service` and look at the snippet.
4. Run `ansible-doc -t callback -l` to see a different plugin type.
5. Nothing to clean up: ansible-doc only reads.

## Common mistakes

- Using `shell: useradd ...` when `ansible.builtin.user` exists: it fails or reports changed on every run.
- Assuming every module supports check mode; read ATTRIBUTES.
- Copying examples with short names and old option names from old blog posts instead of `ansible-doc`.
- Forgetting that a module's documentation matches the installed version, which may differ from the website.

## Key terms

- **Module**: a program that does one job on a managed node and returns JSON.
- **FQCN**: `namespace.collection.module`.
- **Return values**: the keys a module adds to its result.
- **Plugin**: code that extends Ansible on the control node.
