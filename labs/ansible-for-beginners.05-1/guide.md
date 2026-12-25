# Lab: Variables, precedence and facts

**Goal:** see variable precedence for yourself by predicting which value wins before each run, override values with `-e`, read facts with `ansible_facts`, branch a task on the OS family, give every host a custom fact, and check the web servers with `register`, `set_fact` and `assert` before anything changes.

**Where and cost:** your `ansible-lab` Codespace with the fleet running. No cloud account, no cost beyond the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  ```

  The run ends with `failed=0` for all three hosts, and nginx is running on web1 and web2.
- From the host_vars and group_vars lab you have a `greeting` variable in four places: `group_vars/all.yml`, `group_vars/prod.yml`, `group_vars/web.yml` and `host_vars/web1.yml`. Check with:

  ```bash
  grep -r greeting group_vars host_vars
  ```

## 1. Predict, then run

1. Create a variables file, `vars/app.yml`:

   ```bash
   mkdir -p vars
   ```

   ```yaml
   app_name: fleet-demo
   app_version: "2.4.1"
   team:
     - Asha
     - Ben
     - Chen
   ```

   The version is quoted so YAML keeps it as text.
2. Create `vars.yml`:

   ```yaml
   ---
   - name: Explore variables and precedence
     hosts: all
     gather_facts: false
     vars_files:
       - vars/app.yml
     tasks:
       - name: Show where each host's greeting comes from
         ansible.builtin.debug:
           msg: "{{ inventory_hostname }}: {{ greeting }}"

       - name: Show values from the vars file
         ansible.builtin.debug:
           msg: "{{ app_name }} {{ app_version }}, team of {{ team | length }}, lead {{ team[0] }}"
         run_once: true

       - name: Show the magic variables
         ansible.builtin.debug:
           msg: "groups: {{ group_names | join(', ') }}; web servers: {{ groups['web'] | join(', ') }}; db port: {{ hostvars['db1']['ansible_port'] }}"
   ```

   `run_once: true` runs that task on the first host only, because the value is the same everywhere.
3. Before you run it, write down the greeting you expect for web1, web2 and db1. Then run:

   ```bash
   ansible-playbook vars.yml
   ```

   You should see:

   - `web1: Hello from web1 itself`: a host's own variable beats every group.
   - `web2: Hello from a web server`: `web` is a child of `prod`, and the more specific group wins.
   - `db1: Hello from production`: db1 is in `db` and `prod`, and only `prod` sets a greeting, which beats `all`.

   The magic-variables task shows each host's groups, the members of `web`, and db1's SSH port read from another host's variables with `hostvars`.

## 2. Play vars and extra vars

4. Add play variables. In `vars.yml`, add these two lines between `gather_facts: false` and `vars_files:`:

   ```yaml
     vars:
       greeting: Hello from the play
   ```

5. Predict again, then run:

   ```bash
   ansible-playbook vars.yml
   ```

   All three hosts now say `Hello from the play`: play variables sit above every inventory variable on the precedence ladder.
6. Override it from the command line:

   ```bash
   ansible-playbook vars.yml -e 'greeting="Hello from the command line"'
   ```

   Every host prints `Hello from the command line`. Extra vars always win.
7. Confirm what the inventory alone says, without running a play:

   ```bash
   ansible-inventory --host web2
   ```

   It lists `greeting: Hello from a web server` with web2's other merged inventory variables. Play vars and extra vars don't appear, because they aren't part of the inventory.

## 3. Read facts and branch on them

8. Create `facts.yml` with a first play:

   ```yaml
   ---
   - name: Work with facts and results
     hosts: all
     become: true
     tasks:
       - name: Summarise each host
         ansible.builtin.debug:
           msg: >-
             {{ inventory_hostname }}: {{ ansible_facts['distribution'] }}
             {{ ansible_facts['distribution_version'] }}, {{ ansible_facts['os_family'] }} family,
             {{ ansible_facts['processor_vcpus'] }} vCPUs, {{ ansible_facts['memtotal_mb'] }} MB,
             packages with {{ ansible_facts['pkg_mgr'] }}

       - name: Debian-family hosts use apt
         ansible.builtin.debug:
           msg: "{{ inventory_hostname }} installs packages with apt"
         when: ansible_facts['os_family'] == 'Debian'

       - name: Red Hat-family hosts use dnf
         ansible.builtin.debug:
           msg: "{{ inventory_hostname }} installs packages with dnf"
         when: ansible_facts['os_family'] == 'RedHat'
   ```

   The `>-` folded style joins the lines into one sentence.
9. Run it:

   ```bash
   ansible-playbook facts.yml
   ```

   The summary shows Ubuntu 24.04 for the web servers and Rocky 10 for db1. The CPU and memory figures are the same on all three, because containers share the Codespace's machine. Each branch task runs on its own family and shows `skipping` on the other.
10. See the deprecation warning for yourself. Add this temporary task at the end of the first play:

    ```yaml
        - name: Use an old-style fact name
          ansible.builtin.debug:
            msg: "{{ ansible_distribution }}"
    ```

    Run `ansible-playbook facts.yml`. The task prints the distribution, but Ansible also shows a `DEPRECATION WARNING` about `INJECT_FACTS_AS_VARS`, pointing at the line, and tells you to use `ansible_facts["fact_name"]` instead. Delete the temporary task before you go on.

## 4. Add a custom fact

11. Add these tasks at the end of the first play in `facts.yml`:

    ```yaml
        - name: The custom facts directory exists
          ansible.builtin.file:
            path: /etc/ansible/facts.d
            state: directory
            mode: "0755"

        - name: Each host carries a custom fact about its role
          ansible.builtin.copy:
            dest: /etc/ansible/facts.d/lab.fact
            content: |
              [lab]
              role={{ 'web' if 'web' in group_names else 'database' }}
              owner=platform-team
            mode: "0644"

        - name: Gather facts again to pick up the new file
          ansible.builtin.setup:
            filter: ansible_local

        - name: Show the custom fact
          ansible.builtin.debug:
            msg: "{{ inventory_hostname }} is a {{ ansible_facts['ansible_local']['lab']['lab']['role'] }} server owned by {{ ansible_facts['ansible_local']['lab']['lab']['owner'] }}"
    ```

    Facts were gathered when the play started, before the file existed, so the `setup` task gathers again to read it. In `ansible_local['lab']['lab']`, the first `lab` is the file name and the second is the INI section.
12. Run the playbook and read the last task: web1 and web2 are `web` servers, db1 is a `database` server, all owned by `platform-team`.
13. Read the custom fact ad hoc as well:

    ```bash
    ansible all -m ansible.builtin.setup -a 'filter=ansible_local'
    ```

## 5. Check before you change: register, set_fact and assert

14. Add a second play at the end of `facts.yml`:

    ```yaml
    - name: Check the web servers before changing them
      hosts: web
      become: true
      gather_facts: false
      vars:
        max_disk_pct: 90
      tasks:
        - name: Ask systemd whether nginx is running
          ansible.builtin.command: systemctl is-active nginx
          register: nginx_state
          changed_when: false
          failed_when: false

        - name: Read how full the root filesystem is
          ansible.builtin.command: df --output=pcent /
          register: disk
          changed_when: false

        - name: Keep the disk use as a number
          ansible.builtin.set_fact:
            disk_used_pct: "{{ disk.stdout_lines[1] | trim | replace('%', '') | int }}"

        - name: nginx is running and the disk has room
          ansible.builtin.assert:
            that:
              - nginx_state.stdout == 'active'
              - disk_used_pct | int < max_disk_pct | int
            fail_msg: "{{ inventory_hostname }}: nginx is {{ nginx_state.stdout }}, disk {{ disk_used_pct }}% used (limit {{ max_disk_pct }}%)"
            success_msg: "{{ inventory_hostname }}: ready, disk {{ disk_used_pct }}% used"
    ```

    `systemctl is-active` returns a non-zero code when a service is stopped, so `failed_when: false` keeps the task from failing and lets the assert report it. `df` prints a header line and then the percentage, so `stdout_lines[1]` is the number with a `%` sign.
15. Run it:

    ```bash
    ansible-playbook facts.yml
    ```

    The assert prints `web1: ready, disk ...% used` and the same for web2.
16. Break the condition. Stop nginx on web2 and run again:

    ```bash
    ansible web2 -b -m ansible.builtin.service -a 'name=nginx state=stopped'
    ansible-playbook facts.yml
    ```

    web1 passes; web2 fails with your message: `web2: nginx is inactive, disk ...% used (limit 90%)`.
17. Start nginx again, then break the other condition with an extra variable:

    ```bash
    ansible web2 -b -m ansible.builtin.service -a 'name=nginx state=started'
    ansible-playbook facts.yml -e max_disk_pct=1
    ```

    Both web servers fail with `(limit 1%)`. Values passed with `-e key=value` are strings, which is why the comparison uses `max_disk_pct | int`. Without the `int` filter, the comparison fails with an error about comparing a number with a string.

## Troubleshooting

- **`'greeting' is undefined`:** a file in `group_vars` or `host_vars` was renamed or moved. File names must match the group or host name exactly.
- **`'dict object' has no attribute 'lab'`:** the custom fact wasn't read. Check the `setup` task runs after the `copy` task, and the file ends in `.fact`.
- **The custom fact file shows as one long string:** the INI header `[lab]` is missing or indented. It must start at the beginning of the line.
- **`'<' not supported between instances`:** a comparison mixes a number and a string. Add `| int` to both sides.

## Check your work

- `ansible-playbook vars.yml` prints `Hello from the play` for all three hosts, and with `-e` it prints your command-line greeting.
- `ansible all -m ansible.builtin.setup -a 'filter=ansible_local'` shows the `lab` fact with a `role` and `owner` on web1, web2 and db1.
- `ansible-playbook facts.yml` ends with `failed=0` and prints `ready` for web1 and web2; it failed with your message when nginx was stopped on web2.

## Clean up

Make sure nginx is running on web2 again (step 17). Keep `vars.yml`, `facts.yml`, `vars/app.yml` and the custom fact files: the templates lab uses the team list. Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
