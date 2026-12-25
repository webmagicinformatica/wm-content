# Roles: structure, defaults vs vars and using roles

Once a playbook configures something well, such as nginx or a set of user accounts, you'll want to reuse it: in another playbook, another project, or another team. A **role** packages one piece of automation in a standard folder structure. Like a flat-pack kit, every piece sits in a known compartment, so anyone can pick it up and build the same thing.

## The layout

```text
roles/
  nginx/
    tasks/main.yml        # the role's tasks (required)
    handlers/main.yml     # handlers the tasks notify
    templates/            # .j2 files used by the template module
    files/                # plain files used by copy
    defaults/main.yml     # variables users are expected to change
    vars/main.yml         # internal variables
    meta/main.yml         # author, platforms, dependencies
    meta/argument_specs.yml  # the role's documented options
    README.md
```

Only the folders you use need to exist. Ansible loads each `main.yml` automatically: you never write a path to the role's tasks or handlers. Inside the role, `template` finds files in the role's `templates/` and `copy` in its `files/`, so `src: nginx.conf.j2` is enough.

## defaults versus vars

This is the distinction that matters most.

- **`defaults/main.yml`** holds values a user should be able to change: a port, a list of packages, whether a feature is on. Role defaults have the **lowest** precedence of all variables, so inventory, play vars and extra vars all override them.
- **`vars/main.yml`** holds values the role needs internally and users shouldn't change: a config file path, a mapping of package names per OS family. Role vars have **high** precedence, above inventory and play vars.

If you put a user-facing setting in `vars/`, people will find their `group_vars` mysteriously ignored. When in doubt, use defaults.

A role's variables aren't private. Once a role has run, its defaults and vars are visible to later tasks in the play, which is another reason to prefix every name with the role's name. Two roles that both define `port` will quietly overwrite each other; `nginx_port` and `app_port` never clash.

## Creating a skeleton

```bash
ansible-galaxy role init roles/nginx
```

This creates the standard folders with empty `main.yml` files, a `README.md` and a `tests/` folder. `ansible-creator add resource role` does the same inside a collection project. Delete what you don't need.

## Three ways to use a role

```yaml
# 1. At play level: the classic form
- hosts: web
  become: true
  roles:
    - common
    - role: nginx
      vars:
        nginx_port: 8080

# 2. As a static task
tasks:
  - name: Set up nginx
    ansible.builtin.import_role:
      name: nginx

# 3. As a dynamic task
tasks:
  - name: Set up monitoring when asked
    ansible.builtin.include_role:
      name: monitoring
    when: enable_monitoring | bool
```

Roles listed under `roles:` run **before** the play's `tasks:`. Use `pre_tasks:` for work that must happen first (such as refreshing a package cache or taking a server out of a load balancer) and `post_tasks:` for work afterwards (such as a smoke test). `import_role` and `include_role` let you place a role in the middle of a task list, with the same static and dynamic differences as `import_tasks` and `include_tasks`.

Variables can be passed to a role in each form: `vars:` under the role entry, `vars:` on an `import_role` or `include_role` task, or as play and inventory variables the role reads. Values passed with the role entry apply to that role, which makes the play read like a configuration summary. A role listed twice in the same play with the same variables runs only once, unless `allow_duplicates: true` is set in its `meta/main.yml`.

## Where Ansible finds roles

1. A `roles/` folder next to the playbook.
2. Folders in `roles_path` (`[defaults] roles_path` in `ansible.cfg`; by default `~/.ansible/roles`, `/usr/share/ansible/roles` and `/etc/ansible/roles`).
3. Inside collections, referenced by full name: `community.mongodb.mongodb_install`.

## What makes a role good

- It does **one thing**: nginx, not "the web server, the firewall and the monitoring agent".
- It has **sensible defaults**, so it works with no variables set, and every setting is prefixed with the role name (`nginx_port`).
- It has a **README** or argument specs explaining its options.
- It's **idempotent**: a second run reports `changed=0`.
- It doesn't depend on variables from your inventory with unprefixed names.

A role also shouldn't reach out to things it doesn't own, such as rewriting another service's configuration or assuming a particular inventory group exists. Pass what it needs as variables. Then the same role works in your lab, in staging and in production, and in other people's projects too.

## Try it

1. Run `ansible-galaxy role init roles/motd`.
2. Move a task that writes `/etc/motd` into `roles/motd/tasks/main.yml`, and its message into `defaults/main.yml` as `motd_message`.
3. Use the role from a play with `roles: [motd]`, then override `motd_message` in `group_vars`.
4. Clean up: remove the role folder if you don't want to keep it.

## Common mistakes

- User settings in `vars/main.yml`, where they beat the inventory.
- Paths like `src: roles/nginx/templates/site.j2` inside a role; use just the file name.
- Roles that do several unrelated jobs.
- Expecting `roles:` to run after `tasks:`; it runs before them.

## Key terms

- **Role**: a standard folder structure that packages reusable automation.
- **Role defaults**: the lowest-precedence variables, meant to be overridden.
- **Role vars**: high-precedence internal variables.
