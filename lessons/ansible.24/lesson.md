# Writing good roles: argument specs, dependencies and handlers

A role that only you use can get away with surprises. A role your team relies on needs to reject bad input with a clear message, explain its options, and be easy to read. This lesson covers the files that make that happen.

## Argument specs

`meta/argument_specs.yml` describes a role's options. Ansible checks the variables against it **before** the role's tasks run:

```yaml
---
argument_specs:
  main:
    short_description: Install and configure nginx to serve a simple site
    options:
      nginx_port:
        type: int
        default: 80
        description: Port nginx listens on.
      nginx_status_page:
        type: bool
        default: false
        description: Serve the stub_status page at /status.
      nginx_team:
        type: list
        elements: str
        default: []
        description: People listed on the home page.
      nginx_mode:
        type: str
        choices: [site, proxy]
        default: site
        description: Serve files or proxy to an app.
```

`main` is the **entry point**, matching `tasks/main.yml`. Option fields include `type` (`str`, `int`, `bool`, `list`, `dict`, `path`), `required`, `default`, `choices`, `elements` for list items, and `description`.

Pass the wrong type and the run stops at a task called `Validating arguments against arg spec 'main'`, with a clear message:

```text
argument 'nginx_port' is of type str and we were unable to convert to int: "'eighty'" cannot be converted to an int
```

Values that convert cleanly, such as the string `"8080"` for an `int`, are accepted. One subtlety: the `default` in an argument spec is documentation. The value the role actually uses still comes from `defaults/main.yml`, so keep the two in step.

A role can have more than one entry point. A file such as `tasks/upgrade.yml` becomes an entry point called `upgrade`, used with `include_role` and `tasks_from: upgrade`, and it can have its own section under `argument_specs` with its own options. Most roles only need `main`.

## Documentation for free

The same file documents the role:

```bash
ansible-doc -t role -r roles nginx
ansible-doc -t role -l -r roles
```

`-r roles` tells `ansible-doc` where to look; for roles in a collection, use the role's full name instead.

Write descriptions for the person using the role, not for yourself: say what the option changes and what happens if it's left alone. A spec with good descriptions removes most of the questions a README would otherwise have to answer, and it can never drift out of date with the validation, because it is the validation.

## Secret options

Mark an option that holds a secret with `no_log: true` in the argument spec. ansible-core 2.22 honours it during validation, so if the value is wrong, the error shows `$REDACTED$` instead of the secret. Tasks that use the value still need their own `no_log: true`.

## meta/main.yml and dependencies

`meta/main.yml` holds `galaxy_info` (author, description, license, minimum Ansible version, supported platforms) and `dependencies`:

```yaml
dependencies:
  - role: common
    vars:
      common_packages: [curl]
```

A dependency runs **before** the role that needs it, and only **once** per play even if several roles depend on it, unless the dependency sets `allow_duplicates: true` in its own `meta/main.yml` or is called with different variables. Use dependencies sparingly: hidden dependencies make a play harder to follow than listing both roles in `roles:`.

The platforms list in `galaxy_info` is documentation too: it tells people which operating systems you've tested. If the role really only works on some systems, also guard the tasks, for example with an `assert` at the start of `tasks/main.yml` that checks `ansible_facts['os_family']` and fails with a clear message.

## Names, files and handlers

- **Prefix every variable** with the role name: `nginx_port`, `nginx_team`. Role variables are visible to the rest of the play, and unprefixed names collide.
- **Templates and files** referenced without a path are found in the role's `templates/` and `files/` folders.
- **Handlers** live in `handlers/main.yml` and are notified by name from the role's tasks. Give them specific names, such as `Reload nginx`.
- **Keep `tasks/main.yml` short** by importing one file per concern:

```yaml
# roles/nginx/tasks/main.yml
- name: Install nginx
  ansible.builtin.import_tasks: install.yml
- name: Configure nginx
  ansible.builtin.import_tasks: configure.yml
- name: Run nginx
  ansible.builtin.import_tasks: service.yml
```

A reader sees the role's shape at a glance, and you can tag each import.

## A checklist for sharing a role

1. Sensible defaults: the role works with no variables set.
2. An argument spec with a description for every option.
3. Prefixed variable names and specific handler names.
4. A second run reports `changed=0`.
5. A README with one example play.

## Try it

1. Add `meta/argument_specs.yml` to a role with one `int` and one `bool` option.
2. Run the play with `-e` giving the `int` option a word, and read the error.
3. Run `ansible-doc -t role -r roles <role>` to see the generated documentation.
4. Clean up: nothing to remove; keep the spec.

## Common mistakes

- Changing a default in the argument spec and expecting the role to use it.
- Forgetting `elements` on a list option, so wrong item types slip through.
- Deep chains of dependencies nobody can follow.
- A single `tasks/main.yml` hundreds of lines long.

## Key terms

- **Argument spec**: a role's typed, documented options, checked before it runs.
- **Entry point**: a named task file of a role, such as `main`.
- **Role dependency**: a role listed in `meta/main.yml` that runs first.
