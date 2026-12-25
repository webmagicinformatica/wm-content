# Lab: host_vars, group_vars and ansible.cfg

**Goal:** move every connection setting out of the inventory into `group_vars` and `host_vars`, prove which value wins when a host and its groups disagree, and finish a clean project `ansible.cfg` that you check with `ansible-config`.

**Where and cost:** your `ansible-lab` Codespace with the fleet running, continuing from the inventory lab. No cloud account, no cost beyond the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- In the Codespace terminal, go to the project and check the fleet:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-inventory --graph
  ```

  The graph shows `prod` with `web` (web1, web2) and `db` (db1). `ansible.cfg` points at `inventory.yml`.

## 1. Strip the inventory down to groups

1. Replace `inventory.yml` with a version that only says who is in which group:

   ```yaml
   # The lab fleet: who is in which group. How to reach each host is in group_vars and host_vars.
   all:
     children:
       prod:
         children:
           web:
             hosts:
               web1:
               web2:
           db:
             hosts:
               db1:
   ```

   A host with nothing after its colon is fine in YAML: it simply has no variables in this file.
2. Try a ping now:

   ```bash
   ansible all -m ansible.builtin.ping
   ```

   All three hosts are `UNREACHABLE`: Ansible tried to connect to hosts called `web1`, `web2` and `db1` on port 22, which don't exist outside Docker. You just removed the information it needs, and the next steps put it back in a better place.

## 2. Add group_vars and host_vars

3. Create the folders and the variables every host shares:

   ```bash
   mkdir -p group_vars host_vars
   cat > group_vars/all.yml <<'EOF'
   # Every host in the lab fleet
   ansible_host: 127.0.0.1
   ansible_user: ansible
   greeting: Hello from the fleet
   EOF
   ```

4. Give each host its own SSH port:

   ```bash
   printf 'ansible_port: 2221\n' > host_vars/web1.yml
   printf 'ansible_port: 2222\n' > host_vars/web2.yml
   printf 'ansible_port: 2223\n' > host_vars/db1.yml
   ```

5. `ansible_user` now lives in `group_vars/all.yml`, so remove the `remote_user = ansible` line from `ansible.cfg`, then ping again:

   ```bash
   sed -i '/^remote_user/d' ansible.cfg
   ansible all -m ansible.builtin.ping
   ```

   All three hosts answer `pong` again.

## 3. Prove which value wins

6. Set the same variable, `greeting`, at three more levels:

   ```bash
   cat > group_vars/prod.yml <<'EOF'
   environment_name: production
   greeting: Hello from production
   EOF
   cat > group_vars/web.yml <<'EOF'
   greeting: Hello from a web server
   http_port: 80
   EOF
   printf 'greeting: Hello from web1 itself\n' >> host_vars/web1.yml
   ```

   Now `all`, `prod` (the parent group), `web` (the child group) and web1's own file each set `greeting`.
7. Before you run the next command, write down what you expect each host to print. Then check:

   ```bash
   ansible all -m ansible.builtin.debug -a var=greeting
   ```

   web1 prints `Hello from web1 itself` (a host beats every group), web2 prints `Hello from a web server` (the child group `web` beats its parent `prod`), and db1 prints `Hello from production` (`prod` beats `all`).
8. See everything web1 ends up with, merged:

   ```bash
   ansible-inventory --host web1
   ```

   The JSON lists `ansible_host`, `ansible_port: 2221`, `ansible_user`, `environment_name`, `greeting` and `http_port: 80`. Run it for `db1` and `http_port` is missing, because db1 is not in `web`.
9. Make a deliberate mistake: rename `group_vars/web.yml` to a name that matches no group, and run the debug command again:

   ```bash
   mv group_vars/web.yml group_vars/webservers.yml
   ansible all -m ansible.builtin.debug -a var=greeting
   mv group_vars/webservers.yml group_vars/web.yml
   ```

   web2 now prints `Hello from production`: the file was silently ignored because no group is called `webservers`. The last command puts it back.

## 4. Finish the project ansible.cfg

10. Replace `ansible.cfg` with the project's settings:

    ```ini
    [defaults]
    inventory = inventory.yml
    private_key_file = .lab/ansible_key
    # The lab containers get new SSH host keys whenever they are rebuilt.
    # Never turn this off for real servers.
    host_key_checking = False
    interpreter_python = auto_silent
    forks = 10
    # Print task results in playbook output as YAML instead of JSON
    result_format = yaml
    ```

11. Ask Ansible which settings differ from the defaults, and where each one comes from:

    ```bash
    ansible-config dump --only-changed -t base
    ```

    Each line names a setting, the file it came from in brackets, and its value: `CONFIG_FILE() = /workspaces/ansible-lab/ansible.cfg`, `DEFAULT_FORKS(...ansible.cfg) = 10`, `DEFAULT_HOST_LIST(...) = ['/workspaces/ansible-lab/inventory.yml']`, `HOST_KEY_CHECKING(...) = False` and so on. Relative paths in the file have become full paths, starting from the file's own folder. (`-t base` limits the list to core settings. Without it, ansible-config also loads every plugin and prints harmless deprecation warnings about the `oneline` and `tree` callbacks.)
12. Override one setting with an environment variable:

    ```bash
    ANSIBLE_FORKS=3 ansible-config dump --only-changed -t base | grep FORKS
    ```

    It prints `DEFAULT_FORKS(env: ANSIBLE_FORKS) = 3`: the environment beats the file.

## 5. See the search order in action

13. Run Ansible from another folder:

    ```bash
    cd /tmp
    ansible --version | grep 'config file'
    ansible web --list-hosts
    ```

    The config file line says `None`, and Ansible warns that no inventory was parsed and that `web` matched nothing: outside the project folder, your `ansible.cfg` isn't found.
14. Point at it explicitly with `ANSIBLE_CONFIG`:

    ```bash
    ANSIBLE_CONFIG=/workspaces/ansible-lab/ansible.cfg ansible web --list-hosts
    cd /workspaces/ansible-lab
    ```

    Now web1 and web2 are listed, from `/tmp`, because the file's relative paths start at its own folder.
15. Commit your work:

    ```bash
    git add .
    git commit -m "Variables in group_vars and host_vars, project ansible.cfg"
    git push
    ```

## Check your work

- `ansible-inventory --host web1` shows web1's own `greeting`, `ansible_port: 2221` and `http_port: 80`.
- `ansible-config dump --only-changed -t base` lists your settings from `/workspaces/ansible-lab/ansible.cfg`.
- `inventory.yml` contains only groups and host names, and `ansible all -m ansible.builtin.ping` reaches all three hosts.

## Clean up

Nothing to clean up: keep the variables and the fleet for the next lab. Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
