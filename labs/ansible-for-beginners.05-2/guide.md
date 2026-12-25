# Lab: Templates for the web stack

**Goal:** replace the fixed home page and nginx's stock configuration with Jinja2 templates. The page shows each server's name, its OS from facts and the team list; the nginx configuration takes its port from a variable, has an optional status page switched on by an `if`, and is checked with `nginx -t` before it replaces the live file. You will use the filters `default`, `upper`, `join`, `sort` and `to_nice_yaml`, the `ansible_managed` header, and preview every change with `--check --diff`.

**Where and cost:** your `ansible-lab` Codespace with the fleet running, `site.yml` from the first playbook lab and `vars/app.yml` from the variables lab. No cloud account, no cost beyond the free monthly Codespaces allowance. About 35 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  cat vars/app.yml
  ```

  The run ends with `failed=0`, and `vars/app.yml` holds `app_name`, `app_version` and the `team` list.

## 1. Template the home page

1. Create a `templates` folder next to `site.yml`. The template module looks there by default:

   ```bash
   mkdir -p templates
   ```

2. Create `templates/index.html.j2`:

   ```jinja
   <!-- {{ ansible_managed }} -->
   <h1>Hello from {{ inventory_hostname }}</h1>
   <p>Running {{ ansible_facts['distribution'] }} {{ ansible_facts['distribution_version'] }} in {{ environment_name | default('an unnamed environment') | upper }}.</p>
   <p>{{ app_name }} {{ app_version }} is looked after by {{ team | join(', ') }}.</p>
   <ul>
   {% for person in team | sort %}
     <li>{{ person }}</li>
   {% endfor %}
   </ul>
   ```

   - `ansible_managed` expands to `Ansible managed`, a warning that hand edits will be overwritten.
   - `environment_name` comes from `group_vars/prod.yml`. `default(...)` covers hosts that don't set it, and `upper` capitalises it.
   - `join` turns the list into one line; the `for` loop writes one list item per person, sorted.

3. In `site.yml`, give the web play the variables file. Add these lines to the first play, between `become: true` and `tasks:`:

   ```yaml
     vars_files:
       - vars/app.yml
   ```

4. Replace the task `The home page names this server` (the one that uses `copy` with `content:`) with:

   ```yaml
       - name: The home page describes this server
         ansible.builtin.template:
           src: index.html.j2
           dest: /var/www/html/index.html
           owner: root
           group: root
           mode: "0644"
   ```

5. Preview the change on one server:

   ```bash
   ansible-playbook site.yml --check --diff --limit web1
   ```

   The diff shows the old two-line page replaced by the new one, with web1's OS and the team filled in. Nothing changes yet.

## 2. Template the nginx configuration

6. Create `templates/nginx.conf.j2`, a complete main configuration file for nginx:

   ```jinja
   # {{ ansible_managed }}
   user www-data;
   worker_processes auto;
   pid /run/nginx.pid;
   include /etc/nginx/modules-enabled/*.conf;

   events {
       worker_connections 768;
   }

   http {
       include /etc/nginx/mime.types;
       default_type application/octet-stream;
       access_log /var/log/nginx/access.log;
       error_log /var/log/nginx/error.log;

       server {
           listen {{ http_port | default(80) }} default_server;
           server_name {{ inventory_hostname }};
           root /var/www/html;
           index index.html;
   {% if enable_status_page | default(false) %}

           location = /status {
               stub_status;
           }
   {% endif %}
       }
   }
   ```

   `http_port` is already 80 in `group_vars/web.yml`. The `location` block appears only when `enable_status_page` is true. This file has its own `server` block and no longer includes Ubuntu's default site, so the IPv4-only `lineinfile` task from the first playbook lab isn't needed any more.
7. In `site.yml`, replace the task `The default site listens on IPv4 only` with:

   ```yaml
       - name: nginx is configured
         ansible.builtin.template:
           src: nginx.conf.j2
           dest: /etc/nginx/nginx.conf
           owner: root
           group: root
           mode: "0644"
           validate: nginx -t -c %s
         register: nginx_conf
   ```

   `validate` runs `nginx -t` on the new file before it replaces the live one; `%s` is the path of the new file. `register` keeps the result so a later task can tell whether the file changed.
8. A running nginx only reads a new configuration when it reloads. Add this task at the end of the web play, after `nginx is running and starts at boot`:

   ```yaml
       - name: nginx reloads when its configuration changed
         ansible.builtin.service:
           name: nginx
           state: reloaded
         when: nginx_conf is changed
   ```

   It runs only when the template changed the file. The handlers lesson shows the standard way to do this; for now, `register` and `is changed` do the job.
9. Switch on the status page with a play variable. Add to the web play, after the `vars_files` lines:

   ```yaml
     vars:
       enable_status_page: true
   ```

## 3. Write an app settings file with to_nice_yaml

10. Add an `app_config` dictionary under the play's `vars:`, below `enable_status_page`:

    ```yaml
        app_config:
          name: "{{ app_name }}"
          version: "{{ app_version }}"
          port: 8000
          features: [search, basket]
    ```

11. Create `templates/app.yml.j2`:

    ```jinja
    # {{ ansible_managed }}
    {{ app_config | to_nice_yaml }}
    ```

12. Add a task after the home page task:

    ```yaml
        - name: The app settings file exists
          ansible.builtin.template:
            src: app.yml.j2
            dest: /opt/app/settings.yml
            owner: deploy
            group: deploy
            mode: "0640"
    ```

    `/opt/app` and the `deploy` user come from the ad hoc lab.

## 4. Preview, apply and check

13. Check the syntax and preview everything on one server:

    ```bash
    ansible-playbook site.yml --syntax-check
    ansible-playbook site.yml --check --diff --limit web1
    ```

    Read the diffs: the stock `nginx.conf` is replaced by your shorter file with `listen 80 default_server;` and the `/status` block, and the settings file is new. In check mode `nginx reloads when its configuration changed` also runs, because the template reports that it would change.
14. Apply it:

    ```bash
    ansible-playbook site.yml
    ```

    The template tasks and the reload report `changed` on web1 and web2.
15. Check the results:

    ```bash
    curl -s http://localhost:8081
    curl -s http://localhost:8082/status
    ansible web1 -b -a 'cat /opt/app/settings.yml'
    ```

    The page names web1, says `Running Ubuntu 24.04 in PRODUCTION`, and lists Asha, Ben and Chen. The status page prints `Active connections: 1` and request counters. The settings file is tidy YAML under the `Ansible managed` line.
16. Run again:

    ```bash
    ansible-playbook site.yml
    ```

    The recap shows `changed=0` for all three hosts, and the reload task shows `skipping` because the configuration didn't change.

## 5. See validation protect you

17. Try to deploy a broken configuration on web1 by passing a port that isn't a number:

    ```bash
    ansible-playbook site.yml --limit web1 -e http_port=eighty
    ```

    The `nginx is configured` task fails with `failed to validate`, and the error contains nginx's own message about the `listen` directive.
18. Confirm the live file wasn't touched and the site still works:

    ```bash
    ansible web1 -b -a 'grep listen /etc/nginx/nginx.conf'
    curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8081
    ```

    The file still says `listen 80 default_server;` and the page returns `200`.

## Troubleshooting

- **`Could not find or access 'index.html.j2'`:** the `templates` folder must sit next to `site.yml`, and `src` gives only the file name.
- **`'app_name' is undefined`:** the `vars_files` lines are missing from the web play, or they're in the database play.
- **The page shows the literal `{{ inventory_hostname }}`:** the task still uses `copy`. Templates need the `template` module.
- **`failed to validate` on a normal run:** read the nginx message in the error; it names the line of the rendered file. A missing `;` or `}` in the template is the usual cause.
- **The status page returns 404:** `enable_status_page` isn't true for the play, or nginx wasn't reloaded. Run the playbook again and check the reload task ran.

## Check your work

- `curl -s http://localhost:8081` and `curl -s http://localhost:8082` show each server's own name, `Ubuntu 24.04`, `PRODUCTION` and the team list.
- `curl -s http://localhost:8082/status` prints `Active connections`.
- The run with `-e http_port=eighty` failed at validation and left the live `nginx.conf` unchanged.
- A normal run of `ansible-playbook site.yml` reports `changed=0` and `failed=0` for web1, web2 and db1.

## Clean up

Keep the templates and `site.yml`: the next labs build on them. Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
