# How Ansible works: control node, managed nodes and agentless SSH

You have twenty servers and one change to make on all of them. You could log in to each one, type the same commands and hope you never miss a step. Ansible does the same job from one machine, in parallel, the same way every time. To use it well, it helps to know exactly what happens when you press enter.

## The two kinds of machine

| Term | What it is |
|---|---|
| **Control node** | The machine where Ansible is installed and where you run it. Linux or macOS; on Windows, use WSL or a container. |
| **Managed node** | A server, device or service that Ansible configures. Also called a host. |

You can have one control node or several (a laptop, a CI runner, an automation server). Managed nodes can be Linux servers, Windows servers, network switches, or cloud APIs.

## Agentless: nothing to install on the servers

Ansible is **agentless**. Managed nodes don't run an Ansible service or daemon. Ansible connects in the same way you would:

- **SSH** for Linux and Unix servers (the default).
- **WinRM** or PowerShell remoting for Windows.
- **APIs** for network devices and clouds, where Ansible talks to the device or service from the control node.

For most modules, a Linux managed node needs only SSH access and Python. There's no agent to upgrade, no extra port to open and nothing left running when Ansible isn't.

## Inventory, playbooks and tasks

- The **inventory** lists the managed nodes and puts them in groups such as `web` and `db`.
- A **playbook** is a YAML file that maps groups of hosts to a list of **tasks**.
- Each task calls a **module**: a small program that does one job, such as installing a package or managing a service.

```yaml
- name: Web servers
  hosts: web
  become: true
  tasks:
    - name: nginx is installed
      ansible.builtin.package:
        name: nginx
        state: present
```

## What happens when a task runs

For each host and each task, Ansible:

1. Connects to the host over SSH (reusing the connection where it can).
2. Copies the module, with the task's arguments, to a temporary folder on the host.
3. Runs it with the host's Python.
4. Reads the result the module prints as **JSON**.
5. Removes the temporary files.

The module checks the current state before it acts. If nginx is already installed, it changes nothing and says so.

## Results you will see

| Result | Meaning |
|---|---|
| `ok` | The host was already in the wanted state; nothing changed. |
| `changed` | Ansible changed something to reach the wanted state. |
| `failed` | The task failed; Ansible stops running tasks on that host. |
| `skipped` | A condition was false, so the task didn't run. |
| `unreachable` | Ansible couldn't connect (wrong address, key or port). |

## Push, in parallel

By default Ansible **pushes**: the control node starts the run and connects out to the hosts. It works on several hosts at once; the number is called **forks** and is 5 by default. A task finishes on all hosts before the next task starts.

## Idempotency

Because modules describe a wanted state, running the same playbook again changes nothing if the hosts already match. That property is called **idempotency**. It means you can run a playbook whenever you like to check or correct drift, not only when something is new.

## How it compares

- **Puppet** and **Chef** run an agent on every server that pulls its configuration from a central server.
- **Salt** usually runs a minion agent, and can also work over SSH.
- **Terraform** provisions infrastructure (networks, virtual machines, databases); Ansible configures what runs on it. Many teams use both: Terraform creates the servers, Ansible sets them up.

## Try it

If you have Ansible installed and one Linux machine you can reach over SSH:

1. Create a file `inventory.ini` with one line: the server's name or address.
2. Run `ansible all -i inventory.ini -m ansible.builtin.ping`.
3. Read the reply: `SUCCESS` and `"ping": "pong"` mean Ansible connected, copied the module, ran it with Python and read its JSON.
4. Run `ansible all -i inventory.ini -m ansible.builtin.setup -a 'filter=ansible_distribution*'` to see facts the setup module reports.
5. Clean up: delete `inventory.ini`. Nothing was installed on the server.

## Common mistakes

- Thinking `ping` uses ICMP. It is a module that proves SSH login and Python work.
- Forgetting Python on a minimal server image. Most modules need it; the `raw` module can install it.
- Expecting Ansible to keep enforcing state on its own. It runs when you, a schedule or a pipeline run it.
- Reading `changed` on every run as normal. A well-written playbook reports `ok` the second time.

## Key terms

- **Control node**: where Ansible runs.
- **Managed node (host)**: a machine Ansible configures.
- **Agentless**: no Ansible software running on managed nodes.
- **Module**: a small program that does one job and reports JSON.
- **Forks**: how many hosts Ansible works on at once.
- **Idempotency**: running again changes nothing when the state is already right.
