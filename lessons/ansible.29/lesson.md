# Dynamic inventory: inventory plugins and constructed groups

A static inventory file is a printed phone book: correct on the day it was printed. In a cloud or a container platform, servers come and go every hour, and a file someone has to edit is always slightly wrong. A **dynamic inventory** looks the number up live: an **inventory plugin** asks the source, such as a cloud API or a Docker daemon, for the current hosts on every run.

## How an inventory plugin is configured

You don't write code. You write a small YAML file that names the plugin and its options, and point Ansible at it like any inventory:

```yaml
# inventory/prod.aws_ec2.yml
plugin: amazon.aws.aws_ec2
regions: [ap-south-1]
filters:
  instance-state-name: running
  tag:Environment: prod
keyed_groups:
  - key: tags.Role
    prefix: role
compose:
  ansible_host: private_ip_address
```

Each plugin expects a file name ending: `aws_ec2.yml` for AWS, `azure_rm.yml` for Azure, `gcp.yml` for Google Cloud, `docker.yml` for Docker containers. That is how the `auto` plugin knows which plugin to load. The plugin authenticates with the usual credentials for that platform, such as an AWS role or `az login`, never with keys in the file.

## Common plugins

| Source | Plugin | Collection |
|---|---|---|
| AWS EC2 | `aws_ec2` | amazon.aws |
| Azure VMs | `azure_rm` | azure.azcollection |
| Google Cloud | `gcp_compute` | google.cloud |
| Docker containers | `docker_containers` | community.docker |
| VMware vCenter | `vms` | vmware.vmware |

## Making groups and variables

Three options shape what the plugin returns, and most plugins share them:

- **keyed_groups** makes a group per value of a variable: `key: tags.Role` with `prefix: role` turns tag values `web` and `db` into groups `role_web` and `role_db`.
- **groups** adds a host to a named group when a condition is true: `large: instance_type.startswith('m6i.2x')`.
- **compose** sets host variables from expressions: `ansible_host: private_ip_address` tells Ansible which address to connect to.

Tag your cloud resources consistently and these three options turn tags into groups that your plays and `group_vars` can use.

## The constructed plugin

`ansible.builtin.constructed` doesn't find hosts. It runs **after** the other sources and builds groups and variables from what they already found, plus cached facts:

```yaml
plugin: ansible.builtin.constructed
strict: false
keyed_groups:
  - prefix: os
    key: ansible_os_family | lower
groups:
  ubuntu_image: lab_image is defined and 'ubuntu' in lab_image
```

Facts are only available to it from a **fact cache**, because inventory is built before any play gathers facts. `strict: false` skips hosts where an expression can't be worked out instead of failing.

## Inventory folders

Point `inventory` at a folder, and Ansible reads every source in it in alphabetical order: a static file for fixed hosts and group structure, a cloud plugin for the rest, and `constructed` last. Hosts with the same name from different sources merge into one host. `group_vars/` and `host_vars/` next to the folder still apply to all of them.

## Checking the result

```bash
ansible-inventory --graph
ansible-inventory --graph role_web
ansible-inventory --host web1
ansible-inventory --list --yaml
```

Always check with `ansible-inventory` before you run a play against a new dynamic group. A typo in a filter can return no hosts, or every host.

## Settings worth knowing

- `enable_plugins` under `[inventory]` in `ansible.cfg` lists which inventory plugins may load. The default list includes `auto`, which loads any plugin named in a YAML file.
- `cache: true` in a plugin's file caches its results for `cache_timeout` seconds, so large clouds aren't queried on every run. `--flush-cache` forces a fresh query.
- If a plugin fails, Ansible warns and carries on with the other sources. Read the first warning: it names the real problem, such as a missing library.

## Try it

1. Create an inventory folder with your static file in it.
2. Add a plugin file for a source you have, such as Docker, with one `keyed_groups` entry.
3. Run `ansible-inventory --graph` and find the new group.

## Common mistakes

- A plugin file whose name doesn't end the way the plugin expects.
- Expecting `constructed` to see facts without a fact cache.
- Running a play against a dynamic group without checking what it contains.
- Credentials written into the plugin file.

## Key terms

- **Inventory plugin**: code that builds inventory from a live source.
- **keyed_groups / groups / compose**: options that turn host data into groups and variables.
- **constructed**: a plugin that builds groups from what other sources found.
