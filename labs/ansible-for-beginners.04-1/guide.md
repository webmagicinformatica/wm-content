# Lab: Your first playbook: nginx on the web nodes

**Goal:** write your first playbook, `site.yml`. One play installs nginx on the two web servers, writes a home page that names each server and starts the service; a second play installs and starts cron on the database server. You will check the playbook before running it, read the PLAY RECAP, open the pages, and prove the playbook is idempotent with a second run.

**Where and cost:** your `ansible-lab` Codespace with the fleet running. No cloud account, no cost beyond the free monthly Codespaces allowance. About 35 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible all -m ansible.builtin.ping
  ```

  All three hosts answer `pong`.
- Your `inventory.yml` has the `web` group (web1, web2) and the `db` group (db1) from the inventory lab, and `ansible.cfg` points at it.

## 1. Write the web play

1. Create `site.yml` in the top folder of the repository, next to `ansible.cfg`, with this content:

   ```yaml
   ---
   - name: Configure the web servers
     hosts: web
     become: true
     tasks:
       - name: nginx is installed
         ansible.builtin.package:
           name: nginx
           state: present

       - name: The default site listens on IPv4 only
         ansible.builtin.lineinfile:
           path: /etc/nginx/sites-available/default
           regexp: '^\s*listen \[::\]:80'
           state: absent

       - name: The home page names this server
         ansible.builtin.copy:
           content: |
             <h1>Hello from {{ inventory_hostname }}</h1>
             <p>Configured by Ansible.</p>
           dest: /var/www/html/index.html
           owner: root
           group: root
           mode: "0644"

       - name: nginx is running and starts at boot
         ansible.builtin.service:
           name: nginx
           state: started
           enabled: true
   ```

   Read it top to bottom before you run it:

   - `hosts: web` targets both web servers; `become: true` runs every task through sudo, because installing packages needs root.
   - Each task name says what should be true afterwards, and each task calls one module by its full name.
   - Ubuntu's default nginx site also listens on IPv6 (`listen [::]:80`). Containers often have no IPv6, and then nginx refuses to start. The `lineinfile` task removes that one line so nginx listens on IPv4 only.
   - `{{ inventory_hostname }}` is replaced with each host's inventory name, so each server gets its own page.

## 2. Check it before you run it

2. Check the syntax:

   ```bash
   ansible-playbook site.yml --syntax-check
   ```

   It prints `playbook: site.yml` and nothing else. A YAML mistake prints the file, line and column instead; fix the indentation and try again.
3. List what would run:

   ```bash
   ansible-playbook site.yml --list-hosts
   ansible-playbook site.yml --list-tasks
   ```

   The first shows `web1` and `web2` under the play; the second shows the four task names in order. Neither command contacts a server.

## 3. Run it and read the recap

4. Run the playbook:

   ```bash
   ansible-playbook site.yml
   ```

   Watch the output. `Gathering Facts` comes first, then each task header with one line per host. Each task finishes on both servers before the next task starts.
5. Read the PLAY RECAP at the end. You should see something like:

   ```text
   web1  : ok=5  changed=4  unreachable=0  failed=0  skipped=0  rescued=0  ignored=0
   web2  : ok=5  changed=4  unreachable=0  failed=0  skipped=0  rescued=0  ignored=0
   ```

   `ok` counts every successful task including fact gathering, `changed` counts the tasks that changed something, and `failed` and `unreachable` are zero. Check the exit code too:

   ```bash
   echo $?
   ```

   It prints `0`. A failed host would make it non-zero.

## 4. Open the pages

6. The fleet forwards port 8081 to web1 and 8082 to web2. Check both:

   ```bash
   curl -s http://localhost:8081
   curl -s http://localhost:8082
   ```

   The first prints `Hello from web1`, the second `Hello from web2`.
7. Open the **Ports** tab in VS Code, find port 8081, and select the globe icon to open the page in your browser. Do the same for 8082.

## 5. Prove it's idempotent

8. Run exactly the same command again:

   ```bash
   ansible-playbook site.yml
   ```

   Every task reports `ok` and the recap shows `changed=0` for both servers. Nothing needed doing, so nothing was done.

## 6. Add a play for the database server

9. Add a second play at the end of `site.yml`. It starts at the left margin, at the same level as the first play's `- name:`:

   ```yaml
   - name: Configure the database server
     hosts: db
     become: true
     tasks:
       - name: cron is installed
         ansible.builtin.package:
           name: cronie
           state: present

       - name: cron is running and starts at boot
         ansible.builtin.service:
           name: crond
           state: started
           enabled: true
   ```

   On Rocky Linux the cron package is called `cronie` and its service is `crond`. The `package` module picks dnf here and apt on the web servers, but package and service names still differ between distributions.
10. Check and run it:

    ```bash
    ansible-playbook site.yml --list-hosts
    ansible-playbook site.yml
    ```

    The first play reports `changed=0` on the web servers; the new play changes db1.
11. Confirm cron is running on db1:

    ```bash
    ansible db -a 'systemctl is-active crond'
    ```

    It prints `active`.
12. Run the whole playbook once more. All three hosts show `changed=0`.

## Troubleshooting

- **`nginx.service failed` on the start task:** look at the reason with `ansible web -b -a 'journalctl -u nginx --no-pager -n 5'`. If it mentions `[::]:80` or `Address family not supported`, the IPv4-only task is missing or its `regexp` has a typo. If it mentions port 80 already in use, another web server is running in the container.
- **`Missing sudo password` or permission errors:** `become: true` is missing or mis-indented; it belongs at play level, lined up with `hosts:`.
- **`curl: (7) Failed to connect`:** check `docker compose ps` in the `fleet` folder shows web1 and web2 running with ports 8081 and 8082.
- **A YAML error pointing at the second play:** the second `- name:` must start in the first column, like the first play.

## Check your work

- `curl -s http://localhost:8081` and `curl -s http://localhost:8082` print `Hello from web1` and `Hello from web2`.
- `ansible db -a 'systemctl is-active crond'` prints `active`.
- A run of `ansible-playbook site.yml` reports `changed=0` and `failed=0` for web1, web2 and db1.

## Clean up

Keep `site.yml`, nginx and cron: the next labs build on them. Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
