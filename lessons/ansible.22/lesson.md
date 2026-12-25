# Reusing tasks: import vs include, and tags

A playbook that configures a web tier, a database and monitoring soon reaches hundreds of lines. Splitting it into files makes each piece easier to read, review and reuse. Ansible has two ways to pull in a file, **import** and **include**, and the difference between them explains most surprises people meet. **Tags** then let you run only part of a big playbook.

## Static imports

`import_tasks` and `import_playbook` are **static**: Ansible reads the file when it parses the playbook, before anything runs, as if you had pasted its contents in place. Think of printing a chapter into the book before anyone reads it.

```yaml
# site.yml
- ansible.builtin.import_playbook: web.yml
- ansible.builtin.import_playbook: db.yml
```

```yaml
# inside a play
tasks:
  - name: Web server tasks
    ansible.builtin.import_tasks: tasks/web.yml
```

Because every task is known in advance, `--list-tasks`, `--list-tags` and `--start-at-task` see them all. Keywords on an import (`when`, `tags`, `become`) are **copied to each task inside**. The file name can't depend on a fact or a registered result, because those don't exist yet when the playbook is parsed.

## Dynamic includes

`include_tasks`, `include_role` and `include_vars` are **dynamic**: the file is read only when the run reaches that line, like a note saying "now read the appendix" that you only follow when you get there.

```yaml
- name: OS-specific tasks
  ansible.builtin.include_tasks: "tasks/{{ ansible_facts['os_family'] }}.yml"

- name: One set of tasks per site
  ansible.builtin.include_tasks: tasks/site.yml
  loop: "{{ sites }}"
  loop_control:
    loop_var: site
```

Includes can use facts and variables in the file name, and they can loop. The price: tasks inside an include are invisible to `--list-tasks` until the run reaches them, and keywords on the include apply to the **include itself**, not to the tasks inside. A `when` on an include decides once whether to include the file. To pass keywords such as `tags` or `become` down to the included tasks, use `apply`:

```yaml
- name: Database tasks
  ansible.builtin.include_tasks:
    file: tasks/db.yml
    apply:
      tags: [db]
      become: true
  tags: [db]
```

## Choosing

| Need | Use |
|---|---|
| fixed structure, visible to `--list-tasks` and tags | `import_tasks`, `import_playbook` |
| file name from a fact or variable | `include_tasks` |
| repeat a group of tasks with `loop` | `include_tasks` |
| decide at run time whether to run a role | `include_role` |

A good default is import for structure and include for decisions made at run time.

## Tags

A tag is a label on a task, block, role, import or play. Then:

```bash
ansible-playbook site.yml --list-tags
ansible-playbook site.yml --tags web_config
ansible-playbook site.yml --skip-tags slow
ansible-playbook site.yml --tags web_config --list-tasks
```

`--tags` runs only the tagged tasks; `--skip-tags` runs everything except them. Combine either with `--list-tasks` to see what would run before you run it. Tags on a block, play or import are inherited by every task inside.

Name tags after what they select, such as `web_config`, `packages` or `users`, not after when you happen to run them. A handful of well-chosen tags is more useful than one per task. Remember that `--tags` skips every untagged task, so a tagged task that depends on a variable set by an untagged task can fail when run on its own; tag that setup task `always`.

## Special tags

- `always`: the task runs even when you select other tags, unless you skip it by name with `--skip-tags always`. Good for fact gathering or loading variables that every part needs.
- `never`: the task runs only when you ask for one of its other tags explicitly, as in `tags: [never, debug]`. Good for dangerous or noisy tasks such as a database reset.
- `--tags tagged` runs only tasks with at least one tag, and `--tags untagged` only tasks with none.

## A layout that scales

```text
site.yml          # imports web.yml and db.yml
web.yml           # play for the web group
db.yml            # play for the db group
tasks/
  web_config.yml
  web_content.yml
```

`ansible-playbook site.yml` configures everything; `ansible-playbook web.yml` only the web tier; and tags slice across both. Roles take this idea further, packaging tasks, templates, variables and handlers together.

## Try it

1. Move the web play into `web.yml` and the database play into `db.yml`, and make `site.yml` import both.
2. Tag the configuration tasks `web_config` and list the tags.
3. Run with `--tags web_config --list-tasks`, then for real.
4. Clean up: nothing to remove; keep the new layout.

## Common mistakes

- Putting `when` on an include and expecting each inner task to check it.
- Tagging an `include_tasks` without `apply`, so the inner tasks don't get the tag.
- Using a variable from a registered result in an `import_tasks` file name.
- Forgetting that `--tags` skips untagged tasks, including ones a tagged task depends on.

## Key terms

- **Import**: static, read when the playbook is parsed.
- **Include**: dynamic, read when the run reaches it.
- **Tag**: a label used to select or skip tasks.
