# Start here: what Ansible does and how you will learn it

Picture a Monday morning: a security fix has to go onto every web server before lunch. One person logs in to the first server, edits a file, restarts a service, then moves to the next. By server twelve, a step gets missed. Nobody knows which servers are really up to date.

**Configuration management** fixes this. You describe the state you want once (this package installed, this file with this content, this service running) and a tool applies it to every server, the same way, every time. **Ansible** is one of the most widely used configuration management tools.

## What Ansible does

- It connects to servers over **SSH** (and to Windows, network devices and clouds in their own ways). Nothing needs to be installed or kept running on the servers: Ansible is **agentless**.
- You describe work in **playbooks**, readable YAML files that anyone on the team can review in a pull request.
- Its **modules** check before they change anything, so running a playbook again is safe. That is called **idempotency**.
- It scales from one server to thousands, and from a laptop to CI pipelines and automation platforms.

What Ansible is not: it is not mainly a tool for creating cloud infrastructure (that is the job of provisioning tools such as Terraform, though Ansible can call cloud APIs), and it doesn't watch your servers between runs unless you schedule it or wire it to events.

## The versions taught

| Component | Version (December 2026) |
|---|---|
| ansible-core (the engine) | 2.22 |
| Ansible community package (engine plus collections) | 15 |
| ansible-navigator, ansible-lint, Molecule | 26.x |

You will learn current practice: fully qualified module names (`ansible.builtin.copy`), collections, `ansible_facts[...]` for facts, the stricter templating rules of recent versions, and running Ansible inside **execution environments**.

## The path

1. How Ansible works and where it fits.
2. Installing Ansible, inventories and configuration.
3. Modules and ad hoc commands.
4. Playbooks.
5. Variables, facts and Jinja2 templates.
6. Conditionals, loops, handlers and error handling.
7. Roles and collections.
8. Secrets with Ansible Vault, and privilege escalation.
9. Dynamic inventory, rolling updates and performance.
10. Execution environments with ansible-navigator and ansible-builder.
11. ansible-lint, Molecule and CI pipelines.
12. Ansible in production: AWX, Ansible Automation Platform and Event-Driven Ansible.

## The labs

The labs run in a **GitHub Codespace**: a Linux machine in your browser, from your own private repository `ansible-lab`. The Codespace is your **control node**. Your **managed nodes** are Docker containers that behave like real servers, each with SSH and systemd:

| Node | Operating system | Role |
|---|---|---|
| web1, web2 | Ubuntu 24.04 | nginx web servers |
| db1 | Rocky Linux 10 | MariaDB database |
| lb1 (added later) | Ubuntu 24.04 | HAProxy load balancer |

You need a free GitHub account and a browser; no cloud account and no card. Personal GitHub accounts get a monthly free Codespaces allowance; stop the Codespace when you take a break.

Lab by lab you grow one project: a first ping, then playbooks, templates and handlers, then tested roles with pinned collections, encrypted secrets, a dynamic inventory, a zero-downtime rolling update behind the load balancer, execution environments, a CI pipeline and finally an event-driven fix.

## How to study

- Watch the lesson, then read the notes: they hold the commands and details.
- Do the lab while it is fresh. Type the commands rather than pasting them all at once.
- Run every playbook twice. The second run should report no changes; if it doesn't, find out why.
- Break things on purpose: a wrong indentation, a stopped service. Reading Ansible's error messages is a skill.
- Take the quiz at the end of each section.

## Common mistakes

- Skipping the first lab. Every later lab continues in the same repository and fleet.
- Copying old examples from the internet that use short module names and `yes`/`no` booleans; they still work in places but aren't current practice.
- Treating a playbook that reports `changed` on every run as finished.

## Key terms

- **Configuration management**: describing the wanted state of systems and applying it automatically.
- **Control node**: the machine where Ansible runs (your Codespace).
- **Managed node**: a machine Ansible configures (the containers).
- **Playbook**: a YAML file of plays and tasks.
- **Idempotency**: running again changes nothing when the state is already right.
