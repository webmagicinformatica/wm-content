# Lab: Run the web stack with ansible-navigator

**Goal:** run your whole stack from inside an execution environment. You'll pull the community EE, give ansible-navigator a settings file that lets the container reach the fleet and read your vault password, explore a run in the interactive text interface, run it again in stdout mode, look inside the image with `collections`, `doc`, `inventory` and `images`, and replay a saved run.

**Where and cost:** your `ansible-lab` Codespace with the fleet, the load balancer and the inventory folder. The community image is about 2 GB, so the first pull takes a few minutes; it fits comfortably in a Codespace's disk. No cloud account, no cost beyond the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  ansible-navigator --version
  ```

  The run ends with `changed=0` and `failed=0` for web1, web2, db1 and lb1. ansible-navigator came with the development tools you installed in the first lab.

## 1. Pull the execution environment

1. Pull the community image, ansible-navigator's default:

   ```bash
   docker pull ghcr.io/ansible/community-ansible-dev-tools:latest
   ```

2. Compare it with your local install:

   ```bash
   ansible --version | head -1
   docker run --rm ghcr.io/ansible/community-ansible-dev-tools:latest ansible --version | head -1
   docker run --rm ghcr.io/ansible/community-ansible-dev-tools:latest ansible-galaxy collection list
   ```

   The versions may differ slightly, and the image holds only a handful of collections: no `community.general`, `ansible.mariadb` or `community.docker`. Your project still runs, because `ansible.cfg` points at the pinned copies in `./collections`, and the project folder is mounted into the container. Keep that in mind; the next lab replaces this image with your own.

## 2. A settings file

3. Inside the container, three things in your project would break: the fleet's SSH ports are on the Codespace's own loopback address, `127.0.0.1`, which inside a container means the container itself; the vault password is in your home folder, which isn't mounted; and navigator would pick its own container engine. Create `ansible-navigator.yml` in the project:

   ```yaml
   ---
   ansible-navigator:
     execution-environment:
       image: ghcr.io/ansible/community-ansible-dev-tools:latest
       pull:
         policy: missing
       container-engine: docker
       container-options:
         - --network=host
       volume-mounts:
         - src: ~/.vault_pass_lab
           dest: /root/.vault_pass_lab
           options: ro
     playbook-artifact:
       enable: true
       save-as: .artifacts/{playbook_name}-{time_stamp}.json
     logging:
       file: .artifacts/ansible-navigator.log
   ```

   - `--network=host` lets the container use the Codespace's network, so `127.0.0.1:2221` reaches web1. Real servers on a real network don't need this.
   - The image runs as root, so its home folder is `/root`. The mount puts your password file where `vault_password_file = ~/.vault_pass_lab` in `ansible.cfg` expects it, read-only.
   - The SSH key in `.lab/` is inside the project, so it's already there.
   - `pull.policy: missing` pulls the image only if it isn't on the machine.

4. Keep run records out of Git:

   ```bash
   mkdir -p .artifacts
   echo ".artifacts/" >> .gitignore
   ```

## 3. Explore a run interactively

5. Run the stack:

   ```bash
   ansible-navigator run site.yml
   ```

   The terminal switches to a text interface. As the run goes, a numbered list of plays fills in, with columns for ok, changed, failed and other counts, and a progress line at the bottom.
6. When it shows `Complete`, explore it:
   - Type `0` to open the first play, **Common setup for every server**. You see its tasks, one row per task and host.
   - Type the number of a `Common tools are installed` row to open that host's result: the full return data, including `"changed": false` and the package list.
   - Press `Esc` to go back to the task list, and `Esc` again for the play list.
   - Open the **Configure the database server** play and find `Application users exist with their privileges`: the result shows `censored` instead of the user details.
   - Type `:q` to leave.

## 4. stdout mode

7. Run it the way a script or CI job would:

   ```bash
   ansible-navigator run site.yml --mode stdout
   ```

   The output looks like `ansible-playbook`'s, and the recap shows `changed=0` and `failed=0` for all four hosts. At the top there are warnings about `02-fleet.docker.yml`: `specifies unknown plugin 'community.docker.docker_containers'`. The image doesn't have the Docker collection, so the Docker inventory source fails inside the container and Ansible carries on with the other sources. Your static file still lists every host, so the run works.
8. Options after the playbook pass through to Ansible:

   ```bash
   ansible-navigator run site.yml --mode stdout --limit web1 --check
   ```

## 5. Look inside the image

9. List the collections Ansible can see inside the container:

   ```bash
   ansible-navigator collections --mode stdout | grep -E "^  (name|path):"
   ```

   You see `ansible.builtin` from the image, and `ansible.mariadb`, `ansible.posix` and `community.general` with paths under your project's `collections/` folder. Without the project copies, the database role wouldn't run in this image.
10. Read a module's documentation from inside the image:

    ```bash
    ansible-navigator doc ansible.mariadb.mariadb_db --mode stdout | head -5
    ```

11. Check the inventory the container sees:

    ```bash
    ansible-navigator inventory --graph --mode stdout
    ```

    Your static groups are there, with lb1 in `lb`, but `role_web`, `role_db` and `role_lb` are missing: the Docker source didn't load.
12. See the image's details:

    ```bash
    ansible-navigator images --mode stdout | head -12
    ```

## 6. Replay a run

13. List the saved artifacts and replay the first one:

    ```bash
    ls .artifacts
    ansible-navigator replay .artifacts/site-<timestamp>.json
    ```

    There's one file per run, named like `site-2026-12-25T06:19:13.121598+00:00.json`. Replace `site-<timestamp>.json` with the full name of the first file `ls` lists; copy it from the `ls` output. The same interactive view opens, with the same plays and results, but nothing connects to any server. Open a task result, then type `:q`.

## Troubleshooting

- **`Failed to connect to the host via ssh: ssh: connect to host 127.0.0.1 port 2221: Connection refused`:** the `--network=host` option is missing or misspelled, so `127.0.0.1` means the container itself.
- **`The vault password file /root/.vault_pass_lab was not found`:** check the `volume-mounts` entry; the source must be the file you created in the Vault lab.
- **The interface looks garbled:** make the terminal panel wider, or use `--mode stdout`.

## Check your work

- `ansible-navigator run site.yml --mode stdout` finishes with `changed=0` and `failed=0` for all four hosts.
- You opened a single host's task result in the interactive view.
- `ansible-navigator replay` opened a saved artifact.

## Clean up

Keep `ansible-navigator.yml`; the next lab changes its image. Commit (the artifacts are ignored):

```bash
git add -A && git commit -m "ansible-navigator settings"
```

Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
