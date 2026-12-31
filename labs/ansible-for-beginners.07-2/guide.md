# Lab: Collections, requirements.yml and a database role

**Goal:** pin the collections your project uses in `collections/requirements.yml` and install them into the project; write a `mariadb` role that installs MariaDB on db1, configures it with a `community.general` module and creates an application database and user with `ansible.mariadb` modules; use `ansible.posix.authorized_key`; and scaffold a collection of your own with `ansible-creator`.

**Where and cost:** your `ansible-lab` Codespace with the fleet running and the roles from the previous lab. No cloud account, no cost beyond the free monthly Codespaces allowance. The Codespace downloads a few megabytes from Ansible Galaxy. About 35 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  ```

  The run ends with `changed=0` and `failed=0` for all three hosts.

## 1. Pin your collections

1. Create `collections/requirements.yml`:

   ```bash
   mkdir -p collections
   ```

   ```yaml
   ---
   collections:
     - name: community.general
       version: ">=14.0.0,<15.0.0"
     - name: ansible.posix
       version: ">=2.2.0,<3.0.0"
     - name: ansible.mariadb
       version: ">=6.0.0,<7.0.0"
   ```

   Each range accepts fixes and new features within one major version, and refuses the next major version, which may remove or rename things.
2. Tell Ansible to install and look for collections in the project first. Add this line under `[defaults]` in `ansible.cfg`:

   ```ini
   collections_path = ./collections
   ```

3. Keep installed collections out of Git: they can always be recreated from the requirements file.

   ```bash
   echo "collections/ansible_collections/" >> .gitignore
   ```

4. Install:

   ```bash
   ansible-galaxy collection install -r collections/requirements.yml
   ```

   It prints `Nothing to do. All requested collections are already installed`. The `ansible` package in your Codespace already bundles these collections, and Ansible found them there.
5. Install pinned copies into the project anyway:

   ```bash
   ansible-galaxy collection install -r collections/requirements.yml --force
   ```

   You see each collection downloaded from galaxy.ansible.com and installed under `collections/ansible_collections/`.
6. List what the project has, and which copy wins:

   ```bash
   ansible-galaxy collection list -p collections
   ansible-galaxy collection list community.general
   ```

   The first prints every collection Ansible can see. The last group in it, under `/workspaces/ansible-lab/collections/ansible_collections`, holds your three, with versions inside your ranges. The second lists `community.general` twice: the copy bundled with the `ansible` package and your project's copy. The listing order is not the search order: Ansible looks in `collections_path` first, so your project's copy is the one used. `ansible-doc community.general.ini_file | head -1` shows its path, inside your project.

## 2. Read the modules you'll use

7. Look at the three modules before you write the role:

   ```bash
   ansible-doc community.general.ini_file
   ansible-doc ansible.mariadb.mariadb_user
   ansible-doc ansible.posix.authorized_key
   ```

   In `mariadb_user`, find `login_unix_socket` and the requirements section: the module needs the PyMySQL library on the managed host. Press `q` to leave each page.

## 3. A mariadb role

8. Create the role:

   ```bash
   ansible-galaxy role init roles/mariadb
   ```

9. `roles/mariadb/defaults/main.yml`:

   ```yaml
   ---
   mariadb_max_connections: 100
   mariadb_bind_address: 127.0.0.1
   mariadb_databases: []
   mariadb_users: []
   ```

10. `roles/mariadb/vars/main.yml`:

    ```yaml
    ---
    mariadb_packages:
      - mariadb-server
      - python3-PyMySQL
    mariadb_service: mariadb
    mariadb_socket: /var/lib/mysql/mysql.sock
    ```

    These names are for Rocky Linux. `python3-PyMySQL` is the library the `ansible.mariadb` modules need on db1.
11. `roles/mariadb/tasks/main.yml`:

    ```yaml
    ---
    - name: MariaDB and its Python client library are installed
      ansible.builtin.package:
        name: "{{ mariadb_packages }}"
        state: present

    - name: MariaDB server settings are in place
      community.general.ini_file:
        path: /etc/my.cnf.d/zz-ansible.cnf
        section: mysqld
        option: "{{ item.option }}"
        value: "{{ item.value }}"
        mode: "0644"
      loop:
        - { option: bind-address, value: "{{ mariadb_bind_address }}" }
        - { option: max_connections, value: "{{ mariadb_max_connections }}" }
      loop_control:
        label: "{{ item.option }}"
      notify: Restart MariaDB

    - name: MariaDB is running and starts at boot
      ansible.builtin.service:
        name: "{{ mariadb_service }}"
        state: started
        enabled: true

    - name: Apply a pending restart before creating databases
      ansible.builtin.meta: flush_handlers

    - name: Application databases exist
      ansible.mariadb.mariadb_db:
        name: "{{ item }}"
        state: present
        login_unix_socket: "{{ mariadb_socket }}"
      loop: "{{ mariadb_databases }}"

    - name: Application users exist with their privileges
      ansible.mariadb.mariadb_user:
        name: "{{ item.name }}"
        password: "{{ item.password }}"
        host: "{{ item.host | default('localhost') }}"
        priv: "{{ item.priv }}"
        state: present
        login_unix_socket: "{{ mariadb_socket }}"
      loop: "{{ mariadb_users }}"
      loop_control:
        label: "{{ item.name }}"
      no_log: true
    ```

    - `ini_file` sets one option in one section of an INI-style file, idempotently. The file name starts with `zz-` so it's read after the files the package installs.
    - Connecting through the Unix socket as root works because Ansible runs these tasks with `become`, and MariaDB on Rocky Linux lets the system root user in through the socket without a password.
    - `no_log: true` keeps passwords out of the output, even with `-v`.

12. `roles/mariadb/handlers/main.yml`:

    ```yaml
    ---
    - name: Restart MariaDB
      ansible.builtin.service:
        name: "{{ mariadb_service }}"
        state: restarted
    ```

    A changed `bind-address` needs a restart; a reload isn't enough.

## 4. Use the role, and authorized_key

13. Replace the contents of `db.yml`:

    ```yaml
    ---
    - name: Configure the database server
      hosts: db
      become: true
      roles:
        - role: mariadb
          vars:
            mariadb_databases: [shop]
            mariadb_users:
              - name: shop_app
                password: lab-only-password
                priv: "shop.*:ALL"
      tasks:
        - name: Scheduler tasks for this OS family
          ansible.builtin.include_tasks:
            file: "tasks/cron_{{ ansible_facts['os_family'] }}.yml"
            apply:
              tags: [cron]
          tags: [cron]

        - name: The deploy user accepts the lab key
          ansible.posix.authorized_key:
            user: deploy
            key: "{{ lookup('ansible.builtin.file', '.lab/ansible_key.pub') }}"
            state: present
    ```

    The password sits in the playbook in plain text for now. The Vault lab moves it into an encrypted file.

    `lookup('ansible.builtin.file', ...)` reads the public key on the control node, your Codespace, and `authorized_key` adds it to `/home/deploy/.ssh/authorized_keys` on db1, creating the folder with the right permissions.
14. Run it:

    ```bash
    ansible-playbook db.yml
    ```

    The packages, the two `ini_file` items, the service, `RUNNING HANDLER [mariadb : Restart MariaDB]`, the `shop` database and the user all report `changed`. The user task prints `(censored due to no_log)` instead of the item.
15. Run it again: `changed=0`.
16. Check the result from the database server:

    ```bash
    ansible db -b -a "mariadb -e 'SHOW DATABASES; SELECT user, host FROM mysql.user;'"
    ansible db -b -a "mariadb -u shop_app -plab-only-password -e 'SELECT CURRENT_USER()' shop"
    ```

    The first lists `shop` and the `shop_app` user; the second logs in as the application user and prints `shop_app@localhost`.
17. Check the key: `ansible db -b -a 'cat /home/deploy/.ssh/authorized_keys'` prints the lab's public key.

## 5. Scaffold your own collection

18. Create a collection outside the lab repository, so it doesn't end up in your commits:

    ```bash
    mkdir -p ~/collection-demo && cd ~/collection-demo
    ansible-creator init collection labteam.fleet ./labteam/fleet
    ls labteam/fleet
    ```

    Look at the layout: `galaxy.yml` holds the namespace, name, version and dependencies; `meta/runtime.yml` holds `requires_ansible` and redirects; `plugins/modules/` is where modules go; `roles/` already contains a sample role; and there are folders for `docs/`, `tests/` and `changelogs/`, plus CI and devcontainer files.
19. Build it:

    ```bash
    cd labteam/fleet
    ansible-galaxy collection build
    ```

    It writes `labteam-fleet-1.0.0.tar.gz`, the file you would publish to Galaxy or a private hub.
20. Go back to the lab:

    ```bash
    cd /workspaces/ansible-lab
    ```

## Troubleshooting

- **`A MySQL module is required: for Python 3.x, PyMySQL`:** the `python3-PyMySQL` package isn't installed on db1, or the install task comes after the database tasks.
- **`Access denied for user 'root'@'localhost'`:** the tasks aren't running with `become`, or `login_unix_socket` is missing.
- **`couldn't resolve module/action 'ansible.mariadb.mariadb_db'`:** the collection isn't installed where Ansible looks. Check `collections_path` in `ansible.cfg` and run `ansible-galaxy collection list ansible.mariadb`.
- **The version range is ignored on the command line:** quote it, for example `'community.general:>=14.0.0,<15.0.0'`; unquoted, the shell treats `<` and `>` as redirects.

## Check your work

- `ansible-galaxy collection list -p collections` shows `ansible.mariadb`, `ansible.posix` and `community.general` with versions inside your ranges.
- The `shop` database and `shop_app` user exist on db1, and the user can log in.
- `ansible-playbook site.yml` reports `changed=0` and `failed=0` for all three hosts.

## Clean up

Keep the role and the requirements file. Commit your work (the installed collections are ignored):

```bash
git add -A && git commit -m "Pinned collections and a mariadb role"
rm -rf ~/collection-demo
```

Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
