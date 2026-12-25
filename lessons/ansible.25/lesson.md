# Collections and Ansible Galaxy: install, pin and use content

ansible-core contains only the `ansible.builtin` modules. Everything else, from Docker and MariaDB to cloud providers and network switches, comes in **collections**. Learning to install them at known versions is what keeps a project working next month, like choosing which version of an app your phone runs instead of letting it update itself.

## What a collection is

A collection is a versioned package of modules, plugins, roles and playbooks under a **namespace.name**: `community.general`, `community.docker`, `ansible.posix`, `ansible.mariadb`. You refer to its content by **fully qualified collection name** (FQCN): `ansible.posix.authorized_key`, `community.general.ufw`, `ansible.mariadb.mariadb_db`.

The `ansible` package you install with pip bundles about a hundred popular collections on top of ansible-core. That's convenient for learning, but a project should still list the collections it uses, with versions, so every machine and pipeline runs the same code.

## Where collections come from

- **Ansible Galaxy** (galaxy.ansible.com) hosts community collections and roles, free for anyone.
- **Red Hat automation hub** hosts certified and validated content for Ansible Automation Platform subscribers.
- Organisations often run a **private hub** that mirrors approved content.

## Installing one collection

```bash
ansible-galaxy collection install community.general
ansible-galaxy collection install 'community.general:>=14.0.0,<15.0.0'
```

The quotes matter: `<` and `>` mean something to the shell. A range like this accepts bug-fix and feature releases within major version 14 but not 15, which may contain breaking changes. Collections follow semantic versioning: a new major version may remove things.

## requirements.yml

List everything a project needs in one file, usually `collections/requirements.yml`:

```yaml
---
collections:
  - name: community.general
    version: ">=14.0.0,<15.0.0"
  - name: ansible.posix
    version: ">=2.2.0,<3.0.0"
  - name: ansible.mariadb
    version: ">=6.0.0,<7.0.0"
```

```bash
ansible-galaxy install -r collections/requirements.yml
```

Roles from Galaxy go under a `roles:` key in the same file, each with a `name` and a `version`. `ansible-galaxy install -r` installs both the collections and the roles; `ansible-galaxy collection install -r` installs only the collections.

## Where they go

Collections install into the first folder in `collections_path`, by default `~/.ansible/collections`. A project can keep its own copies by setting, in its `ansible.cfg`:

```ini
[defaults]
collections_path = ./collections
```

A `collections/ansible_collections` folder next to a playbook is also searched automatically. If a collection is already installed somewhere Ansible looks, for example bundled with the `ansible` package, `ansible-galaxy` says "Nothing to do"; add `--force` to put a pinned copy in the project anyway, or `--upgrade` to move to the newest version allowed by the range.

## Seeing what you have

```bash
ansible-galaxy collection list
ansible-galaxy collection list -p collections
ansible-galaxy collection list community.general
ansible-doc -l community.general
ansible-doc ansible.posix.authorized_key
```

When the same collection is installed in several places, `ansible-galaxy collection list community.general` shows every copy; the one in the first matching path wins.

## Compatibility checks

Each collection declares which ansible-core versions it supports, in `meta/runtime.yml` as `requires_ansible`. Since ansible-core 2.21, `ansible-galaxy` takes this into account when choosing versions, skipping releases that don't support your ansible-core, so an install picks the newest version that will actually work. Galaxy's old v2 API was removed from the client in ansible-core 2.20; current Galaxy servers speak v3.

Collections also move. A module can be **redirected** to a new collection with a deprecation warning, which is how `community.mysql` handed its modules to `ansible.mysql`, and why MariaDB now has its own `ansible.mariadb` collection. When you see a redirect warning, change the FQCN in your playbook.

## Your own collection

```bash
ansible-creator init collection myorg.platform ./myorg/platform
ansible-galaxy collection build ./myorg/platform
```

`ansible-creator` scaffolds the layout: `galaxy.yml` (name, version, dependencies), `meta/runtime.yml`, `plugins/modules/`, `roles/`, `playbooks/`, `tests/`, `docs/`. `ansible-galaxy collection build` creates a `.tar.gz` you can publish to Galaxy or a private hub, or install directly.

## The collections keyword

Old playbooks may have a `collections:` keyword on a play, so they can use short module names. Don't: always write FQCNs. They make every task unambiguous, and `ansible-lint` expects them.

## Try it

1. Write `collections/requirements.yml` with one collection and a version range.
2. Set `collections_path = ./collections` and install with `--force`.
3. Run `ansible-galaxy collection list -p collections` and `ansible-doc` for one of its modules.
4. Clean up: keep the file; the installed folder can be recreated at any time.

## Common mistakes

- Unquoted version ranges on the command line, which the shell treats as redirects.
- No version pins, so a new major release breaks a playbook overnight.
- Short module names that depend on a `collections:` keyword.
- Committing the installed `ansible_collections` folder instead of `requirements.yml`.

## Key terms

- **Collection**: a versioned package of Ansible content under namespace.name.
- **FQCN**: fully qualified collection name, such as `ansible.posix.authorized_key`.
- **requirements.yml**: the list of collections and roles a project needs.
