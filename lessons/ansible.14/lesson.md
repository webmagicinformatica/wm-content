# Variables: where to define them and how precedence works

Variables let one playbook configure many different servers: the same tasks, with a different port, package version or list of users per host or group. Ansible lets you set variables in more than twenty places. You'll use about six. This lesson covers those, the order in which they override each other, and a simple rule for choosing.

## Naming

Variable names use letters, digits and underscores, and start with a letter: `http_port`, `app_version`, `db_users`. No dashes, no dots, no spaces. Avoid names Ansible already uses, such as `environment`, `name`, `hosts` and anything starting with `ansible_`, because they have special meanings. Prefixing variables with the role or app name (`nginx_port`, `app_user`) avoids clashes as projects grow.

## Where variables come from

| Place | Typical use |
|---|---|
| role `defaults/main.yml` | sensible defaults anyone can override |
| inventory, `group_vars/`, `host_vars/` | differences between environments, groups and hosts |
| play `vars:` and `vars_files:` | values that belong to one playbook |
| role `vars/main.yml` | internal constants of a role |
| task `vars:`, `set_fact`, `register` | values computed during the run |
| `-e` / `--extra-vars` | one-off overrides at run time |

`vars_prompt` can also ask for a value interactively when a play starts, which is handy for a one-off playbook but useless in automation.

## Precedence, simplified

When the same name is set in several places, the more specific and later source wins. A simplified ladder, weakest at the bottom:

1. **Extra vars** (`-e`): always win
2. Task vars, `set_fact` and registered results
3. Role `vars/`
4. Play `vars`, `vars_files` and `vars_prompt`
5. Host facts, then `host_vars`, then `group_vars` for specific groups, then `group_vars/all`
6. **Role defaults**: the weakest

Within the inventory, a host's own variables beat its groups, and a child group beats its parent. The full official list has more than twenty levels, but this ladder answers almost every real question.

## The practical rule

- Put **defaults** in role `defaults/main.yml`.
- Put **differences** (per environment, group or host) in `group_vars/` and `host_vars/`.
- Use **play vars** for values that only make sense in that playbook.
- Use **extra vars** only for one-off values such as a release version.
- Define each variable in **one** place if you can. If you find yourself relying on an obscure precedence level to get the value you want, move the variable instead.

## Using variables

```yaml
vars:
  http_port: 8080
  app:
    name: shop
    version: "2.4.1"
  admins: [asha, ben, chen]

tasks:
  - name: Show some values
    ansible.builtin.debug:
      msg: "{{ app.name }} {{ app['version'] }} on port {{ http_port }}, first admin {{ admins[0] }}"
```

`{{ }}` inserts a value. Dictionaries use dot notation (`app.name`) or brackets (`app['name']`); brackets are safer when a key could clash with a Python method name such as `items` or `keys`. Lists use an index from zero. When a value starts with `{{`, quote the whole string, or YAML mistakes it for a dictionary.

## Loading variables from files

```yaml
- hosts: web
  vars_files:
    - vars/app.yml
  tasks:
    - name: Load settings for this OS family
      ansible.builtin.include_vars:
        file: "vars/{{ ansible_facts['os_family'] }}.yml"
```

`vars_files` loads files when the play starts. `include_vars` loads a file during the run, so the file name can depend on facts, as here.

## Magic variables

Ansible defines some variables for you:

- `inventory_hostname`: this host's name in the inventory.
- `group_names`: the groups this host belongs to.
- `groups`: every group and its hosts, for example `groups['web']`.
- `hostvars`: every host's variables, for example `hostvars['db1']['ansible_host']`.
- `ansible_play_hosts`: the hosts in the current play that are still active.

`hostvars` is how one host reads another's settings, for example a web server finding the database address.

## Seeing a value

```yaml
- ansible.builtin.debug:
    var: http_port
```

`var` prints a variable by name; `msg` prints a templated sentence. `ansible-inventory --host web1` shows every inventory variable for a host, already merged.

## Try it

1. Set `http_port` in `group_vars/web.yml`, then again in `host_vars/web1.yml` with another value. Print it with `debug`.
2. Predict the value for web1 and web2, then run.
3. Run again with `-e http_port=9000` and see it win for both.
4. Clean up: remove the extra definitions so each variable lives in one place.

## Common mistakes

- Unquoted values that start with `{{`, which YAML reads as a dictionary.
- Dashes in variable names (`http-port`), which Jinja2 reads as subtraction.
- The same variable in five places, so nobody knows which wins.
- Using `-e` for permanent settings, which then silently overrides the inventory.

## Key terms

- **Precedence**: the order that decides which definition of a variable wins.
- **Extra vars**: variables passed with `-e`, highest precedence.
- **Magic variables**: variables Ansible defines, such as `inventory_hostname` and `hostvars`.
