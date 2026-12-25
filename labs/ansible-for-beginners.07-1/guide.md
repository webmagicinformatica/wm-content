# Lab: Refactor the web stack into roles

**Goal:** turn the playbooks you've built into two roles, `common` and `nginx`, with settings in `defaults`, internal values in `vars`, task files per concern, the handler inside the role, and an argument spec that validates the nginx role's options. The refactor is a success when the servers don't notice: the run after it reports `changed=0`.

**Where and cost:** your `ansible-lab` Codespace with the fleet running, and the layout from the blocks and tags lab (`site.yml`, `web.yml`, `db.yml`, `common.yml`, `tasks/`, `templates/`). No cloud account, no cost beyond the free monthly Codespaces allowance. About 40 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  ansible-playbook common.yml
  ```

  Both runs end with `changed=0` and `failed=0`.
- Commit your work so far, so you can compare or go back:

  ```bash
  git add -A && git commit -m "Before roles"
  ```

## 1. Create the role skeletons

1. Create both roles:

   ```bash
   ansible-galaxy role init roles/common
   ansible-galaxy role init roles/nginx
   find roles -type f | sort
   ```

   Each role gets `defaults/`, `handlers/`, `meta/`, `tasks/` and `vars/` folders with `main.yml` files, a `tests/` folder with `inventory` and `test.yml`, and a `README.md`. It also gets empty `files/` and `templates/` folders, which `find -type f` doesn't show because they hold no files yet.

## 2. The common role

2. Put the settings users may change in `roles/common/defaults/main.yml`:

   ```yaml
   ---
   # Tools every server gets. Override per group in group_vars.
   common_packages:
     - git
     - tree
     - rsync

   # Accounts to create: name, comment, admin (true or false), optional shell.
   common_users: []
   ```

3. Put the internal per-family values in `roles/common/vars/main.yml`:

   ```yaml
   ---
   # Internal values per OS family. Not meant to be overridden.
   common_admin_groups:
     Debian: sudo
     RedHat: wheel
   common_vim_packages:
     Debian: vim
     RedHat: vim-enhanced
   ```

   These mappings replace the two vim tasks and the `set_fact` from the handlers lab: the role looks up the right name with the OS family as the key.
4. Replace `roles/common/tasks/main.yml` with:

   ```yaml
   ---
   - name: The apt cache is fresh on Debian-family hosts
     ansible.builtin.apt:
       update_cache: true
       cache_valid_time: 3600
     when: ansible_facts['os_family'] == 'Debian'

   - name: Common tools are installed
     ansible.builtin.package:
       name: "{{ common_packages + [common_vim_packages[ansible_facts['os_family']]] }}"
       state: present

   - name: Team accounts exist
     ansible.builtin.user:
       name: "{{ item.name }}"
       comment: "{{ item.comment | default(omit) }}"
       shell: "{{ item.shell | default('/bin/bash') }}"
       groups: "{{ [common_admin_groups[ansible_facts['os_family']]] if item.admin | default(false) else [] }}"
       append: true
       state: present
     loop: "{{ common_users }}"
     loop_control:
       label: "{{ item.name }}"

   - name: The deploy user exists
     ansible.builtin.user:
       name: deploy
       shell: /bin/bash
       state: present

   - name: The message of the day says who manages this server
     ansible.builtin.copy:
       content: "Managed by Ansible. Ask the platform team before editing.\n"
       dest: /etc/motd
       owner: root
       group: root
       mode: "0644"

   - name: The application folder exists
     ansible.builtin.file:
       path: /opt/app
       state: directory
       owner: deploy
       group: deploy
       mode: "0750"

   - name: SSH refuses password logins
     ansible.builtin.lineinfile:
       path: /etc/ssh/sshd_config
       regexp: '^#?PasswordAuthentication'
       line: PasswordAuthentication no
       validate: /usr/sbin/sshd -t -f %s
   ```

   - `default(omit)` leaves the option out entirely when a user has no comment.
   - The last four tasks are the changes you made by hand with ad hoc commands in the ad hoc lab: the `deploy` user, the message of the day, `/opt/app` and the SSH setting. Your servers already have them, so these tasks report `ok`, but a rebuilt server would be missing them. Anything you change by hand and want to keep belongs in code.
5. Replace the contents of `common.yml` with a play that uses the role:

   ```yaml
   ---
   - name: Common setup for every server
     hosts: all
     become: true
     vars_files:
       - vars/users.yml
     roles:
       - role: common
         vars:
           common_users: "{{ team_users }}"
   ```

6. Run it:

   ```bash
   ansible-playbook common.yml
   ```

   Task names now start with the role's name, such as `TASK [common : Team accounts exist]`, and the recap shows `changed=0`: the role does exactly what the old play did, plus the hand-made changes, which are already in place.

## 3. The nginx role

7. Move the two nginx templates into the role:

   ```bash
   mkdir -p roles/nginx/templates
   mv templates/nginx.conf.j2 templates/index.html.j2 roles/nginx/templates/
   ```

   `templates/app.yml.j2` stays where it is: the app settings file isn't nginx's business.
8. Set the defaults in `roles/nginx/defaults/main.yml`:

   ```yaml
   ---
   nginx_port: 80
   nginx_worker_connections: 768
   nginx_status_page: false
   nginx_site_title: "{{ inventory_hostname }}"
   nginx_team: []
   nginx_app_name: ""
   ```

9. And the internal values in `roles/nginx/vars/main.yml`:

   ```yaml
   ---
   nginx_config_path: /etc/nginx/nginx.conf
   nginx_web_root: /var/www/html
   ```

10. Rename the variables in the templates to the role's prefixed names. In `roles/nginx/templates/nginx.conf.j2`, change these lines:

    ```jinja
    worker_connections {{ nginx_worker_connections }};
    listen {{ nginx_port }} default_server;
    root {{ nginx_web_root }};
    {% if nginx_status_page %}
    ```

    Replace `roles/nginx/templates/index.html.j2` with:

    ```jinja
    <!-- {{ ansible_managed }} -->
    <h1>Hello from {{ nginx_site_title }}</h1>
    <p>Running {{ ansible_facts['distribution'] }} {{ ansible_facts['distribution_version'] }} in {{ environment_name | default('an unnamed environment') | upper }}.</p>
    {% if nginx_app_name | length > 0 %}
    <p>{{ nginx_app_name }} is looked after by {{ nginx_team | join(', ') }}.</p>
    {% endif %}
    <ul>
    {% for person in nginx_team | sort %}
      <li>{{ person }}</li>
    {% endfor %}
    </ul>
    ```

    The role no longer reads `app_name` or `team` directly; the play passes them in.
11. Split the tasks by concern. Replace `roles/nginx/tasks/main.yml` with:

    ```yaml
    ---
    - name: Install nginx
      ansible.builtin.import_tasks: install.yml

    - name: Configure nginx
      ansible.builtin.import_tasks: configure.yml

    - name: Run nginx
      ansible.builtin.import_tasks: service.yml
    ```

    Create `roles/nginx/tasks/install.yml`:

    ```yaml
    ---
    - name: nginx is installed
      ansible.builtin.package:
        name: nginx
        state: present
    ```

    Create `roles/nginx/tasks/configure.yml`:

    ```yaml
    ---
    - name: nginx is configured
      ansible.builtin.template:
        src: nginx.conf.j2
        dest: "{{ nginx_config_path }}"
        owner: root
        group: root
        mode: "0644"
        validate: nginx -t -c %s
      notify: Reload nginx

    - name: The home page describes this server
      ansible.builtin.template:
        src: index.html.j2
        dest: "{{ nginx_web_root }}/index.html"
        owner: root
        group: root
        mode: "0644"
    ```

    And `roles/nginx/tasks/service.yml`:

    ```yaml
    ---
    - name: nginx is running and starts at boot
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true

    - name: Apply any pending reload before checking the site
      ansible.builtin.meta: flush_handlers

    - name: The site answers on this server
      ansible.builtin.uri:
        url: "http://localhost:{{ nginx_port }}/"
        return_content: true
      register: nginx_home_page
      until: nginx_home_page.status == 200 and inventory_hostname in nginx_home_page.content
      retries: 5
      delay: 2
    ```

12. Move the handler. Replace `roles/nginx/handlers/main.yml` with:

    ```yaml
    ---
    - name: Reload nginx
      ansible.builtin.service:
        name: nginx
        state: reloaded
    ```

## 4. A short web.yml and site.yml

13. Replace the contents of `web.yml`:

    ```yaml
    ---
    - name: Configure the web servers
      hosts: web
      become: true
      vars_files:
        - vars/app.yml
      roles:
        - role: nginx
          vars:
            nginx_status_page: true
            nginx_app_name: "{{ app_name }} {{ app_version }}"
            nginx_team: "{{ team }}"
      tasks:
        - name: The app settings file exists
          ansible.builtin.template:
            src: app.yml.j2
            dest: /opt/app/settings.yml
            owner: deploy
            group: deploy
            mode: "0640"
          vars:
            app_config:
              name: "{{ app_name }}"
              version: "{{ app_version }}"
              port: 8000
              features: [search, basket]
    ```

    The play reads like a summary: this group gets nginx with these settings, plus one file of its own. The role runs before the play's `tasks:`.
14. In `group_vars/web.yml`, rename `http_port: 80` to:

    ```yaml
    nginx_port: 80
    ```

15. Remove the task files the role replaced, and let `site.yml` run the common setup too:

    ```bash
    rm tasks/web_config.yml tasks/web_content.yml
    ```

    ```yaml
    ---
    - name: Common setup
      ansible.builtin.import_playbook: common.yml

    - name: Web tier
      ansible.builtin.import_playbook: web.yml

    - name: Database tier
      ansible.builtin.import_playbook: db.yml
    ```

## 5. Prove nothing changed

16. Preview, then run:

    ```bash
    ansible-playbook site.yml --check --diff
    ansible-playbook site.yml
    ```

    No diffs appear, and the recap shows `changed=0` for all three hosts: the templates render exactly the same files under the new names. If something does change, the diff shows which variable you missed.
17. Check the pages:

    ```bash
    curl -s http://localhost:8081
    curl -s http://localhost:8082/status
    ```

## 6. Validate the role's inputs

18. Create `roles/nginx/meta/argument_specs.yml`:

    ```yaml
    ---
    argument_specs:
      main:
        short_description: Install and configure nginx to serve a simple site
        description:
          - Installs nginx, writes its main configuration and a home page, and makes sure it is running.
          - Reloads nginx only when the configuration changes.
        options:
          nginx_port:
            type: int
            default: 80
            description: Port nginx listens on.
          nginx_worker_connections:
            type: int
            default: 768
            description: Maximum connections per worker process.
          nginx_status_page:
            type: bool
            default: false
            description: Serve the stub_status page at /status.
          nginx_site_title:
            type: str
            description: Name shown in the page heading. Defaults to the inventory host name.
          nginx_app_name:
            type: str
            default: ""
            description: Application name shown on the home page. Leave empty to hide the line.
          nginx_team:
            type: list
            elements: str
            default: []
            description: People who look after the site, listed on the home page.
    ```

19. Pass a value of the wrong type:

    ```bash
    ansible-playbook web.yml -e nginx_port=eighty
    ```

    The first task of the role, `nginx : Validating arguments against arg spec 'main'`, fails with `argument 'nginx_port' is of type str and we were unable to convert to int`. Nothing else in the role runs.
20. Run normally again (`ansible-playbook web.yml`). The validation task reports `ok` and the recap shows `changed=0`.
21. Read the role's documentation, generated from the same file:

    ```bash
    ansible-doc -t role -r roles nginx
    ```

    You see the entry point `main`, its description, and every option with its type and default. Press `q` to leave.
22. See that the spec's `default` is documentation only. Comment out `nginx_worker_connections` in `roles/nginx/defaults/main.yml` and run `ansible-playbook web.yml --check --limit web1`. It fails with `'nginx_worker_connections' is undefined`: the value always comes from `defaults/main.yml`. Put the line back.

## Troubleshooting

- **`'http_port' is undefined`:** a template still uses an old name. Search with `grep -rn http_port roles templates`.
- **`Could not find or access 'nginx.conf.j2'`:** the template isn't in `roles/nginx/templates/`, or a task outside the role refers to it.
- **`The requested handler 'Reload nginx' was not found`:** the handler file is still empty, or the handler name differs from the `notify` text.
- **A warning about `_protomatter` from `ansible-doc`:** it comes from an internal ansible-core collection and is harmless.
- **The validation task fails on a normal run:** check the types in the spec. `nginx_team` must be a list of strings, and `vars/app.yml` gives exactly that.

## Check your work

- `site.yml` is three `import_playbook` lines, and `web.yml` lists the `nginx` role with three settings.
- `ansible-playbook site.yml` reports `changed=0` and `failed=0` for web1, web2 and db1, and both pages still load.
- `ansible-playbook web.yml -e nginx_port=eighty` stopped at the argument validation task.
- `ansible-doc -t role -r roles nginx` shows the role's options.

## Clean up

Commit the refactor:

```bash
git add -A && git commit -m "Refactor into common and nginx roles"
```

Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
