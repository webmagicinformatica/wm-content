# Shared Ansible lessons (wave 10: CB47 Ansible: Zero to Pro)

Wave 10 (25 Dec 2026) builds **Ansible: Zero to Pro** (`ansible-for-beginners`, CB47). Its lessons are the shared
`ansible.*` family, so other courses (DevOps, platform engineering, SRE, an RHCE-style course) can list them instead of
writing their own (one lesson, one video, many courses: README "One lesson, many courses").

**Rule:** before writing a new Ansible lesson, look here and in `lessons/` on `main`. If a key fits, list it in your
course instead of writing a new one. If you need a shared Ansible lesson that isn't here, take the next free number,
add a row here in the same pull request, and merge it to `main` early. Shared lessons are course-neutral: no course
name, no "in this course", no "in the lab"; exam traps (RHCE EX294) go in the reading text's tips.

| Family | Owner (writes it) | Scope |
|---|---|---|
| `ansible.*` | CB47 Ansible: Zero to Pro | ansible-core and the Ansible package, inventory and configuration, modules and ad hoc commands, playbooks, variables, facts and templates, task control, roles and collections, Vault and privilege, dynamic inventory, rolling updates and performance, execution environments, ansible-navigator and ansible-builder, ansible-lint, Molecule and CI, AWX and Ansible Automation Platform, Event-Driven Ansible |

Reused as written by CB47: `core-iac.02` (declarative vs imperative), `core-linux.10` (SSH), `core-security.06` (secrets).

**Facts checked on 25 Dec 2026** (PyPI, the ansible/ansible changelogs, docs.ansible.com, the AWX repository, Red Hat
release notes): ansible-core **2.22.1** (30 Nov 2026; Python 3.13+ on the control node), Ansible community package
**15.1.0** (1 Dec 2026). 2.22: automatic secret masking, `no_log` in argument specs, no `invocation` key by default.
2.21: register projections, `_task` in conditionals, Galaxy honours `requires_ansible`, paramiko removed, `apt_key` and
`apt_repository` deprecated. 2.20: `INJECT_FACTS_AS_VARS` deprecated (use `ansible_facts[...]`; default flips in 2.24),
`validate_argspec` tech preview. 2.19: templating overhaul (boolean conditionals). Tools: ansible-navigator 26.11.1,
ansible-builder 3.2.0, ansible-lint 26.11.1, Molecule 26.12.0, ansible-creator 26.12.0, ansible-rulebook 1.3.2. AWX:
releases paused since 24.6.1 (Jul 2024). Red Hat Ansible Automation Platform 2.7 GA (Jun 2026).

| Key | Title | Minutes | Status |
|---|---|---|---|
| `ansible.01` | How Ansible works: control node, managed nodes and agentless SSH | 7 | written |
| `ansible.02` | Ansible in 2026: ansible-core, the Ansible package, collections and the tools | 6 | written |
| `ansible.03` | Installing Ansible: pipx, pip, packages and checking your setup | 6 | written |
| `ansible.04` | Inventory: hosts, groups, patterns and INI or YAML | 7 | written |
| `ansible.05` | Inventory variables: host_vars, group_vars and connection variables | 6 | written |
| `ansible.06` | ansible.cfg: where configuration comes from and the settings that matter | 6 | written |
| `ansible.07` | Modules: the unit of work, FQCNs, idempotency and ansible-doc | 7 | written |
| `ansible.08` | Ad hoc commands: quick tasks, become and parallel runs | 6 | written |
| `ansible.09` | Essential modules: packages, services, files, users and commands | 7 | written |
| `ansible.10` | YAML for Ansible: mappings, lists, strings and the traps | 6 | written |
| `ansible.11` | Your first playbook: plays, tasks, hosts and become | 7 | written |
| `ansible.12` | Running playbooks safely: check mode, diff, limit, tags and verbosity | 6 | written |
| `ansible.13` | Idempotency in practice: changed_when, failed_when and safe commands | 6 | written |
| `ansible.14` | Variables: where to define them and how precedence works | 7 | written |
| `ansible.15` | Facts: gathering, ansible_facts, custom facts and caching | 6 | written |
| `ansible.16` | register, debug and set_fact: working with results | 6 | written |
| `ansible.17` | Jinja2 templates: expressions, filters, tests and the template module | 7 | written |
| `ansible.18` | Conditionals with when: facts, variables and results | 6 | written |
| `ansible.19` | Loops: loop, loop_control, dictionaries and lookups | 6 | written |
| `ansible.20` | Handlers: restart only when something changed | 6 | written |
| `ansible.21` | Handling errors: blocks, rescue, always and failure control | 6 | written |
| `ansible.22` | Reusing tasks: import vs include, and tags | 6 | written |
| `ansible.23` | Roles: structure, defaults vs vars and using roles | 7 | written |
| `ansible.24` | Writing good roles: argument specs, dependencies and handlers | 6 | written |
| `ansible.25` | Collections and Ansible Galaxy: install, pin and use content | 7 | written |
| `ansible.26` | Ansible Vault: encrypt files and values, vault IDs and password files | 7 | written |
| `ansible.27` | Keeping secrets out of output and logs: no_log, masking and secret stores | 6 | written |
| `ansible.28` | Privilege escalation: become methods, users and safe sudo | 5 | written |
| `ansible.29` | Dynamic inventory: inventory plugins and constructed groups | 7 | written |
| `ansible.30` | Rolling updates: serial, failure limits, delegate_to and run_once | 7 | written |
| `ansible.31` | Performance: forks, strategies, pipelining, async and fact caching | 6 | written |
| `ansible.32` | Execution environments: Ansible in a container | 6 | written |
| `ansible.33` | ansible-navigator: run, explore and replay playbooks | 6 | written |
| `ansible.34` | Building your own execution environment with ansible-builder | 6 | written |
| `ansible.35` | ansible-lint: profiles, rules and fixing findings | 6 | written |
| `ansible.36` | Testing roles with Molecule | 7 | written |
| `ansible.37` | Ansible in CI/CD: lint, test and deploy from a pipeline | 6 | written |
| `ansible.38` | AWX and Red Hat Ansible Automation Platform: Ansible for teams | 6 | written |
| `ansible.39` | Event-Driven Ansible: rulebooks that react to events | 6 | written |
