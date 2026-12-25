# Handling errors: blocks, rescue, always and failure control

By default, when a task fails on a host, Ansible stops running tasks on that host and carries on with the others. That's a sensible default, but real changes need more: undo a half-finished deployment, always remove a temporary file, or stop everything if one database server fails. Ansible gives you **blocks** for structure and a set of keywords for deciding how failures spread.

## block: group tasks


Blocks can be nested, and a block can carry a `name`, which helps when you read the output or a long playbook. A block isn't a loop: you can't put `loop` on a block. To repeat a group of tasks, put them in a separate file and loop over `include_tasks` instead.
A `block` groups tasks so keywords apply to all of them at once:

```yaml
- name: Debian-family setup
  when: ansible_facts['os_family'] == 'Debian'
  become: true
  block:
    - name: Tools are installed
      ansible.builtin.apt:
        name: [git, curl]
    - name: The firewall tool is installed
      ansible.builtin.apt:
        name: ufw
```

`when`, `become`, `tags`, `vars` and most other task keywords can sit on a block, and each task inside inherits them.

## rescue and always

A block can have a `rescue` section, which runs only if a task in the block fails, and an `always` section, which runs whatever happened. It's like `try`, `except` and `finally` in a programming language, or a trapeze act: the routine, the safety net, and the bow at the end however it went.

```yaml
- name: Deploy the new configuration safely
  block:
    - name: Keep a copy of the working config
      ansible.builtin.copy:
        src: /etc/nginx/nginx.conf
        dest: /etc/nginx/nginx.conf.bak
        remote_src: true

    - name: Install the new config
      ansible.builtin.template:
        src: nginx.conf.j2
        dest: /etc/nginx/nginx.conf

    - name: nginx accepts it
      ansible.builtin.command: nginx -t
      changed_when: false

  rescue:
    - name: Put the working config back
      ansible.builtin.copy:
        src: /etc/nginx/nginx.conf.bak
        dest: /etc/nginx/nginx.conf
        remote_src: true

    - name: Say what failed
      ansible.builtin.debug:
        msg: "Rolled back after: {{ ansible_failed_task.name }}"

  always:
    - name: Remove the backup copy
      ansible.builtin.file:
        path: /etc/nginx/nginx.conf.bak
        state: absent
```

Inside `rescue`, `ansible_failed_task` holds the task that failed and `ansible_failed_result` its result, so you can log or report the reason. If the rescue tasks succeed, the host counts as **rescued**, not failed: the recap shows `rescued=1` and the play continues for that host. If a rescue task fails too, the host fails.

## Controlling how failures spread


`max_fail_percentage` works together with `serial`, which runs a play on a batch of hosts at a time, for rolling updates. With `serial: 4` and `max_fail_percentage: 25`, the play stops if two or more hosts in a batch of four fail, so a bad release never reaches the rest of the fleet. You'll see this pattern again when you do rolling updates behind a load balancer.
| Keyword | Effect |
|---|---|
| `ignore_errors: true` | the task's failure is ignored and the host carries on; the recap counts it as `ignored` |
| `ignore_unreachable: true` | a host that can't be reached doesn't stop for this task |
| `any_errors_fatal: true` | any failure on any host stops the whole play for every host |
| `max_fail_percentage: 25` | the play stops when more than 25 percent of a batch fails |

Use `ignore_errors` rarely. It hides every failure of the task, including ones you didn't expect, and the next task then works with a bad result. `failed_when` is usually better, because it says exactly what counts as failure. `any_errors_fatal` suits tasks where hosts must stay in step, such as a database cluster: if one node fails to upgrade, stop the others before they do the same.

## Failing on purpose

`ansible.builtin.fail` stops a host with your message, and `ansible.builtin.assert` does it when a condition is false:

```yaml
- name: Stop if the target is wrong
  ansible.builtin.fail:
    msg: "This playbook only supports Rocky Linux 10, found {{ ansible_facts['distribution'] }}"
  when: ansible_facts['distribution'] != 'Rocky'
```

Clear failures early are much kinder than confusing ones halfway through.

## The first line of defence


Rescue also handles only task failures. A host that becomes unreachable in the middle of a block isn't rescued; it's counted as unreachable and dropped from the rest of the play, unless the task has `ignore_unreachable: true`.
Before reaching for blocks, make sure each task reports honestly: `changed_when` for commands, `failed_when` for return codes that aren't errors, and `validate` on templates. Many failures that people catch with `rescue` are better prevented by a task that knows what success looks like.

## Try it

1. Wrap a template task in a block with a rescue that restores a backup.
2. Make the block fail on purpose (for example a command that runs `false`) and check the recap shows `rescued=1`.
3. Add an `always` task that removes the backup, and confirm it runs in both cases.
4. Clean up: remove the failing task.

## Common mistakes

- `ignore_errors: true` on tasks that should fail loudly.
- A rescue that doesn't actually restore anything, so the host is marked rescued but broken.
- Expecting `rescue` to catch an unreachable host; it handles task failures.
- Forgetting that handlers notified inside a failed block may not run.

## Key terms

- **block**: a group of tasks sharing keywords.
- **rescue**: tasks that run when a task in the block fails.
- **always**: tasks that run whatever happened.
