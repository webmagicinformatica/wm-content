# Lab: Inventory, groups and patterns

**Goal:** turn the lab's flat list of three servers into a proper inventory with groups (`web`, `db` and a parent group `prod`), target hosts with patterns, then write the same inventory in YAML and switch the project to it.

**Where and cost:** your `ansible-lab` Codespace from the first lab, with the fleet running. No cloud account, no cost beyond the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- Open your `ansible-lab` repository in its Codespace (github.com > your repository > **Code > Codespaces**, then select the existing codespace).
- Make sure the fleet is running and reachable:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible all -m ansible.builtin.ping
  ```

  All three hosts answer `pong`. If a host is `UNREACHABLE`, wait ten seconds for SSH to start and run the ping again.

## 1. Add groups to the INI inventory

1. Replace the contents of `inventory.ini` with this (open it with `code inventory.ini`):

   ```ini
   # The lab fleet, grouped by role and by environment.
   [web]
   web1 ansible_host=127.0.0.1 ansible_port=2221
   web2 ansible_host=127.0.0.1 ansible_port=2222

   [db]
   db1 ansible_host=127.0.0.1 ansible_port=2223

   [prod:children]
   web
   db
   ```

   `web` and `db` are groups of hosts. `prod` is a parent group: `:children` means its members are the groups listed under it.
2. Draw the group tree:

   ```bash
   ansible-inventory --graph
   ```

   You see `@all` at the top, an empty `@ungrouped`, then `@prod` with `@web` (web1, web2) and `@db` (db1) under it.

## 2. Select hosts with patterns

3. Try each pattern with `--list-hosts`, which only prints the hosts a pattern selects and runs nothing. Predict the answer before you press Enter:

   ```bash
   ansible all --list-hosts
   ansible 'web:db' --list-hosts
   ansible 'web:&prod' --list-hosts
   ansible 'prod:!db' --list-hosts
   ansible 'web:!web2' --list-hosts
   ansible 'w*' --list-hosts
   ```

   The answers are: all three hosts; all three again (in web **or** db); web1 and web2 (in web **and** prod); web1 and web2 (prod **except** db); only web1; web1 and web2 (names starting with `w`). The single quotes stop the shell from treating `!` and `&` as special characters.
4. Try a pattern that matches nothing:

   ```bash
   ansible nosuch --list-hosts
   ```

   Ansible warns `Could not match supplied host pattern, ignoring: nosuch`, then `No hosts matched, nothing to do`, and lists `hosts (0)`. A typo in a group name never touches the wrong servers, but read the warnings.
5. See how ranges expand. Create a scratch inventory outside the project and draw it:

   ```bash
   printf '[test]\nnode[1:3].example.com\napp-[a:c]\n' > /tmp/ranges.ini
   ansible-inventory -i /tmp/ranges.ini --graph
   ```

   The `test` group lists `node1.example.com` to `node3.example.com` and `app-a` to `app-c`: two lines became six hosts. (`-i` picks an inventory for one command, overriding `ansible.cfg`.)

## 3. Write the inventory in YAML

6. Create `inventory.yml` with the same hosts and groups:

   ```yaml
   # The lab fleet in YAML: the same hosts and groups as inventory.ini.
   all:
     children:
       prod:
         children:
           web:
             hosts:
               web1:
                 ansible_host: 127.0.0.1
                 ansible_port: 2221
               web2:
                 ansible_host: 127.0.0.1
                 ansible_port: 2222
           db:
             hosts:
               db1:
                 ansible_host: 127.0.0.1
                 ansible_port: 2223
   ```

   Indent with spaces only, two per level. `children` holds groups, `hosts` holds hosts, and each host carries its own variables.
7. Prove that both files describe exactly the same inventory:

   ```bash
   diff <(ansible-inventory -i inventory.ini --list) <(ansible-inventory -i inventory.yml --list) && echo SAME
   ```

   The command prints `SAME`. If it prints differences instead, compare your indentation with the example above.
8. Ask Ansible to show the inventory as YAML itself:

   ```bash
   ansible-inventory -i inventory.ini --list -y
   ```

   The output has the same structure as your file (groups are sorted alphabetically, so `db` comes before `web`).

## 4. Switch the project to YAML and use --limit

9. In `ansible.cfg`, change the inventory line to:

   ```ini
   inventory = inventory.yml
   ```

10. Remove the INI file and check that Ansible now reads the YAML one:

    ```bash
    git rm -qf inventory.ini
    ansible-inventory --graph
    ansible all -m ansible.builtin.ping
    ```

    `-f` is needed because you edited `inventory.ini` after your last commit, and Git will not remove a changed file without it. The graph is the same as before and all three hosts answer `pong`.
11. Narrow runs with `--limit`, which applies on top of the pattern:

    ```bash
    ansible all -m ansible.builtin.ping --limit web1
    ansible all -m ansible.builtin.ping --limit 'prod:!web1'
    ```

    The first command pings only web1; the second pings web2 and db1.
12. Commit your work:

    ```bash
    git add .
    git commit -m "Grouped YAML inventory"
    git push
    ```

## Check your work

- `ansible-inventory --graph` shows web1 and web2 under `web`, db1 under `db`, and both groups under `prod`.
- `ansible 'web:!web2' --list-hosts` lists only web1.
- `ansible.cfg` points at `inventory.yml`, `inventory.ini` is gone, and `ansible all -m ansible.builtin.ping` still reaches all three hosts.

## Clean up

Delete the scratch file with `rm /tmp/ranges.ini`. Keep the fleet running for the next lab. Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
