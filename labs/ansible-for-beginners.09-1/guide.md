# Lab: Dynamic inventory from Docker labels

**Goal:** stop listing servers by hand. You'll label the fleet containers, write a `community.docker.docker_containers` inventory source that finds them through the Docker daemon, build groups from a label with `keyed_groups`, add an `ansible.builtin.constructed` source that groups hosts by OS family from cached facts, and watch a new container join a group without editing any inventory file.

**Where and cost:** your `ansible-lab` Codespace, where Docker runs inside the Codespace and Ansible talks to it directly. No cloud account, no cost beyond the free monthly Codespaces allowance. About 30 minutes. A cloud inventory plugin, such as `amazon.aws.aws_ec2`, works the same way; the lesson shows one.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  ```

  The run ends with `failed=0` for all three hosts, without asking for the vault password (it comes from `~/.vault_pass_lab`).

## 1. Label the containers

1. Open `fleet/compose.yaml`. Under `hostname:` in each of the three services, add a fixed container name and two labels. For web1:

   ```yaml
       hostname: web1
       container_name: web1
       labels: { lab.fleet: "true", lab.role: web }
   ```

   Do the same for web2 (`container_name: web2`, `lab.role: web`) and db1 (`container_name: db1`, `lab.role: db`). The container names match your inventory names, so `host_vars/web1.yml` still applies to the container Docker reports as `web1`.
2. Add a fourth server that only starts when you ask for it. Paste this service above the `networks:` line at the bottom:

   ```yaml
     web3:
       <<: *node
       image: ansible-lab/ubuntu-node
       hostname: web3
       container_name: web3
       labels: { lab.fleet: "true", lab.role: web }
       ports: ["127.0.0.1:2224:22", "127.0.0.1:8083:80"]
       profiles: [extra]
   ```

   Services in a profile are ignored by a plain `docker compose up`.
3. Apply the change. Labels can't be added to a running container, so Compose recreates all three:

   ```bash
   (cd fleet && docker compose up -d)
   docker ps --format '{{.Names}} {{.Label "lab.role"}}'
   ```

   You see `web1 web`, `web2 web` and `db1 db`.
4. The new containers start from the images, so everything you configured is gone. That's a real test of your code. Rebuild them:

   ```bash
   ansible-playbook site.yml
   ```

   Packages, users, nginx, MariaDB and cron all come back, with `failed=0`. A second run reports `changed=0`. If anything fails, it's something you once did by hand that isn't in code yet.

## 2. An inventory folder

5. Ansible can read several inventory sources from one folder, in alphabetical order. Move the static file into a new folder:

   ```bash
   mkdir inventory
   mv inventory.yml inventory/01-static.yml
   ```

6. In `ansible.cfg`, change the inventory line to:

   ```ini
   inventory = inventory/
   ```

   Run `ansible-inventory --graph`: the same groups as before.

## 3. A Docker inventory source

7. The Docker inventory plugin needs the `requests` Python library on the control node. Add it to `requirements.txt`, so a rebuilt Codespace has it too, and install it:

   ```bash
   echo "requests" >> requirements.txt
   pip install -r requirements.txt
   ```

8. Create `inventory/02-fleet.docker.yml`. The name must end in `docker.yml` or `docker.yaml` for this plugin:

   ```yaml
   ---
   # Containers with the label lab.fleet=true, found live from the Docker daemon
   plugin: community.docker.docker_containers
   docker_host: unix:///var/run/docker.sock
   connection_type: ssh
   default_ip: 127.0.0.1
   filters:
     - include: >-
         docker_config.Labels['lab.fleet'] | default('') == 'true'
     - exclude: true
   keyed_groups:
     - prefix: role
       key: docker_config.Labels['lab.role']
   compose:
     lab_image: docker_config.Image
   ```

   - `connection_type: ssh` tells the plugin to set `ansible_ssh_host` to `default_ip` and `ansible_ssh_port` to the host port that publishes the container's port 22.
   - `filters` keep only the lab's containers; the final `exclude: true` drops everything else.
   - `keyed_groups` makes a group per value of the `lab.role` label: `role_web` and `role_db`.
   - `compose` sets a host variable from the container's data, here the image name.

9. Look at the merged inventory:

   ```bash
   ansible-inventory --graph
   ansible-inventory --host web1
   ```

   The graph has your static groups plus `role_web` (web1, web2) and `role_db` (db1). The same host names from both sources become one host. In the host's variables you see `"ansible_ssh_port": "2221"`, `"docker_name": "web1"` and `"lab_image": "ansible-lab/ubuntu-node"`.

## 4. Groups from facts with constructed

10. `constructed` can group hosts by facts, but only facts it can read at inventory time: from a **fact cache**. Turn on caching under `[defaults]` in `ansible.cfg`:

    ```ini
    gathering = smart
    fact_caching = jsonfile
    fact_caching_connection = .facts_cache
    fact_caching_timeout = 86400
    ```

    With `gathering = smart`, a play only gathers facts for hosts that aren't in the cache, which also makes runs faster. Keep the cache out of Git:

    ```bash
    echo ".facts_cache/" >> .gitignore
    ```

11. Create `inventory/03-constructed.yml`. It comes last alphabetically, so it can see what the other two sources found:

    ```yaml
    ---
    # Groups built from what the other sources and the fact cache already know
    plugin: ansible.builtin.constructed
    strict: false
    keyed_groups:
      - prefix: os
        key: ansible_os_family | lower
    groups:
      ubuntu_image: lab_image is defined and 'ubuntu' in lab_image
    ```

    `strict: false` skips hosts where an expression can't be worked out, such as a host with no cached facts yet, instead of failing.
12. Fill the cache and look again:

    ```bash
    ansible all -m ansible.builtin.setup -a 'gather_subset=min' > /dev/null
    ls .facts_cache
    ansible-inventory --graph
    ```

    The cache has one file per host. The graph now also has `os_debian` (web1, web2), `os_redhat` (db1) and `ubuntu_image` (web1, web2).

## 5. Use the dynamic groups

13. Create `dyn.yml`:

    ```yaml
    ---
    - name: Report from the dynamic groups
      hosts: role_web:os_redhat
      gather_facts: false
      tasks:
        - name: Say where each host came from
          ansible.builtin.debug:
            msg: "{{ inventory_hostname }} runs {{ lab_image }} and is in {{ group_names | join(', ') }}"
    ```

14. Run `ansible-playbook dyn.yml`. Each host reports its image and groups, such as `db1 runs ansible-lab/rocky-node and is in db, os_redhat, prod, role_db`.

## 6. A new server joins by itself

15. Start the extra server:

    ```bash
    (cd fleet && docker compose --profile extra up -d web3)
    ansible-inventory --graph role_web
    ansible role_web -m ping
    ```

    `web3` is in `role_web` and answers the ping. You didn't edit any inventory file: the plugin asked Docker, found the label and worked out the SSH port, `2224`.
16. Run `ansible-playbook dyn.yml` again. web3 reports `role_web, ubuntu_image` but no `os_` group: it has no cached facts yet. Gather them with `ansible web3 -m ansible.builtin.setup -a 'gather_subset=min'`, then `ansible-inventory --graph os_debian` lists web3 too.
17. Remove it, and its cached facts:

    ```bash
    (cd fleet && docker compose --profile extra rm -sf web3)
    rm -f .facts_cache/*web3
    ansible-inventory --graph role_web
    ```

    web3 has gone from the group, again with no inventory edit.

## Troubleshooting

- **`Failed to import the required Python library (requests)`:** step 7 didn't run in this Codespace; run `pip install -r requirements.txt`.
- **`Plugin configuration YAML file, not YAML inventory` and the plugin's groups are missing:** read the first warning above it, which names the real problem, usually the file name or a missing library.
- **No `os_` groups:** the fact cache is empty or `fact_caching_connection` points elsewhere; run step 12 again.
- **`site.yml` fails on a rebuilt container:** the error names the missing piece. Add it to a role instead of fixing the server by hand.

## Check your work

- `ansible-inventory --graph` shows `role_web`, `role_db`, `os_debian`, `os_redhat` and `ubuntu_image` alongside your static groups.
- web3 appeared in `role_web` when it started and disappeared when you removed it, with no inventory edit.
- `ansible-playbook site.yml` reports `changed=0` and `failed=0` with the inventory folder.

## Clean up

Keep the inventory folder and the fact cache settings; later labs use them. Delete `dyn.yml`, then commit:

```bash
rm dyn.yml
git add -A && git commit -m "Inventory folder with Docker and constructed sources"
```

Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
