# Your first playbook: plays, tasks, hosts and become

Ad hoc commands are great for questions, but a web server needs several steps in the right order: install the software, put the content in place, start the service, make sure it comes back after a reboot. You want those steps written down, reviewed and repeatable. That's a **playbook**.

## The structure

A playbook is a YAML file containing a list of **plays**. A play maps a set of **hosts** to a list of **tasks**. Each task calls one **module**.

```yaml
---
- name: Configure web servers
  hosts: web
  become: true
  tasks:
    - name: nginx is installed
      ansible.builtin.package:
        name: nginx
        state: present

    - name: The home page is in place
      ansible.builtin.copy:
        content: "Hello from {{ inventory_hostname }}\n"
        dest: /var/www/html/index.html
        mode: "0644"

    - name: nginx is running and starts at boot
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true
```

## Play keywords

| Keyword | Meaning |
|---|---|
| `name` | a description shown in the output; always set it |
| `hosts` | the pattern of hosts this play targets |
| `become` | run tasks with privilege escalation (sudo by default) |
| `gather_facts` | collect facts about each host first (default `true`) |
| `vars` | variables for this play |
| `tasks` | the ordered list of tasks |
| `handlers` | tasks that run only when notified |

## Task anatomy


Use the fully qualified collection name (FQCN), such as `ansible.builtin.copy`, rather than the short name `copy`. Short names still work for built-in modules, but the full name says exactly which collection provides the module, avoids clashes when two collections ship a module with the same name, and is what the linter expects. Every example here uses full names.
Each task has a `name` that says what should be true afterwards ("nginx is installed" reads better than "install nginx"), exactly one module with its arguments, and optional keywords such as `when`, `loop`, `notify`, `tags`, `become` and `register`. `{{ inventory_hostname }}` is a built-in variable: the host's name in the inventory.

## How a play runs


Facts take a few seconds per host to collect. If a play doesn't use any facts, set `gather_facts: false` to make it start faster. A play can also set `serial` to work through hosts in batches rather than all at once, which matters for rolling updates.
- Facts are gathered first (the `Gathering Facts` task), unless `gather_facts: false`.
- Tasks run **in order**. Each task runs on all targeted hosts (up to `forks` at a time) before the next task starts. This is the default **linear strategy**.
- If a task **fails** on a host, Ansible stops running further tasks on that host; the other hosts carry on.
- `become` can be set at play level, as above, or on a single task. `become_user` picks a user other than root.

## Running it and reading the output

```bash
ansible-playbook site.yml
```

```text
PLAY [Configure web servers] **************************************

TASK [Gathering Facts] ********************************************
ok: [web1]
ok: [web2]

TASK [nginx is installed] *****************************************
changed: [web1]
changed: [web2]
...
PLAY RECAP ********************************************************
web1 : ok=4  changed=3  unreachable=0  failed=0  skipped=0  rescued=0  ignored=0
web2 : ok=4  changed=3  unreachable=0  failed=0  skipped=0  rescued=0  ignored=0
```

The **PLAY RECAP** counts results per host: `ok` includes changed tasks, `changed` is how many made a change, and `failed` and `unreachable` should be zero. Ansible's exit code is non-zero when any host failed or was unreachable, which pipelines rely on.

## The second run


If a task reports `changed` on every run, something is wrong with it: maybe it uses `command` without a guard, writes a file whose content includes a timestamp, or restarts a service unconditionally. Fix those before you rely on the playbook, because a recap full of changes hides the one change that matters. The tools for this are check mode, diff mode, and conditions that tell Ansible when a command really changed something.
Run the same playbook again. Every task now reports `ok`, and the recap says `changed=0`. That is idempotency you can see, and it's the first test of any playbook.

## Several plays

One playbook can configure different groups in turn:

```yaml
- name: Configure web servers
  hosts: web
  become: true
  tasks: []        # ...

- name: Configure the database server
  hosts: db
  become: true
  tasks: []        # ...
```

Plays run one after another, top to bottom.

## Try it

1. Save the playbook above as `site.yml` next to an inventory with a `web` group.
2. Run `ansible-playbook site.yml --syntax-check`, then `ansible-playbook site.yml`.
3. Read the recap, then run it again and confirm `changed=0`.
4. Open the page with `curl http://<a web server>/`.
5. Clean up: remove nginx with the package module and `state: absent` if you don't want to keep it.

## Common mistakes

- Forgetting `become: true`, so package and service tasks fail with permission errors.
- Task names that describe actions ("run apt") instead of results.
- Expecting tasks to run host by host; each task finishes everywhere before the next starts.
- Using `state: restarted` to "make sure" a service runs: it restarts every time.

## Key terms

- **Playbook**: a YAML file with one or more plays.
- **Play**: hosts plus the tasks to run on them.
- **Task**: one module call with a name.
- **PLAY RECAP**: the per-host summary at the end of a run.
