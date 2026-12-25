# YAML for Ansible: mappings, lists, strings and the traps

The first playbook most people write fails before Ansible runs a single task, with an error about a mapping or an indentation. The playbook was fine in spirit; the YAML wasn't. Ten minutes on the rules of YAML saves hours of confusion later.

## Indentation is structure

YAML uses indentation to show what belongs to what. Two rules:

- **Spaces only, never tabs.** A tab is an error.
- Each level is indented consistently. Ansible content uses **two spaces** per level by convention.

Moving a line one level left or right changes its meaning: it now belongs to a different parent.

Most editors can help. Set your editor to insert two spaces when you press Tab, show whitespace, and use an extension that understands YAML, such as the Ansible extension in VS Code, which underlines bad indentation as you type. Ansible itself doesn't care whether you indent by two or four spaces, as long as items at the same level line up exactly; two is the common convention in Ansible projects and the one the linter expects.

## Two building blocks

A **mapping** is a set of `key: value` pairs (a dictionary). A **list** (sequence) is a set of items, each starting with `- `.

```yaml
server:              # a mapping...
  name: web1         # ...with three keys
  port: 80
  packages:          # a key whose value is a list
    - nginx
    - curl
```

A colon must be followed by a space (`name: web1`), and so must the dash of a list item.

## How a playbook nests them

```yaml
---
- name: Web servers          # the playbook is a LIST of plays
  hosts: web                 # each play is a MAPPING
  become: true
  tasks:                     # tasks is a LIST
    - name: nginx is installed          # each task is a MAPPING
      ansible.builtin.package:          # the module's arguments are a MAPPING
        name: nginx
        state: present
```

Read it from the outside in: a list of plays; each play a mapping with `hosts` and `tasks`; `tasks` a list; each task a mapping with `name` and one module; the module's arguments another mapping. `---` marks the start of a document and is optional; `#` starts a comment.

## Types: strings, numbers and booleans

YAML guesses the type of an unquoted value:

| You write | YAML reads |
|---|---|
| `port: 80` | the number 80 |
| `version: 1.10` | the number 1.1, not the string "1.10" |
| `enabled: true` | the boolean true |
| `answer: no` | the boolean false in older YAML rules, which Ansible accepts |
| `country: NO` | also false, not Norway |
| `version: "1.10"` | the string "1.10" |

Use `true` and `false` for booleans (ansible-lint's `yaml[truthy]` rule flags `yes`, `no`, `on` and `off`). **Quote values that only look like numbers or booleans**: version numbers, octal-looking modes such as `"0644"`, postcodes, country codes.

Booleans deserve one more word. YAML 1.1, which Ansible's parser follows, accepts `yes`, `no`, `on` and `off` as booleans as well as `true` and `false`. Older playbooks are full of `yes`. Today's convention, and the linter's default rule, is to write `true` and `false` only, so a reader never has to wonder whether a value is a word or a switch. Version numbers are the other classic surprise: `version: 1.10` is the number one point one, so quote it as `"1.10"` whenever it's really a label.

## Quoting rules you'll need

- A value that **starts with `{{`** must be quoted: `msg: "{{ greeting }}"`. Unquoted, YAML thinks it's a mapping.
- A value containing `: ` (colon and space) or starting with special characters (`*`, `&`, `!`, `%`, `@`, a backtick) needs quotes.
- Single quotes keep everything literal; double quotes allow escapes such as `\n`.

## Multi-line strings

```yaml
content: |
  line one
  line two
description: >
  These lines are folded
  into one long line.
```

`|` (literal) keeps the newlines: perfect for file contents and scripts. `>` (folded) joins the lines with spaces: good for long sentences.

## Catching mistakes early

- `ansible-playbook site.yml --syntax-check` parses the playbook without running it.
- **yamllint** checks YAML style and structure; **ansible-lint** checks Ansible practice and includes YAML rules.
- The **Ansible extension for VS Code** highlights errors as you type and completes module names and options.

When a playbook won't load, read the error from the bottom up. Ansible prints the file, the line and the column where the parser gave up, and usually shows the offending line with a caret under it. The real mistake is often a line or two above the one it points at: an unclosed quote, a missing colon, or a list item that's indented one space too far.

## Try it

1. Save the playbook example above as `yaml-test.yml`.
2. Run `ansible-playbook yaml-test.yml --syntax-check`: it reports `playbook: yaml-test.yml`.
3. Replace two spaces before `hosts` with a tab and run the check again: read the error.
4. Change `name: nginx` to `name: {{ pkg }}` without quotes and check again.
5. Clean up: delete `yaml-test.yml`.

## Common mistakes

- Mixing tabs and spaces, often from a copy and paste.
- An unquoted `{{ var }}` at the start of a value.
- `mode: 644` without quotes or a leading zero: YAML reads the decimal number 644, which is not the permission 0644 you meant.
- A missing space after a colon or a dash.

## Key terms

- **Mapping**: `key: value` pairs.
- **List (sequence)**: items starting with `- `.
- **Literal block (`|`) / folded block (`>`)**: multi-line strings.
