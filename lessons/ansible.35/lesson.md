# ansible-lint: profiles, rules and fixing findings

A playbook can run perfectly and still be hard to read, use deprecated syntax, or hide a bug that only shows up on the second run. **ansible-lint** reads your playbooks, roles and collections and reports those problems before anyone else does. It's a spell checker for automation: it catches mistakes and odd style before anyone else reads your work.

## Running it

```bash
ansible-lint                 # the whole project
ansible-lint site.yml roles/nginx
```

Each finding names a **rule**, sometimes with a sub-rule in brackets, the file and line, and a short message:

```text
name[casing]: All names should start with an uppercase letter.
tasks/cron_Debian.yml:2:9 Task/Handler: cron is installed
```

At the end, a summary counts findings per rule and says which profile the project currently meets.

The first run on an older project can list dozens of findings. Don't be put off: most are small, many share a cause, such as placeholder text left by `ansible-galaxy role init`, and `--fix` deals with a large share of the rest. Work rule by rule rather than file by file.


## Profiles

Rules are grouped into **profiles**, each adding to the one before:

| Profile | Adds |
|---|---|
| `min` | errors that stop Ansible loading the file |
| `basic` | style and idioms: names, YAML formatting, deprecated syntax |
| `moderate` | clearer names and module use |
| `safety` | risky practices such as `state: latest` |
| `shared` | what's needed to publish content for others |
| `production` | everything, for content you run in production |

Start where your project is and move up. A new project can aim for `production` from day one.

## Rules you'll meet often

- **fqcn**: use full names such as `ansible.builtin.copy`, not `copy`.
- **name**: every play and task has a name (`name[missing]`), starting with a capital letter (`name[casing]`).
- **no-changed-when**: a `command` or `shell` task needs `changed_when`, so it doesn't report `changed` every run.
- **risky-shell-pipe**: a shell pipeline needs `set -o pipefail`, or a failure in the middle goes unnoticed.
- **yaml**: formatting, such as `yaml[truthy]` for `yes` instead of `true`, and `yaml[comments]` for a missing space after `#`.
- **var-naming**: variable names in lower case, and prefixed with the role name inside a role.
- **no-free-form**: `ansible.builtin.command: cmd=...` style arguments become a proper mapping.
- **package-latest**: `state: latest` makes runs unpredictable; pin versions or use `present`.
- **meta-incorrect** and **schema**: placeholder values left in a role's `meta/main.yml`.

## Configuration

A `.ansible-lint` file in the project root sets the profile and scope:

```yaml
---
profile: production
exclude_paths:
  - .artifacts/
  - collections/
skip_list: []      # rules to ignore completely
warn_list: []      # rules to report without failing
```

Prefer fixing over skipping. `warn_list` is useful while you work through a backlog of findings.

## Fixing findings

```bash
ansible-lint --fix
```

`--fix` rewrites what it safely can: full module names, name casing, YAML formatting such as document starts, quoting and comment spacing. Review the changes with `git diff` before you commit. The rest you fix by hand.

## Justified exceptions

Sometimes a rule doesn't fit, and you have a reason. Add a `noqa` comment on the line, with the rule and the reason:

```yaml
- name: OpenSSL is at the newest version from the distribution
  ansible.builtin.package:
    name: openssl
    state: latest  # noqa: package-latest  Urgent fixes must not wait for a version bump.
```

Each `noqa` is a decision someone can review. A project full of them has stopped using the linter.

## Everywhere you edit

- The **Ansible extension for VS Code** runs ansible-lint as you type and underlines findings.
- **pre-commit** runs it, and `yamllint`, before every commit, so findings never reach the repository.
- **CI** runs it on every pull request, which the CI lesson covers.

## Try it

1. Run `ansible-lint` on a project and note the last profile it meets.
2. Run `ansible-lint --fix` and read the `git diff`.
3. Add a `.ansible-lint` with the next profile up and fix what it finds.

## Common mistakes

- Skipping rules instead of fixing them.
- A `noqa` without a reason.
- Running `--fix` and committing without reading the diff.
- Linting generated folders such as installed collections.

## Key terms

- **Rule**: one check, such as `fqcn` or `no-changed-when`.
- **Profile**: a named set of rules, from `min` to `production`.
- **noqa**: a comment that accepts one finding on one line.
