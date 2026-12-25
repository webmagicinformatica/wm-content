# Lab: Build the Ansible lab: a Codespace control node and a fleet of three servers

**Goal:** create your own private repository `ansible-lab`, open it in a GitHub Codespace with Ansible and Docker ready, start a fleet of three small Linux servers in containers (two Ubuntu 24.04 web nodes and one Rocky Linux 10 database node), and reach all three with Ansible. Every later lab continues in this repository and this fleet.

**Where and cost:** a GitHub Codespace in your browser. The Codespace is your control node; the servers are Docker containers inside it, each running systemd and SSH like a real server. You need no cloud account and no card. Personal GitHub accounts get a monthly free Codespaces allowance; check the current GitHub Codespaces billing page, and stop the Codespace when you take a break. About 35 minutes.

## Before you start

- A GitHub account, signed in at github.com, and a desktop browser.
- Basic command-line skills: `cd`, `ls`, `cat`.

## 1. Create the repository and its dev container

1. On github.com, select **+** in the top bar, then **New repository**.
2. Fill in the form:
   - **Owner:** your personal account
   - **Repository name:** `ansible-lab`
   - **Visibility:** **Private**
   - Turn on **Add README** (on some versions of the page, the check box **Add a README file**).
3. Select **Create repository**.
4. On the repository page, select **Add file > Create new file**. In the name box, type `requirements.txt` and paste:

   ```text
   # The Ansible tools for the lab, pinned so every run uses the same versions.
   ansible==15.1.0
   ansible-dev-tools==26.11.1
   # Avoids a noisy deprecation warning from ansible-core 2.22.1 with cryptography 50.
   cryptography<50
   ```

   Select **Commit changes...**, keep **Commit directly to the main branch**, and select **Commit changes**.
5. Select **Add file > Create new file** again. In the name box, type `.devcontainer/devcontainer.json` (typing the `/` creates the folder) and paste:

   ```json
   {
     "name": "ansible-lab",
     "image": "mcr.microsoft.com/devcontainers/python:3.13-trixie",
     "features": {
       "ghcr.io/devcontainers/features/docker-in-docker:2": {}
     },
     "postCreateCommand": "pip install --no-cache-dir -r requirements.txt",
     "forwardPorts": [8080, 8081, 8082],
     "customizations": {
       "vscode": {
         "extensions": ["redhat.ansible"]
       }
     }
   }
   ```

   The file asks for a Python 3.13 image on Debian 13 ("trixie"), pinned so the system packages used in later labs are there, with Docker running inside the Codespace. After the container is created, it installs the pinned tools: the Ansible 15 package (ansible-core 2.22 and its collections) and the Ansible development tools (ansible-navigator, ansible-lint, Molecule, ansible-builder and ansible-creator). The extension adds YAML and Ansible support to the editor.
6. Commit it the same way.

## 2. Open the Codespace and check the tools

7. Select the green **Code** button, open the **Codespaces** tab and select **Create codespace on main**. VS Code opens in the browser after two or three minutes; the install step keeps running for another minute or two in the terminal panel. Wait until it finishes.
8. Open a terminal with **Terminal > New Terminal** from the menu (the three-line icon at the top left) and check the tools:

   ```bash
   pwd
   ansible --version
   ansible-navigator --version
   docker version --format '{{.Server.Version}}'
   ```

   The first command prints `/workspaces/ansible-lab`. `ansible --version` starts with `ansible [core 2.22.1]` and shows `python version = 3.13...` further down. ansible-navigator prints `ansible-navigator 26.11.1`. The last command prints a Docker Engine version number. If `ansible` is not found, the install step failed or didn't run: check `requirements.txt`, then use **Codespaces: Rebuild Container** from the command palette (`Ctrl+Shift+P`).

## 3. Make a key for the lab

Ansible logs in to the servers with SSH. Make a key pair just for this lab, kept in a folder that Git ignores:

9. Create the `.gitignore` first, so the private key can never be committed:

   ```bash
   cat > .gitignore <<'EOF'
   # The lab's SSH key pair: never commit it
   .lab/
   fleet/ansible_key.pub
   # Python and tool output
   __pycache__/
   *.retry
   EOF
   ```

10. Create the key pair and give the public half to the fleet:

    ```bash
    mkdir -p .lab fleet
    ssh-keygen -t ed25519 -N '' -C ansible-lab -f .lab/ansible_key
    cp .lab/ansible_key.pub fleet/
    ls .lab fleet
    ```

    `ssh-keygen` prints a fingerprint and a small picture. `.lab` holds `ansible_key` (private) and `ansible_key.pub` (public); `fleet` holds a copy of the public key, which the server images will trust.

## 4. Start the fleet

11. Create `fleet/Dockerfile.ubuntu`. Open it with `code fleet/Dockerfile.ubuntu`, paste this, and save with `Ctrl+S`:

    ```dockerfile
    # A lab "server": Ubuntu 24.04 with systemd, OpenSSH and Python, and an
    # "ansible" user that logs in with the lab key and may use sudo without a password.
    FROM ubuntu:24.04
    RUN apt-get update \
     && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
          systemd systemd-sysv openssh-server python3 sudo ca-certificates \
     && apt-get clean && rm -rf /var/lib/apt/lists/* \
     && systemctl enable ssh \
     && useradd --create-home --shell /bin/bash ansible \
     && echo 'ansible ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ansible \
     && install -d -m 700 -o ansible -g ansible /home/ansible/.ssh
    COPY --chown=ansible:ansible --chmod=600 ansible_key.pub /home/ansible/.ssh/authorized_keys
    STOPSIGNAL SIGRTMIN+3
    CMD ["/sbin/init"]
    ```

    The container starts systemd (`/sbin/init`) as its first process, so services start and stop the way they do on a real server. The `ansible` user is the account Ansible logs in as.
12. Create `fleet/Dockerfile.rocky` the same way:

    ```dockerfile
    # A lab "server": Rocky Linux 10 with systemd, OpenSSH and Python, and an
    # "ansible" user that logs in with the lab key and may use sudo without a password.
    FROM rockylinux/rockylinux:10
    RUN dnf -y install systemd openssh-server python3 sudo procps-ng \
     && dnf clean all \
     && systemctl enable sshd \
     && useradd --create-home --shell /bin/bash ansible \
     && echo 'ansible ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ansible \
     && install -d -m 700 -o ansible -g ansible /home/ansible/.ssh
    COPY --chown=ansible:ansible --chmod=600 ansible_key.pub /home/ansible/.ssh/authorized_keys
    STOPSIGNAL SIGRTMIN+3
    CMD ["/sbin/init"]
    ```

13. Create `fleet/compose.yaml`:

    ```yaml
    # The lab fleet: three containers that behave like small servers.
    x-node: &node
      privileged: true          # systemd needs it; fine for a throwaway lab, never for real workloads
      cgroup: host
      volumes:
        - /sys/fs/cgroup:/sys/fs/cgroup:rw
      tmpfs: [/run, /run/lock]
      networks: [fleet]
      restart: unless-stopped

    services:
      web1:
        <<: *node
        build: { context: ., dockerfile: Dockerfile.ubuntu }
        image: ansible-lab/ubuntu-node
        hostname: web1
        ports: ["127.0.0.1:2221:22", "127.0.0.1:8081:80"]
      web2:
        <<: *node
        build: { context: ., dockerfile: Dockerfile.ubuntu }
        image: ansible-lab/ubuntu-node
        hostname: web2
        depends_on: [web1]
        ports: ["127.0.0.1:2222:22", "127.0.0.1:8082:80"]
      db1:
        <<: *node
        build: { context: ., dockerfile: Dockerfile.rocky }
        image: ansible-lab/rocky-node
        hostname: db1
        ports: ["127.0.0.1:2223:22"]

    networks:
      fleet: {}
    ```

    Each server's SSH port 22 is published on the Codespace as 2221, 2222 and 2223, and the web nodes' port 80 as 8081 and 8082. The `&node` anchor and `<<: *node` lines share the same settings between the three services.
14. Build and start the fleet:

    ```bash
    cd fleet
    docker compose up -d --build
    docker compose ps
    cd ..
    ```

    The first build takes two to four minutes. `docker compose ps` lists `fleet-web1-1`, `fleet-web2-1` and `fleet-db1-1` with the status `Up`.

## 5. Log in by hand, then with Ansible

15. Log in to web1 over SSH with the lab key, the way Ansible will:

    ```bash
    ssh -i .lab/ansible_key -p 2221 -o StrictHostKeyChecking=accept-new ansible@127.0.0.1 \
      'hostname; sudo whoami; sudo systemctl is-system-running'
    ```

    You see a line saying the host was permanently added to the list of known hosts, then `web1`, `root` and `running`: you logged in as `ansible`, sudo works without a password, and systemd is running. (If you ever rebuild the fleet, SSH warns that the host identification has changed, because the new container has a new host key. Remove the old entry with `ssh-keygen -R '[127.0.0.1]:2221'` and try again.)
16. Create `inventory.ini`, the list of servers:

    ```ini
    # The lab fleet. Each name is an alias; ansible_host and ansible_port say how to reach it.
    web1 ansible_host=127.0.0.1 ansible_port=2221
    web2 ansible_host=127.0.0.1 ansible_port=2222
    db1  ansible_host=127.0.0.1 ansible_port=2223
    ```

17. Create `ansible.cfg` in the repository root, so Ansible finds the inventory, user and key without flags:

    ```ini
    [defaults]
    inventory = inventory.ini
    remote_user = ansible
    private_key_file = .lab/ansible_key
    # The lab containers get new SSH host keys whenever they are rebuilt.
    # Never turn this off for real servers.
    host_key_checking = False
    ```

18. Ping the whole fleet:

    ```bash
    ansible all -m ansible.builtin.ping
    ```

    Each host answers `SUCCESS` with `"ping": "pong"`. Above each answer you also see a `[WARNING]` that the host is using the discovered Python interpreter `/usr/bin/python3.12`. Ansible found Python on each server by itself and is warning that a future Python install could change its choice.
19. Tell Ansible that automatic discovery is fine for this fleet, and run the ping again. Add one line under `[defaults]` in `ansible.cfg`:

    ```ini
    interpreter_python = auto_silent
    ```

    ```bash
    ansible all -m ansible.builtin.ping
    ```

    The three `pong` answers come back without warnings. `ping` here is not a network ping: it proves that Ansible could log in over SSH, copy a module, run it with Python and read its JSON result.

## 6. Ask a server about itself

20. Gather facts about db1, filtered to the distribution:

    ```bash
    ansible db1 -m ansible.builtin.setup -a 'filter=ansible_distribution*'
    ```

    The result shows `"ansible_distribution": "Rocky"`, `"ansible_distribution_major_version": "10"` and a version such as `"10.3"`. Run the same command for `web1` and you get `Ubuntu` and `24.04`.
21. Count the CPUs and memory of every node in one go:

    ```bash
    ansible all -m ansible.builtin.setup -a 'filter=ansible_processor_vcpus,ansible_memtotal_mb'
    ```

    Every node reports the Codespace's CPUs and memory, because containers share the machine they run on.

## 7. Commit your work

22. Check that the private key is ignored, then commit and push:

    ```bash
    git status --short
    git add .
    git commit -m "Lab fleet, inventory and ansible.cfg"
    git push
    ```

    `git status --short` lists `.gitignore`, `ansible.cfg`, `fleet/` and `inventory.ini`, but nothing in `.lab/`. Git shows a new folder as one line; run `git status --short -uall` to see the files inside `fleet/`, and check that `fleet/ansible_key.pub` is not among them.

## Check your work

- `cd fleet && docker compose ps` shows web1, web2 and db1 running.
- `ansible all -m ansible.builtin.ping` returns `pong` from all three hosts with no warnings.
- The commit on GitHub contains `.devcontainer/devcontainer.json`, `requirements.txt`, the `fleet/` files, `inventory.ini` and `ansible.cfg`, and no private key.

## If something goes wrong

- **`Permission denied (publickey)`**: the image was built before `fleet/ansible_key.pub` existed, or with an older key. Copy the key again and rebuild: `cp .lab/ansible_key.pub fleet/ && cd fleet && docker compose up -d --build --force-recreate && cd ..`.
- **`UNREACHABLE ... Connection refused`**: the fleet isn't running. Start it with `cd fleet && docker compose up -d && cd ..`.
- **A container keeps restarting**: run `docker compose logs web1` in `fleet/`. Systemd containers need the `privileged`, `cgroup` and volume lines exactly as above.

## Clean up

Keep the fleet: every later lab uses it. Stop the Codespace when you take a break (it keeps your files, and the fleet comes back with `cd fleet && docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
