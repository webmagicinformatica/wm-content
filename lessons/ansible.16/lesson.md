# register, debug and set_fact: working with results

Every task returns a **result**: a dictionary that says whether it changed or failed, plus whatever the module reports. Most of the time you only see it scroll past. With `register` you keep it in a variable and use it later in the play: to decide whether to run a task, to print a value, or to build a new one.

## register


One detail surprises people: a registered variable is set even when the task is skipped by a `when` condition. It then holds `skipped: true` and no `stdout`, so a later task that reads `result.stdout` fails with an undefined-attribute error. Guard such tasks with `when: result is not skipped`, or give a default with `result.stdout | default('')`.
```yaml
- name: Check free disk space on /
  ansible.builtin.command: df --output=pcent /
  register: disk
  changed_when: false

- name: Show the whole result
  ansible.builtin.debug:
    var: disk
```

A `command` result includes `rc` (return code), `stdout`, `stderr`, `stdout_lines` (stdout split into a list), `cmd`, `start`, `end`, `delta`, `changed` and `failed`. Other modules return their own keys: `ansible-doc` lists them under RETURN VALUES. A registered variable belongs to the host that ran the task, and it exists even when the task was skipped, with `skipped: true`.

## debug


Debug output follows the callback's result format. With `result_format = yaml` in `ansible.cfg`, a registered result prints as indented YAML, which is far easier to scan than one long JSON line. While you develop, `var: disk` on the whole result is the quickest way to discover which keys a module returns; once you know, print only the key you need.
- `var: disk.stdout_lines` prints one variable, by name, without braces.
- `msg: "Use is {{ disk.stdout_lines[1] | trim }}"` prints a templated sentence.
- `verbosity: 1` shows the task only when you run with `-v`, so you can leave helpful debug tasks in a playbook without cluttering normal runs.

## Results from a loop

When a task has a `loop`, the registered variable holds a `results` list, one entry per item, and each entry includes the `item` it ran for:

```yaml
- name: Check which services are active
  ansible.builtin.command: systemctl is-active {{ item }}
  loop: [nginx, ssh]
  register: services
  changed_when: false
  failed_when: false

- name: Report each service
  ansible.builtin.debug:
    msg: "{{ r.item }} is {{ r.stdout }}"
  loop: "{{ services.results }}"
  loop_control:
    loop_var: r
    label: "{{ r.item }}"
```

`label` keeps the output short: without it, Ansible prints the whole result dictionary for every item.

## set_fact

`ansible.builtin.set_fact` computes a value and stores it as a host variable for the rest of the run:

```yaml
- name: Work out the disk use as a number
  ansible.builtin.set_fact:
    disk_used_pct: "{{ disk.stdout_lines[1] | trim | replace('%', '') | int }}"
```

Values set this way have high precedence, beaten only by extra vars and a few include parameters. With `cacheable: true` the value is also written to the fact cache, so it survives into later runs if caching is on.

## The register projection form

ansible-core 2.21 added a second form of `register`: a mapping of variable names to expressions evaluated against the task's result, available as `_task.result`:

```yaml
- name: Read the kernel version
  ansible.builtin.command: uname -r
  changed_when: false
  register:
    kernel_version: _task.result.stdout
    kernel_ok: _task.result.rc == 0
```

This saves a separate `set_fact` task when you only need one or two values from a result. The plain form, `register: name`, keeps working exactly as before, and older ansible-core versions reject the mapping form, so use it only when everything that runs your playbooks is on 2.21 or later.

## Testing results

Jinja2 tests make conditions on results read clearly:

```yaml
- name: Reload only if the config changed
  ansible.builtin.service:
    name: nginx
    state: reloaded
  when: config_result is changed
```

The tests are `is succeeded` (or `is success`), `is failed`, `is changed` and `is skipped`.

## assert


`that` accepts a single expression or a list; every item must be true. Each item is a raw Jinja2 expression, so write it without `{{ }}`, the same as `when`. Since ansible-core 2.19, every condition must produce a real boolean, so compare explicitly (`my_list | length > 0`) rather than relying on a non-empty string or list counting as true.
`ansible.builtin.assert` stops the run for a host, with your message, when a condition is false:

```yaml
- name: There is enough free disk space
  ansible.builtin.assert:
    that:
      - disk_used_pct | int < 90
    fail_msg: "/ is {{ disk_used_pct }}% full on {{ inventory_hostname }}"
    success_msg: "Disk use is fine"
```

Put assertions near the top of a playbook to check assumptions before anything changes: the right OS, enough disk, a required variable set.

## Try it

1. Register the result of `df --output=pcent /` and print it with `debug: var=`.
2. Turn the percentage into a number with `set_fact`.
3. Add an `assert` that disk use is below 90 percent, then change the limit to 1 to see your failure message.
4. Clean up: set the limit back.

## Common mistakes

- Using `stdout` when the program writes to `stderr` (for example `nginx -v`).
- Reading `result.stdout` after a loop, instead of `result.results`.
- Comparing a string with a number: `"42" < 90` fails; add `| int`.
- Using the projection form on a control node older than ansible-core 2.21.

## Key terms

- **register**: keeps a task's result in a host variable.
- **set_fact**: stores a computed value as a host variable.
- **assert**: fails the host with a message when a condition is false.
