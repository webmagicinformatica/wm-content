# Installing Ansible: pipx, pip, packages and checking your setup

Two people on a team install Ansible on the same day. One uses the operating system's package manager and gets a version from last year; the other uses pip and gets the newest. A playbook works for one and fails for the other. Installing Ansible well is mostly about choosing one clear method and pinning the version.

## What to install

| Package | Contains | Choose it when |
|---|---|---|
| `ansible-core` | the engine, the CLI tools and the ansible.builtin collection | you want a small install and will add collections yourself |
| `ansible` | ansible-core plus about 85 community collections | you are learning, or want many collections at once |
| `ansible-dev-tools` | ansible-navigator, ansible-builder, ansible-lint, Molecule, ansible-creator | you write and test content |

## The recommended ways

Ansible is a Python application. Install it so it never fights with other Python software on the machine.

```bash
# pipx: each application gets its own isolated environment
pipx install ansible-core
pipx install --include-deps ansible      # the full package, with its commands exposed

# pip in a virtual environment
python3 -m venv ~/venvs/ansible
. ~/venvs/ansible/bin/activate
pip install ansible-core==2.22.1

# uv
uv tool install ansible-core
```

Operating system packages (`apt install ansible`, `dnf install ansible-core`) work too, but often lag behind the current release. Containers are another option: an execution environment image already contains Ansible.

Isolation matters because Ansible depends on many Python libraries, such as Jinja2, PyYAML and cryptography. If another tool on the same machine needs a different version of one of them, a shared install breaks one tool or the other. pipx, a virtual environment and uv each give Ansible its own private copy, so upgrading Ansible never breaks anything else, and removing it leaves nothing behind.

## Python versions

- **Control node:** ansible-core 2.22 supports Python **3.13 to 3.15**. Older Pythons need an older ansible-core.
- **Managed nodes:** most modules need Python **3.9 or newer** on the target.

## The commands you get

| Command | Use |
|---|---|
| `ansible` | run one module against hosts (ad hoc) |
| `ansible-playbook` | run playbooks |
| `ansible-inventory` | show and check inventories |
| `ansible-config` | show and check configuration |
| `ansible-doc` | read module and plugin documentation |
| `ansible-galaxy` | install collections and roles |
| `ansible-vault` | encrypt and decrypt secrets |
| `ansible-console` | an interactive shell for modules |
| `ansible-pull` | pull a repository and run a playbook on the node itself |

## Reading `ansible --version`

```text
ansible [core 2.22.1]
  config file = /workspaces/ansible-lab/ansible.cfg
  configured module search path = ['/home/vscode/.ansible/plugins/modules', ...]
  ansible python module location = /usr/local/python/.../site-packages/ansible
  ansible collection location = /home/vscode/.ansible/collections:/usr/share/ansible/collections
  executable location = /usr/local/python/current/bin/ansible
  python version = 3.13.x (...)
  jinja version = 3.1.x
  pyyaml version = 6.0.x (with libyaml v0.2.5)
```

- **core** is the engine version, not the package version.
- **config file** shows which `ansible.cfg` is in use, or `None`. Check it whenever behaviour surprises you.
- **collection location** is where `ansible-galaxy` installs collections by default.
- **python version** is the control node's Python that runs Ansible.

## Pin the version for the team

Put exact versions in a file in the repository and install from it, so everyone, and every CI run, uses the same tools:

```text
# requirements.txt
ansible-core==2.22.1
ansible-lint==26.11.1
```

A dev container or an execution environment pins versions in the same way.

When a new release comes out, one person upgrades the pinned version on a branch, runs the playbooks and tests, and opens a pull request. The team reviews the change like any other, and everyone moves to the new version together.

## Windows

Ansible doesn't run natively on Windows as a control node. Use **WSL** (Windows Subsystem for Linux), a container or a Linux VM. Windows machines can still be **managed nodes**, reached with WinRM or SSH.

## Try it

1. Run `python3 --version` and check it is 3.13 or newer.
2. Run `pipx install ansible-core` (install pipx first if needed).
3. Run `ansible --version` and find the core version, the config file line and the Python version.
4. Run `ansible localhost -m ansible.builtin.ping` to run a module on your own machine.
5. Clean up: `pipx uninstall ansible-core` if you don't want to keep it.

## Common mistakes

- Mixing installs: an OS package and a pip install on the same machine, so `ansible` runs a different version than you think. `which ansible` and `ansible --version` tell you.
- Installing into the system Python with `sudo pip`. Use pipx or a virtual environment.
- Not pinning versions, so a new release changes behaviour on one person's machine first.

## Key terms

- **pipx**: installs a Python application in its own isolated environment.
- **Virtual environment**: a private Python environment for one project.
- **ansible-dev-tools**: one package that installs the Ansible development tools.
