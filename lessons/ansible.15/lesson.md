# Facts: gathering, ansible_facts, custom facts and caching

Before a play's first task, Ansible runs the `setup` module on every host and stores what it finds: the operating system and version, the kernel, IP addresses, CPU and memory, mounted filesystems and much more. These are **facts**. They let one playbook make the right choice on each host, such as apt on Ubuntu and dnf on Rocky Linux.

## Reading facts


Facts are gathered fresh for each host at the start of each play, so they describe the host as it is right now. If a task changes something that a fact reports, such as installing a package that adds a network interface, run `ansible.builtin.setup` again to refresh the facts before a later task relies on them. Facts also differ on containers: the kernel and some hardware facts describe the machine the containers share, not each container.
Facts live in the `ansible_facts` dictionary, without the `ansible_` prefix:

```yaml
- name: Describe this host
  ansible.builtin.debug:
    msg: >-
      {{ inventory_hostname }} runs {{ ansible_facts['distribution'] }}
      {{ ansible_facts['distribution_version'] }} with
      {{ ansible_facts['memtotal_mb'] }} MB of memory
```

Useful facts include `os_family` (`Debian`, `RedHat`), `distribution`, `distribution_major_version`, `default_ipv4.address`, `processor_vcpus`, `memtotal_mb`, `mounts` and `hostname`.

## The old names are going away

Older playbooks use top-level names such as `ansible_distribution` or `ansible_os_family`. Ansible still injects them by default, but since ansible-core 2.20 this behaviour (the `INJECT_FACTS_AS_VARS` setting) is deprecated, and using one prints a deprecation warning that says to use `ansible_facts["fact_name"]` instead. From ansible-core 2.24 the names will no longer be injected by default. Write `ansible_facts['os_family']` in everything new, and fix old playbooks when you touch them.

## Branching on facts

```yaml
- name: cron is installed on Debian-family hosts
  ansible.builtin.apt:
    name: cron
    state: present
  when: ansible_facts['os_family'] == 'Debian'

- name: cron is installed on Red Hat-family hosts
  ansible.builtin.dnf:
    name: cronie
    state: present
  when: ansible_facts['os_family'] == 'RedHat'
```

Often a cleaner way is a variables file per family, loaded with `include_vars: "vars/{{ ansible_facts['os_family'] }}.yml"`, so the tasks stay the same and only the names differ.

## Exploring facts

```bash
ansible web1 -m ansible.builtin.setup
ansible web1 -m ansible.builtin.setup -a 'filter=ansible_distribution*'
ansible web1 -m ansible.builtin.setup -a 'gather_subset=network'
```

The `filter` option matches the fact names as `setup` returns them, with the `ansible_` prefix and shell-style wildcards.

## Gathering less, or nothing

Fact gathering takes a second or two per host. If a play doesn't use facts, turn it off:

```yaml
- hosts: web
  gather_facts: false
```

Or collect only some groups of facts with `gather_subset`, for example `['!all', 'min', 'network']`, at play level or in the `setup` module. If you turn gathering off and later need facts, run `ansible.builtin.setup` as a task.

## Custom (local) facts


Create the directory and file with Ansible itself, using the `file` and `copy` modules, and the facts are available from the next fact gathering, which can be an explicit `setup` task in the same play. An executable fact script must be marked executable and print valid JSON; a script that fails makes fact gathering report an error for that file.
Put a file ending in `.fact` in `/etc/ansible/facts.d/` on a managed host. It can be INI or JSON, or an executable that prints JSON. The next time facts are gathered, its contents appear under `ansible_facts['ansible_local']`:

```ini
# /etc/ansible/facts.d/app.fact
[app]
role=frontend
owner=team-web
```

```yaml
- ansible.builtin.debug:
    msg: "Owner: {{ ansible_facts['ansible_local']['app']['app']['owner'] }}"
```

The first `app` is the file name, the second the INI section. Local facts are a simple way for a host to carry information that isn't in the inventory, such as a role written at build time.

## set_fact is not a gathered fact

`ansible.builtin.set_fact` creates a host variable during the run, from any expression. It has high precedence and lasts for the rest of the playbook run. With `cacheable: true` it is also stored in the fact cache.

## Fact caching

By default facts live in memory for one run. A **fact cache** keeps them between runs:

```ini
[defaults]
gathering = smart
fact_caching = ansible.builtin.jsonfile
fact_caching_connection = .facts_cache
fact_caching_timeout = 7200
```

`gathering = smart` gathers only for hosts that have no cached facts yet. The `jsonfile` plugin writes one JSON file per host; `community.general.redis` shares a cache between machines. A cache also makes `hostvars['db1']['ansible_facts']` work for a host that isn't in the current play.

## Try it

1. Run `ansible all -m ansible.builtin.setup -a 'filter=ansible_os_family'` and compare the hosts.
2. Write a task that prints the distribution and memory of each host with `ansible_facts`.
3. Create a `.fact` file on one host and read it back under `ansible_local`.
4. Clean up: remove the fact file if you don't want to keep it.

## Common mistakes

- Writing `ansible_facts['ansible_distribution']`: inside `ansible_facts` the names have no prefix.
- Turning off `gather_facts`, then using a fact and getting an undefined-variable error.
- Expecting a new `.fact` file to appear before facts are gathered again.
- Reading `hostvars` facts for a host that wasn't in any play this run and has no cache.

## Key terms

- **Facts**: data gathered about each host by the setup module.
- **Local facts**: `.fact` files on the host that appear under `ansible_local`.
- **Fact cache**: storage that keeps facts between runs.
