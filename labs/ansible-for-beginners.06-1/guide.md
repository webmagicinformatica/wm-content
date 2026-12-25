# Lab: Conditionals, loops and handlers on mixed Linux

**Goal:** write one play that configures both Ubuntu and Rocky Linux by branching on `ansible_facts['os_family']`, create team accounts from a list of dictionaries with a loop, install packages with a list instead of a loop, move the nginx reload into a handler, and check the site with `uri` and `until` after `flush_handlers`.

**Where and cost:** your `ansible-lab` Codespace with the fleet running and `site.yml` from the templates lab. No cloud account, no cost beyond the free monthly Codespaces allowance. About 35 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  ```

  The run ends with `changed=0` for all three hosts. Your web play has the `nginx is configured` template task with `register: nginx_conf`, and a `nginx reloads when its configuration changed` task at the end.

## 1. One play for two Linux families

1. Create `vars/users.yml` with the team as a list of dictionaries:

   ```yaml
   team_users:
     - name: asha
       comment: Asha Rao
       admin: true
     - name: ben
       comment: Ben Okafor
       admin: false
     - name: chen
       comment: Chen Wei
       admin: false
       shell: /usr/sbin/nologin
   ```

2. Create `common.yml`:

   ```yaml
   ---
   - name: Common setup for every server
     hosts: all
     become: true
     vars_files:
       - vars/users.yml
     vars:
       common_packages: [git, tree, rsync]
     tasks:
       - name: The apt cache is fresh on Debian-family hosts
         ansible.builtin.apt:
           update_cache: true
           cache_valid_time: 3600
         when: ansible_facts['os_family'] == 'Debian'

       - name: Common tools are installed
         ansible.builtin.package:
           name: "{{ common_packages }}"
           state: present

       - name: Vim is installed on Debian-family hosts
         ansible.builtin.package:
           name: vim
           state: present
         when: ansible_facts['os_family'] == 'Debian'

       - name: Vim is installed on Red Hat-family hosts
         ansible.builtin.package:
           name: vim-enhanced
           state: present
         when: ansible_facts['os_family'] == 'RedHat'
   ```

   - The apt cache task only makes sense on Ubuntu, so it has a `when` on the OS family. `cache_valid_time` skips the update if the cache is less than an hour old, which keeps the task idempotent.
   - The package names are passed as one list, so apt or dnf runs once per host instead of three times.
   - Vim has a different package name on each family, so there are two tasks with opposite conditions.

3. Run it:

   ```bash
   ansible-playbook common.yml
   ```

   Watch the conditional tasks: the apt task shows `skipping: [db1]`, the Ubuntu vim task skips db1, and the Rocky vim task skips web1 and web2. The recap counts these under `skipped`.

## 2. Team accounts from a loop

4. The admin group is `sudo` on Ubuntu and `wheel` on Rocky Linux. Work it out once per host, then create the accounts. Add these tasks at the end of `common.yml`:

   ```yaml
       - name: Work out the admin group for this OS family
         ansible.builtin.set_fact:
           admin_group: "{{ 'sudo' if ansible_facts['os_family'] == 'Debian' else 'wheel' }}"

       - name: Team accounts exist
         ansible.builtin.user:
           name: "{{ item.name }}"
           comment: "{{ item.comment }}"
           shell: "{{ item.shell | default('/bin/bash') }}"
           groups: "{{ [admin_group] if item.admin else [] }}"
           append: true
           state: present
         loop: "{{ team_users }}"
         loop_control:
           label: "{{ item.name }}"
   ```

   - `item` is the current user's dictionary, and `item.name` reads one field.
   - `default('/bin/bash')` covers users without a `shell` key; chen gets `/usr/sbin/nologin`.
   - Only users with `admin: true` join the admin group. `append: true` adds the group without removing any others the user has.
   - `label` prints just the name for each item instead of the whole dictionary.

5. Run it, then run it again:

   ```bash
   ansible-playbook common.yml
   ansible-playbook common.yml
   ```

   The first run shows `changed: [web1] => (item=asha)` and so on, one line per user per host. The second run reports `changed=0` everywhere.
6. Check the accounts:

   ```bash
   ansible all -a 'id asha'
   ansible all -a 'getent passwd chen'
   ```

   asha is in `sudo` on web1 and web2 and in `wheel` on db1; chen's shell is `/usr/sbin/nologin` everywhere.

## 3. Move the reload into a handler

7. In `site.yml`, find the `nginx is configured` task and replace `register: nginx_conf` with:

   ```yaml
         notify: Reload nginx
   ```

8. Delete the `nginx reloads when its configuration changed` task from the end of the web play, and add a `handlers:` section in its place, at the same indentation as `tasks:`:

   ```yaml
     handlers:
       - name: Reload nginx
         ansible.builtin.service:
           name: nginx
           state: reloaded
   ```

   The handler name must match the `notify` text exactly. A typo makes the run stop with `The requested handler ... was not found`.
9. Run the playbook:

   ```bash
   ansible-playbook site.yml
   ```

   Nothing changed, so nothing notified the handler: there's no `RUNNING HANDLER` line and the recap shows `changed=0`.
10. Change the template. In `templates/nginx.conf.j2`, change `worker_connections 768;` to:

    ```text
        worker_connections 1024;
    ```

11. Run again:

    ```bash
    ansible-playbook site.yml
    ```

    `nginx is configured` reports `changed` on both web servers, and near the end you see `RUNNING HANDLER [Reload nginx]` with one `changed` line per web server. Even if several tasks had notified it, it would run once per host.
12. Run once more. No change, no handler, `changed=0`.

## 4. Flush handlers and wait for the site

13. A check that the site works should run after the reload, not before it. Add these two tasks at the end of the web play's `tasks:`, just above `handlers:`:

    ```yaml
        - name: Apply any pending reload before checking the site
          ansible.builtin.meta: flush_handlers

        - name: The site answers on this server
          ansible.builtin.uri:
            url: "http://localhost:{{ http_port }}/"
            return_content: true
          register: home_page
          until: home_page.status == 200 and inventory_hostname in home_page.content
          retries: 5
          delay: 2
    ```

    `flush_handlers` runs the queued reload right there. The `uri` task runs on each web server and asks its own nginx for the home page, retrying up to five times, two seconds apart, until it answers with status 200 and the page contains the server's name.
14. Change `worker_connections` back to `768` in the template and run:

    ```bash
    ansible-playbook site.yml
    ```

    The order in the output is: `nginx is configured` changed, `Apply any pending reload before checking the site`, `RUNNING HANDLER [Reload nginx]`, then `The site answers on this server` with `ok` for both servers.

## Troubleshooting

- **`No package vim-enhanced available` on web1:** the two vim tasks have their conditions swapped. Ubuntu uses `vim`, Rocky Linux uses `vim-enhanced`.
- **`'admin_group' is undefined`:** the `set_fact` task must come before the users task.
- **`Group wheel does not exist` on an Ubuntu host:** the `set_fact` condition is wrong; print `admin_group` with debug.
- **The handler never runs:** the `notify` text and the handler `name` differ, or the template didn't change. Use `--diff` to see whether the file changed.
- **The uri task fails after five retries:** run `curl -s http://localhost:8081` from the Codespace and `ansible web -b -a 'systemctl status nginx --no-pager'` to see whether nginx is running.

## Check your work

- `ansible all -a 'id asha'` shows `sudo` on web1 and web2 and `wheel` on db1, and ben and chen exist on all three hosts.
- A template change produced exactly one `RUNNING HANDLER [Reload nginx]` per web server, and an unchanged run produced none.
- `ansible-playbook site.yml` and `ansible-playbook common.yml` both report `changed=0` and `failed=0`, with `The site answers on this server` passing on web1 and web2.

## Clean up

Keep the accounts, `common.yml` and the handler: later labs build on them. Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
