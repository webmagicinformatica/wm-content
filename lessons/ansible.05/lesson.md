# Inventory variables: host_vars, group_vars and connection variables

Your web servers listen on port 8080 in testing and port 80 in production. One database server needs a bigger cache than the others. These differences belong to hosts and groups, not to the playbook, and Ansible has a standard place for them.

## Two places for inventory variables


The folders have another advantage: each file has one job. When a reviewer sees a change to `group_vars/web.yml`, they know it affects every web server and nothing else. When a change touches `host_vars/db1.yml`, only one machine is affected. That makes the blast radius of a change obvious in a pull request.
You can put variables directly in the inventory file:

```ini
[web]
web1 http_port=8080

[web:vars]
http_port=80
```

This gets messy fast. The cleaner way is a pair of folders next to the inventory (or next to the playbook):

```text
inventory.ini
group_vars/
  all.yml        # every host
  web.yml        # hosts in the web group
  db/            # a folder works too: every file in it is loaded
    main.yml
    tuning.yml
host_vars/
  web1.yml       # just web1
```

Each file is plain YAML:

```yaml
# group_vars/web.yml
http_port: 80
site_title: Example shop
```

The file name must match the group or host name exactly. Files are reviewed in pull requests like any other code.

## Which value wins


In practice you rarely need more than three levels: sensible values for everyone in `all`, the differences between server types in group files, and the odd exception in a host file. If you find yourself setting one variable in five places, step back and simplify. A reader should be able to find the value a host gets by opening at most two or three files.
When the same variable is set in several of these places:

1. `group_vars/all.yml` is the weakest.
2. A group's value beats `all`.
3. A **child group's** value beats its parent's (a value in `web` beats one in `prod`).
4. A **host's** own value beats every group.

Groups at the same level are merged in alphabetical order, so the last one wins; avoid setting the same variable in two sibling groups. (Playbooks, roles and the command line add more levels on top: variable precedence has its own lesson.)

## Connection variables


Connection variables are ordinary variables, so they follow the same precedence rules. A common pattern is to set the login user and key once in `group_vars/all.yml`, and give only the hosts that differ their own `ansible_host` or `ansible_port`. Keep them out of playbooks: how to reach a host is a property of the inventory, not of the work being done.
Some variable names change how Ansible connects. They are often called **behavioural** or connection variables:

| Variable | Meaning |
|---|---|
| `ansible_host` | address to connect to, when the inventory name is an alias |
| `ansible_port` | SSH port (default 22) |
| `ansible_user` | user to log in as |
| `ansible_ssh_private_key_file` | key file to use |
| `ansible_connection` | connection plugin: `ssh` (default), `local`, `docker`, `winrm`... |
| `ansible_python_interpreter` | path to Python on the host |
| `ansible_become`, `ansible_become_user` | privilege escalation |

`ansible_connection: local` runs tasks on the control node itself, without SSH; it's useful for `localhost` and for tasks that call APIs.

```yaml
# group_vars/all.yml
ansible_user: ansible
ansible_ssh_private_key_file: ~/.ssh/ansible_key
```

```yaml
# host_vars/web1.yml
ansible_host: 203.0.113.11
ansible_port: 2222
```

## Check the merged result

```bash
ansible-inventory --host web1                        # all variables for web1, merged
ansible web1 -m ansible.builtin.debug -a var=http_port
```

`ansible-inventory` reads `group_vars` and `host_vars` next to the inventory. Folders next to a playbook are added when the playbook runs.

## Try it

1. In a folder with an inventory that has a `web` group, create `group_vars/all.yml` with `greeting: hello` and `group_vars/web.yml` with `greeting: hello web`.
2. Create `host_vars/web1.yml` with `greeting: hello web1`.
3. Run `ansible all -m ansible.builtin.debug -a var=greeting` and predict each line before you read it.
4. Run `ansible-inventory --host web1` to see the merged variables.
5. Clean up: delete the three files if you don't need them.

## Common mistakes

- A file name that doesn't match the group (`group_vars/webservers.yml` for a group called `web`): the variables silently don't apply.
- Putting secrets in plain `group_vars` files; use Ansible Vault.
- Defining the same variable in two sibling groups and relying on alphabetical order.
- Writing `.yml` files that aren't valid YAML; `ansible-inventory --list` reports the error.

## Key terms

- **group_vars / host_vars**: folders of YAML files with variables for groups and hosts.
- **Connection (behavioural) variables**: `ansible_*` variables that control how Ansible connects.
- **ansible_connection: local**: run on the control node without SSH.
