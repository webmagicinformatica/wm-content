# Running playbooks safely: check mode, diff, limit, tags and verbosity

A playbook that works on your test servers can still surprise you in production: a different file already in place, a host you forgot was in the group, a variable with another value. `ansible-playbook` has options that let you find out what a run would do before it does it. Use them as a routine, not only when you're nervous.

## Step 1: does it parse?

```bash
ansible-playbook site.yml --syntax-check
```

This loads the playbook, its roles and included files, and reports YAML and structure errors. It doesn't contact any host. It won't catch a misspelled module argument or a wrong variable value, so it's a first gate, not a test.

## Step 2: what would it touch?

```bash
ansible-playbook site.yml --list-hosts
ansible-playbook site.yml --list-tasks
ansible-playbook site.yml --list-tags
```

`--list-hosts` shows which hosts each play would target after your inventory and `--limit` are applied. `--list-tasks` prints the task names in order. Both are instant and contact nothing.

## Step 3: check mode and diff mode

```bash
ansible-playbook site.yml --check --diff
```

**Check mode** (`--check`, `-C`) asks every module to report what it *would* change without changing it. The recap shows `changed` counts as usual, so you can see the size of the change. **Diff mode** (`--diff`, `-D`) shows the before and after of files and templates, line by line. Together they're the closest thing to a dry run.

Know the limits:

- Modules that support check mode predict their result. `command` and `shell` can't know what a command would do, so in check mode they're **skipped** (unless the task has `creates` or `removes`, which let Ansible predict).
- A later task that depends on an earlier change may fail in check mode, because the earlier change didn't happen. For example, starting a service whose package was only "would be installed".
- Two task keywords control this per task: `check_mode: false` makes a task run for real even in check mode (useful for a harmless lookup whose result later tasks need), and `check_mode: true` makes a task always run in check mode. `diff: false` hides the diff for a task that handles secrets.

## Narrowing the run

| Option | Effect |
|---|---|
| `--limit web1` / `-l` | only these hosts (any host pattern) |
| `--tags nginx` / `--skip-tags slow` | only, or except, tasks with these tags |
| `--start-at-task "The home page is in place"` | begin at this task name, skipping earlier tasks |
| `--step` | ask before each task: (y)es, (n)o, (c)ontinue |
| `-e "http_port=8080"` | extra variables, with the highest precedence of all |
| `-f 20` | number of forks for this run |

A sensible production habit is to roll out to one host first: `--limit web1`, check the result, then run against the whole group.

`-e` also accepts a file: `-e @vars/release.yml`. Because extra variables override everything, use them for one-off values such as a version number, not as a replacement for inventory variables.

## Seeing more


To print a value while you work, use the `ansible.builtin.debug` module:

```yaml
- name: Show the port this host will use
  ansible.builtin.debug:
    var: http_port
```

`msg:` prints a sentence instead, and `verbosity: 1` keeps a debug task quiet unless you run with `-v`. With `result_format = yaml` under `[defaults]` in `ansible.cfg` (the default callback's option), results print as readable YAML rather than one long JSON line.

When some hosts fail, you can rerun only those: list them with `--limit` (several hosts separated by commas), or turn on `retry_files_enabled = true` in `ansible.cfg`, which writes the failed hosts to a `site.retry` file that you pass back as `--limit @site.retry`. Retry files are off by default.
Add `-v` to print each task's result, `-vv` for task paths and more detail, `-vvv` for connection details. Since ansible-core 2.22, `-vvv` no longer prints raw module output, and secrets are masked in results, so verbose logs are safer to share. `-vvvv` adds connection-plugin debugging, handy for SSH trouble.

## A safe routine

1. `--syntax-check`
2. `--list-hosts` to confirm the targets
3. `--check --diff --limit <one host>` and read the diff
4. Run for real on that host, then on the rest
5. Run again and confirm `changed=0`

## Try it

1. Change the content of a file your playbook writes.
2. Run `ansible-playbook site.yml --check --diff` and read the diff. Confirm the file on the server is unchanged.
3. Run with `--limit` on one host, then without it.
4. Try `--step` and answer `n` for one task.
5. Clean up: put the original content back and run the playbook once more.

## Common mistakes

- Treating a passing `--syntax-check` as proof the playbook works.
- Trusting a check-mode run that skipped every `command` task.
- Forgetting `--limit` was in your shell history and running against one host when you meant all of them, or the reverse.
- Putting permanent settings in `-e`, where they silently override inventory values.

## Key terms

- **Check mode**: a run where modules report changes without making them.
- **Diff mode**: shows file changes as before-and-after lines.
- **Extra variables**: values passed with `-e`, highest precedence.
