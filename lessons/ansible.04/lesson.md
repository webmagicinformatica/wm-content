# Inventory: hosts, groups, patterns and INI or YAML

Before Ansible can do anything, it needs to know which machines exist and how you think about them: these are web servers, those are databases, these are in production. That list is the **inventory**.

## What an inventory is

An inventory is a list of **managed nodes** (hosts), organised into **groups**. It can be:

- a static file, in INI or YAML format;
- a directory of files, which Ansible merges;
- an **inventory plugin** that asks a cloud or service for the current list (dynamic inventory).

You choose it with `-i`, or set `inventory` in `ansible.cfg`.

Most real projects start with a static file and move to dynamic inventory when servers come and go often, for example in an autoscaling group. Both can live in the same inventory folder, and Ansible merges them into one list of hosts and groups before any play starts.

## INI format

```ini
web1 ansible_host=10.0.0.11

[web]
web1
web2 ansible_host=10.0.0.12

[db]
db1 ansible_host=10.0.0.21

[prod:children]
web
db
```

- `[name]` starts a group; each line under it is a host.
- Variables can follow a host on the same line.
- `[group:children]` lists **child groups**: `prod` contains every host in `web` and `db`.

## YAML format

The same inventory in YAML:

```yaml
all:
  children:
    prod:
      children:
        web:
          hosts:
            web1:
              ansible_host: 10.0.0.11
            web2:
              ansible_host: 10.0.0.12
        db:
          hosts:
            db1:
              ansible_host: 10.0.0.21
```

INI is shorter for simple lists; YAML is easier when you have nested groups and many variables. Ansible treats both the same.

## Built-in groups

- **all** contains every host.
- **ungrouped** contains hosts that are in no group other than `all`.

A host can be in as many groups as you like: by role (`web`), by place (`mumbai`), by environment (`prod`).

Groups are how you talk about your fleet. A playbook for web servers targets the web group; a security update targets all; a change for one data centre targets that location's group. Good group names describe what the hosts are or where they are, not who manages them, and they stay stable while hosts come and go.

## Ranges and aliases

- **Ranges** save typing: `web[01:20].example.com` means `web01.example.com` to `web20.example.com`; letters work too (`db-[a:c]`).
- **Aliases**: the inventory name can be a short alias, with `ansible_host` (and `ansible_port`) saying how to reach it. That is how a lab can reach several containers on one address with different ports.

## Patterns: choosing hosts

Commands and plays take a **pattern** that selects hosts from the inventory:

| Pattern | Selects |
|---|---|
| `all` or `*` | every host |
| `web` | the group web |
| `web1` | one host |
| `web:db` | hosts in web **or** db (union) |
| `web:&prod` | hosts in web **and** prod (intersection) |
| `web:!web2` | hosts in web **except** web2 (exclusion) |
| `web*` | names or groups matching a wildcard |

On the command line, quote patterns that contain `!` or `&` so the shell leaves them alone. **`--limit`** narrows any run further, for example `ansible-playbook site.yml --limit web1`.

## Check what Ansible sees

```bash
ansible-inventory --graph          # the group tree
ansible-inventory --list           # everything as JSON, with variables
ansible-inventory --host web1      # one host's variables
ansible 'web:!web2' --list-hosts   # which hosts a pattern selects
```

Make this a habit before any change against real servers: draw the graph, then list the hosts the pattern selects. It takes seconds and catches the classic mistake of a pattern that matches more hosts than you meant, or none at all.

## Try it

1. Save the INI example above as `hosts.ini`.
2. Run `ansible-inventory -i hosts.ini --graph` and find `prod` with `web` and `db` under it.
3. Run `ansible -i hosts.ini 'prod:!db' --list-hosts`: it lists web1 and web2.
4. Run `ansible-inventory -i hosts.ini --list -y` to see the inventory converted to YAML.
5. Clean up: delete `hosts.ini`.

## Common mistakes

- Forgetting quotes around patterns with `!`, so the shell treats it as history expansion.
- Using the same name for a group and a host; Ansible warns, and patterns become confusing.
- Putting connection details on every host line instead of in group variables.
- Expecting a host listed in two groups to appear twice: it is one host, in both groups.

## Key terms

- **Inventory**: the list of managed nodes and their groups.
- **Group / child group**: a named set of hosts; a group made of other groups.
- **Pattern**: an expression that selects hosts.
- **Alias**: an inventory name that points at a real address with `ansible_host`.
