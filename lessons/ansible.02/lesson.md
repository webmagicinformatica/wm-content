# Ansible in 2026: ansible-core, the Ansible package, collections and the tools

Search for "install Ansible" and you will meet several names: `ansible`, `ansible-core`, collections, Galaxy, navigator, AWX, Automation Platform. They are different pieces of one system. Knowing which is which saves a lot of confusion.

## ansible-core: the engine

**ansible-core** is the engine. It contains:

- the command-line tools (`ansible`, `ansible-playbook`, `ansible-galaxy`, `ansible-vault`, `ansible-doc` and others);
- the language: playbooks, roles, variables, templating;
- one collection, **ansible.builtin**, with about 70 essential modules and plugins (copy, file, package, service, template, user and so on).

A new minor version comes out about every six months. **ansible-core 2.22** was released in November 2026. It needs **Python 3.13 or newer** on the control node. Managed nodes need Python 3.9 or newer for most modules.

## The Ansible community package

`pip install ansible` installs the **Ansible community package**: ansible-core plus about 85 curated collections (community.general, ansible.posix, community.docker, amazon.aws, and many more). **Ansible 15**, released in December 2026, is built on ansible-core 2.22. The package number and the core number are different, which is a common source of confusion.

| You install | You get | Good for |
|---|---|---|
| `ansible-core` | the engine and ansible.builtin | small, controlled setups; add only the collections you need |
| `ansible` | the engine plus ~85 collections | learning and exploring; quick starts |

## Collections and FQCNs

A **collection** is a versioned package of modules, plugins, roles and playbooks, named `namespace.collection`. Collections are published on **Ansible Galaxy** (galaxy.ansible.com) and, for Red Hat subscribers, on automation hub.

Every module has a **fully qualified collection name** (FQCN): `ansible.builtin.copy`, `community.general.timezone`, `ansible.posix.firewalld`. Short names such as `copy` still work for builtin modules, but always write FQCNs in new content: they are unambiguous, and linters expect them.

## The development tools

| Tool | What it does |
|---|---|
| **ansible-navigator** | runs playbooks inside an execution environment, with an interactive text interface |
| **ansible-builder** | builds execution environment images |
| **ansible-lint** | checks content for errors and bad practice |
| **Molecule** | tests roles and playbooks on real instances |
| **ansible-creator** | scaffolds collections, roles and projects |

They share a release train (26.x in late 2026) and install together with `pip install ansible-dev-tools`.

## Execution environments

An **execution environment** (EE) is a container image holding ansible-core, collections and their Python dependencies. Everyone who runs the same image runs the same versions, on a laptop, in CI or on an automation server.

## Where teams run Ansible

- **The command line**, by hand or in CI pipelines.
- **AWX**: the open-source web UI and API that is upstream of automation controller. Its releases have been paused since July 2024 while it is refactored; check its current status before you build on it.
- **Red Hat Ansible Automation Platform**: the supported product (2.7 in 2026), with automation controller, private automation hub and Event-Driven Ansible.

The content you write (playbooks, roles, collections) is the same everywhere.

## Recent changes worth knowing

- **2.19**: a templating overhaul. Conditionals must be real booleans, templates can't be nested, errors are clearer.
- **2.20**: injected fact variables such as `ansible_distribution` are deprecated; use `ansible_facts['distribution']`.
- **2.22**: Ansible masks known secrets (for example values decrypted from Vault) in its output automatically.

## Try it

1. In a Python virtual environment, run `pip install ansible-core`.
2. Run `ansible --version` and note the core version and Python version.
3. Run `ansible-galaxy collection list`: only ansible.builtin is part of core, so the list is short or empty.
4. Run `pip install ansible` in a second virtual environment and list collections again: now there are dozens.
5. Clean up: delete both virtual environments.

## Common mistakes

- Confusing the package version (Ansible 15) with the engine version (ansible-core 2.22).
- Using short module names from old examples; prefer FQCNs.
- Installing the full package everywhere when two collections would do.

## Key terms

- **ansible-core**: the engine, CLI tools and ansible.builtin.
- **Ansible package**: ansible-core plus curated collections.
- **Collection**: a versioned bundle of modules, plugins and roles.
- **FQCN**: `namespace.collection.module`.
- **Execution environment**: a container image with everything Ansible needs.
