# Conditionals with when: facts, variables and results

Not every task should run on every host. A package might only exist on Ubuntu, a step might only be needed when a feature is switched on, or a service might only need a reload when its configuration changed. The `when` keyword runs a task only when a condition is true, like a bouncer with a guest list.

## The basics

```yaml
- name: The firewall tool is installed on Debian-family hosts
  ansible.builtin.apt:
    name: ufw
    state: present
  when: ansible_facts['os_family'] == 'Debian'
```

`when` takes a **raw Jinja2 expression**. Don't wrap it in `{{ }}`: Ansible already treats the whole value as an expression. When a task's condition is false, the output shows `skipping: [host]`, and the recap's `skipped` count goes up.

Conditions can use anything Ansible knows about the host at that moment: facts gathered at the start of the play, inventory and play variables, magic variables such as `group_names`, and results registered by earlier tasks. They can't see the future, so a condition on a registered result must come after the task that registers it. If the variable might not exist on some hosts, test it with `is defined` first, or give it a fallback with `default()`, so the condition doesn't fail with an undefined-variable error.

## Conditions must be real booleans

Since ansible-core 2.19, a condition must produce a real `true` or `false`. A string, a number or a list is an error:

```text
Conditional result (True) was derived from value of type 'str' ... Conditionals must have a boolean result.
```

So test values explicitly:

| Instead of | Write |
|---|---|
| `when: app_version` | `when: app_version is defined and app_version \| length > 0` |
| `when: admins` | `when: admins \| length > 0` |
| `when: enable_tls` (a string from `-e`) | `when: enable_tls \| bool` |
| `when: "{{ port }} == 80"` | `when: port == 80` |

The `bool` filter turns `"true"`, `"yes"`, `"1"` and similar strings into a real boolean, which matters for values passed with `-e key=value`, which are always strings.

The stricter rule catches real bugs. Under older versions, `when: enable_tls` with `enable_tls: "false"` was a non-empty string, so it counted as true and the task ran, which is the opposite of what anyone meant. Now Ansible refuses to guess and tells you exactly which file, line and column holds the condition. When you upgrade old playbooks, run them in check mode first and fix each conditional error as it appears.

## Common conditions

```yaml
when: ansible_facts['os_family'] == 'RedHat'            # a fact
when: ansible_facts['distribution_major_version'] | int >= 10
when: backup_dir is defined                              # a variable exists
when: feature_search | bool                              # a switch
when: config_result is changed                           # a registered result
when: inventory_hostname in groups['web']                # membership
when: "'web' in group_names"
```

A condition that starts with a quote must be quoted as a whole for YAML, as in the last line.

## Combining conditions

Use `and`, `or`, `not` and parentheses, or give a **list**, where every condition must be true:

```yaml
when:
  - ansible_facts['os_family'] == 'Debian'
  - ansible_facts['distribution_major_version'] | int >= 24
  - not maintenance_mode | default(false) | bool
```

Lists are easier to read and to change than long `and` chains.

`or` needs care in a list: each list item is joined with `and`, so put an `or` inside a single item, with parentheses when it sits next to other tests: `(env == 'staging') or (force_deploy | bool)`.

## when on blocks and imports

A `when` on a `block` or an `import_tasks` is copied to every task inside, and each task checks it separately. With `include_tasks`, the condition is checked once, to decide whether to include the file at all. That difference matters when a task inside changes the value being tested.

## Conditions in loops

With `loop`, `when` is checked for each item, so you can skip some items:

```yaml
- name: Only real users get a home directory
  ansible.builtin.user:
    name: "{{ item.name }}"
  loop: "{{ users }}"
  when: item.active | default(true)
```

## One task beats two

Before writing a Debian task and a Red Hat task, check whether a generic module does both: `ansible.builtin.package` installs with apt or dnf as needed, and `ansible.builtin.service` manages systemd units on both. When only the names differ, keep one task and put the names in variables, loaded per OS family with `include_vars`. Use `when` for genuine differences in behaviour.

## Try it

1. Write a task that prints "Ubuntu host" only on Ubuntu, using `ansible_facts['distribution']`.
2. Add a variable `enable_motd: "yes"` and a task with `when: enable_motd | bool`. Run it, then with `-e enable_motd=no`.
3. Try `when: enable_motd` without the filter and read the error.
4. Clean up: remove the practice tasks.

## Common mistakes

- Writing `{{ }}` inside `when`.
- Testing a string or list directly, which is an error since 2.19.
- Forgetting `| bool` on switches passed with `-e`.
- Copying a task per distribution when one generic task with variables would do.

## Key terms

- **Conditional**: a task keyword that decides whether a task runs.
- **Skipped**: the status of a task whose condition was false.
- **bool filter**: converts strings such as "yes" and "false" to booleans.
