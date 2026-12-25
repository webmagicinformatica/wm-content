# AWX and Red Hat Ansible Automation Platform: Ansible for teams

The command line is perfect for one person. When a whole team runs automation, new questions appear: who may run which playbook against production, where the SSH keys live, what ran last night and who started it, and how the help desk can restart a service without learning Ansible. A **controller** answers them. Think of it as a scheduling office for your automation: who may run what, when, with which keys, and a log of everything that happened.

## What a controller adds

- **A web UI and a REST API**: run playbooks from a browser, or from other tools through the API.
- **Schedules**: run a job every night or every Monday, without a cron job on someone's laptop.
- **Role-based access control (RBAC)**: a team can run the patch job on staging, but only admins on production.
- **Credentials**: SSH keys, vault passwords and cloud keys stored encrypted. People use them in jobs without ever seeing them.
- **Logs and audit**: every run's full output, who launched it, with which inventory and variables.
- **Surveys**: a short form in front of a job, such as "which service?", so non-experts can run it safely.
- **Notifications**: email, Slack or webhooks when a job fails or succeeds.

## The objects

| Object | What it is |
|---|---|
| Organization | A top-level group of teams, users and content |
| Project | A Git repository of playbooks, synced on demand or on a schedule |
| Inventory | Hosts and groups, static or from inventory sources such as cloud plugins |
| Credential | An encrypted secret: machine (SSH), vault, cloud, source control |
| Execution environment | The container image jobs run in, the same EEs you build |
| Job template | A playbook from a project, plus an inventory, credentials, an EE and options |
| Workflow | Job templates chained together, with branches on success or failure and approval steps |
| Schedule | When a job template or workflow runs automatically |

A **job template** is the heart of it: "run `site.yml` from the fleet project, against the production inventory, with the production SSH and vault credentials, in `fleet-ee:1.1`". People with access press **Launch**; nobody types a command.

## Red Hat Ansible Automation Platform 2.7

Red Hat's supported product, released in June 2026, bundles:

- **automation controller**, the controller described above;
- **private automation hub**, your own registry of certified and internal collections and EE images;
- **Event-Driven Ansible controller**, which runs rulebooks as a service;
- a unified **platform gateway**: one login, one UI and one API across all of them.

Since 2.5 the platform has one front door and one place for users and permissions. In 2.7 the containerized installer is the only way to install it on RHEL; an operator installs it on OpenShift. It's a paid subscription that includes support and certified content.

## AWX

**AWX** is the open-source upstream of automation controller: the same objects and ideas, run on Kubernetes with the AWX Operator. Its releases have been paused since July 2024 while the project is refactored into smaller services, so check the AWX project's current status before you choose it for something new. Existing installations keep working.

## Other options

- **Semaphore UI**: a lightweight open-source web UI for running playbooks, with schedules and access control.
- **Rundeck**: a general job runner that can run Ansible among other things.
- **A CI pipeline**: for many small teams, merge-to-deploy pipelines with protected environments are enough.

## Your content carries across

Playbooks, roles, collections, inventories and execution environments run the same on the command line, in CI and in a controller. Projects are your Git repositories, and EEs are the images you build with ansible-builder. Moving to a controller changes **who runs automation and how**, not what you write.

## Try it

1. List the playbooks your team runs by hand, and who runs each one.
2. For one of them, sketch a job template: project, inventory, credentials, EE and survey questions.
3. Decide which jobs need approval before production.

## Common mistakes

- Pasting secrets into job template variables instead of credentials.
- One giant job template with every option, instead of small focused ones.
- Editing playbooks in the controller rather than in Git.
- Giving everyone admin because RBAC felt like extra work.

## Key terms

- **Controller**: a service that runs Ansible jobs with a UI, API, RBAC, credentials and logs.
- **Job template**: a saved, launchable combination of playbook, inventory, credentials and EE.
- **Workflow**: job templates linked with success and failure paths and approvals.
