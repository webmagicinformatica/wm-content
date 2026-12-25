# Loops: loop, loop_control, dictionaries and lookups

Many jobs repeat the same step with different values: create five users, open three ports, install a list of packages. Writing the task five times is tedious and error-prone. A **loop** runs one task once per item, like a mail merge: one letter, many envelopes.

## loop over a list


A loop is still one task. It runs on each host in turn as usual, and on each host it works through the items in order. If one item fails, the task is marked failed for that host after the remaining items have been tried, and the host stops running further tasks, just as with any failed task. `when` on a looped task is checked for each item separately, which lets you skip some items.
```yaml
- name: Project folders exist
  ansible.builtin.file:
    path: "/opt/app/{{ item }}"
    state: directory
    mode: "0755"
  loop:
    - releases
    - shared
    - logs
```

On each pass, `item` holds the current element. The output shows one line per item, such as `changed: [web1] => (item=releases)`. The list can also come from a variable: `loop: "{{ app_dirs }}"`.

## A list of dictionaries


Lists of dictionaries usually live in `group_vars`, so each environment can have its own team, and the task never changes. If some items lack a field, give a fallback in the task, such as `shell: "{{ item.shell | default('/bin/bash') }}"`, rather than repeating the same value in every entry. And to remove someone later, add `state: "{{ item.state | default('present') }}"` and set `state: absent` on their entry: deleting the entry from the list would just make Ansible forget them, leaving the account in place.
When each item needs several values, loop over a list of dictionaries and read the fields with a dot:

```yaml
vars:
  users:
    - { name: asha, shell: /bin/bash, groups: [sudo] }
    - { name: ben,  shell: /bin/bash, groups: [] }
    - { name: chen, shell: /usr/sbin/nologin, groups: [] }
tasks:
  - name: Team accounts exist
    ansible.builtin.user:
      name: "{{ item.name }}"
      shell: "{{ item.shell }}"
      groups: "{{ item.groups }}"
      append: true
    loop: "{{ users }}"
    loop_control:
      label: "{{ item.name }}"
```

## Looping over a dictionary

`loop` needs a list. To loop over a mapping, convert it with the `dict2items` filter, which gives a list of `{key: ..., value: ...}` entries:

```yaml
vars:
  sysctl_settings:
    net.ipv4.ip_forward: 0
    vm.swappiness: 10
tasks:
  - name: Kernel settings are applied
    ansible.posix.sysctl:
      name: "{{ item.key }}"
      value: "{{ item.value }}"
    loop: "{{ sysctl_settings | dict2items }}"
```

For combinations, the `product` filter pairs every item of one list with every item of another, and `subelements` walks a list inside each dictionary (for example each user's SSH keys).

## loop_control

| Option | What it does |
|---|---|
| `label` | what to print for each item, instead of the whole item |
| `loop_var` | rename `item`, needed when an included file has its own loop |
| `index_var` | a variable holding the position, from 0 |
| `pause` | seconds to wait between items |
| `extended: true` | adds `ansible_loop` with `first`, `last`, `length` and more |

## Loops and register

A registered variable from a loop holds `results`, a list with one entry per item, each carrying its `item`. Loop over `results` in a later task, or filter it, for example `results | selectattr('changed') | map(attribute='item') | list` gives the items that changed.

## Don't loop when the module takes a list

Many modules accept a list directly, and it's much faster because the package manager runs once:

```yaml
- name: Tools are installed
  ansible.builtin.package:
    name: [git, curl, tree]
    state: present
```

A loop over `package` would call apt or dnf three times.

## Older with_ loops

Playbooks written before Ansible 2.5 use `with_items`, `with_dict`, `with_fileglob` and similar. They still work. For new work, use `loop` with a filter or a lookup: `loop: "{{ query('ansible.builtin.fileglob', 'files/*.conf') }}"`. `query` always returns a list, which is what `loop` needs.

## Waiting with until


The longest wait is `retries` times `delay`, here 30 seconds. If the condition is still false after the last retry, the task fails, which is usually what you want: a service that never comes up should stop the play rather than let it carry on.
`until` repeats a task until a condition is true, with `retries` and `delay`:

```yaml
- name: The site answers
  ansible.builtin.uri:
    url: "http://localhost/"
    status_code: 200
  register: page
  until: page.status == 200
  retries: 10
  delay: 3
```

This is how you wait for a service to finish starting before the next task depends on it.

## Try it

1. Create three folders with one `file` task and a loop.
2. Create two users from a list of dictionaries, with a `label`.
3. Install two packages with a list instead of a loop and compare the speed.
4. Clean up: remove the users and folders with `state: absent` in the same loops.

## Common mistakes

- Forgetting quotes around `"{{ users }}"` in `loop`.
- Looping over a dictionary without `dict2items`.
- Looping over `package` instead of passing a list.
- Nested loops where both use `item`; set `loop_var` on the inner one.

## Key terms

- **loop**: repeats a task once per list item.
- **item**: the current element in a loop.
- **until**: repeats a task until a condition is true.
