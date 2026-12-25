# Production checklist and next steps

You've gone from a first ad hoc command to roles, Vault, dynamic inventory, rolling updates, execution environments, tests, pipelines and events. This lesson turns all of it into a checklist you can hold any Ansible project against, then points to the skills worth learning next. Use it like a pilot's pre-flight checklist: short, boring, and the reason nothing important gets missed.

## 1. Structure

- [ ] One Git repository per automation project, with a README that says how to run it.
- [ ] Inventories per environment (`inventory/staging/`, `inventory/production/`), with `group_vars/` and `host_vars/` beside them.
- [ ] Roles for everything reusable; playbooks that mostly list roles.
- [ ] `collections/requirements.yml` with version ranges.
- [ ] `ansible.cfg` and `ansible-navigator.yml` in the repository, so every run uses the same settings.

## 2. Quality

- [ ] Full module names (FQCNs) and a name on every task.
- [ ] Idempotent tasks: `changed_when` on commands, modules instead of shell where one exists.
- [ ] ansible-lint at the `production` profile, and yamllint.
- [ ] Molecule tests for each role, including the idempotence stage.
- [ ] CI on every pull request, and pre-commit hooks locally.

## 3. Safety

- [ ] Secrets in Vault or an external secret store, never in plain text; `no_log` on tasks that handle them.
- [ ] `--check --diff` before changes to production.
- [ ] `serial`, `max_fail_percentage` and health checks for anything that touches many servers.
- [ ] Approval before production runs.
- [ ] A rollback plan: the previous version in Git, and a playbook that can apply it.

## 4. Repeatability

- [ ] Pinned ansible-core and tools (`requirements.txt`), pinned collections, and a tagged execution environment.
- [ ] One way to run: ansible-navigator with your EE, a pipeline, or a controller, not a mix of laptops.
- [ ] Everything needed to rebuild from scratch is in the repository; nothing exists only on a server.

## 5. Observability

- [ ] Run logs kept somewhere searchable: navigator artifacts, CI logs or controller job output.
- [ ] `profile_tasks` or `timer` callbacks when runs feel slow.
- [ ] Notifications when scheduled or event-driven runs fail.

## The capstone

The final test of all five groups is simple: **destroy the servers, recreate them, and deploy everything with one command**. If one `ansible-playbook site.yml` takes fresh machines all the way to a working service, and a second run reports `changed=0`, your automation really describes your system. If it needs a manual step, that step is the next thing to automate. The capstone lab does exactly this with the lab fleet.

## Where to go next

| Direction | Start with |
|---|---|
| Cloud | `amazon.aws`, `azure.azcollection`, `google.cloud`: provision and configure cloud resources, with cloud inventory plugins |
| Network | `ansible.netcommon` and vendor collections such as `cisco.ios` and `arista.eos`: configure switches and routers |
| Windows | `ansible.windows` and `microsoft.ad` over WinRM or SSH |
| Provisioning | Terraform or OpenTofu to create infrastructure, Ansible to configure it |
| Certification | Red Hat Certified Engineer (EX294), a hands-on exam built on Ansible |
| Platform | Ansible Automation Platform or AWX for teams, and Event-Driven Ansible |

Terraform and Ansible work well together: Terraform is best at creating and tracking infrastructure, Ansible at configuring what runs on it. A common pattern is Terraform creating servers with tags, and Ansible's cloud inventory plugin finding them by those tags.

## Keep learning

- Read the porting guide for each new ansible-core release, and run ansible-lint after upgrading.
- Read good roles and collections on GitHub and Galaxy to learn patterns.
- Automate one real, boring task at work each week.

## Key terms

- **Capstone**: rebuilding from nothing to a working system with one command.
- **Pre-flight checklist**: a short list run before every important change.
