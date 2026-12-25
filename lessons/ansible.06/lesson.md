# ansible.cfg: where configuration comes from and the settings that matter

A playbook works perfectly on your laptop and fails in a teammate's terminal with "no hosts matched". Nine times out of ten, the two of you are using different configuration files, and one of them doesn't point at the inventory. Knowing where Ansible's settings come from fixes this in seconds.

## The search order

Ansible uses **the first** configuration file it finds, in this order, and ignores the rest:

1. The file named by the **`ANSIBLE_CONFIG`** environment variable.
2. **`ansible.cfg` in the current directory.**
3. `~/.ansible.cfg` in your home directory.
4. `/etc/ansible/ansible.cfg`.

Files are not merged. For safety, Ansible ignores an `ansible.cfg` in a current directory that is world-writable (anyone could plant settings there).

The normal choice is a project file: `ansible.cfg` at the root of the repository, committed with the playbooks, so everyone who runs from that folder gets the same settings. `ansible --version` shows which file is in use on its `config file` line.

Because files are never merged, a setting in `~/.ansible.cfg` disappears as soon as you run from a folder that has its own `ansible.cfg`. That surprises people who keep personal settings in their home directory. Put everything a project needs in the project file, and keep personal preferences out of shared runs.

## A typical project file

```ini
[defaults]
inventory = inventory/
remote_user = ansible
forks = 10
roles_path = roles
collections_path = collections
interpreter_python = auto_silent
stdout_callback = ansible.builtin.default
result_format = yaml

[privilege_escalation]
become = false
become_method = sudo
```

| Setting | What it does |
|---|---|
| `inventory` | default inventory file or folder, so you can drop `-i` |
| `remote_user` | user to log in as |
| `forks` | how many hosts to work on at once (default 5) |
| `host_key_checking` | check SSH host keys (keep it on for real servers) |
| `roles_path`, `collections_path` | where to find roles and collections |
| `interpreter_python` | how to find Python on hosts; `auto_silent` hides the discovery warning |
| `result_format = yaml` | print task results in playbook output as YAML instead of JSON (an option of the default callback) |
| `become`, `become_method`, `become_user` | privilege escalation defaults |

Relative paths in the file are resolved from the file's own folder, so the project works wherever it's checked out.

## Other sources and precedence

Almost every setting can also come from an **environment variable**, and some from a **play keyword** or a **command-line option**:

| Source | Example |
|---|---|
| `ansible.cfg` | `forks = 10` |
| environment variable | `ANSIBLE_FORKS=20` |
| command-line option | `-f 30` / `--forks 30` |

The command line beats environment variables, which beat the configuration file. Play keywords (such as `become: true`) beat configuration too. Use the file for team defaults and the command line for one-off runs.

## ansible-config

```bash
ansible-config dump --only-changed       # settings that differ from the defaults, and where each comes from
ansible-config list                      # every setting with description, default, env var and ini key
ansible-config init --disabled -t all > ansible.cfg.example   # a full commented file
ansible-config view                      # the file in use
```

`dump --only-changed` is the quickest way to answer "what is Ansible actually using?". Since ansible-core 2.22, ansible-config looks at plugin settings by default too, so sections such as `[ssh_connection]` are checked rather than reported as unknown.

When something behaves strangely, run `ansible-config dump --only-changed` from the same folder and with the same environment as the failing command. Each line names the setting, where it came from in brackets, and the value, so you can see straight away whether a file, an environment variable or a default is in charge.

## Keep secrets out

`ansible.cfg` is committed with your project. Never put passwords or tokens in it. Point at a vault password file outside the repository, or use environment variables set by your CI system.

## Try it

1. In a project folder, create `ansible.cfg` with `[defaults]` and `forks = 7`.
2. Run `ansible-config dump --only-changed -t base` (`-t base` skips plugin settings and the harmless deprecation warnings some callback plugins print): it shows `DEFAULT_FORKS(...ansible.cfg) = 7`.
3. Run `ANSIBLE_FORKS=12 ansible-config dump --only-changed -t base` and see the environment win.
4. Change to another folder and run `ansible --version`: the config file line no longer shows your project file.
5. Clean up: delete the test `ansible.cfg`.

## Common mistakes

- Running from a different folder, so the project's `ansible.cfg` isn't found.
- Expecting `~/.ansible.cfg` and a project file to merge; only one file is used.
- Turning `host_key_checking` off everywhere because a lab needed it.
- Copying a huge example file into a project; keep only the settings you change.

## Key terms

- **ansible.cfg**: Ansible's INI configuration file.
- **ANSIBLE_CONFIG**: environment variable that names the file to use.
- **ansible-config**: command that shows, lists and generates configuration.
