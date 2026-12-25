# Lab: Blocks, rescue, tags and reusable task files

**Goal:** wrap a risky configuration change in a block with rescue and always, make it fail on purpose and watch the rescue put the working file back; compare how `ignore_errors`, `failed_when` and `any_errors_fatal` change a run; then split `site.yml` into `web.yml` and `db.yml` with `import_playbook`, move tasks into files with `import_tasks` and `include_tasks`, and run only parts of the project with tags.

**Where and cost:** your `ansible-lab` Codespace with the fleet running and `site.yml` from the handlers lab. No cloud account, no cost beyond the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  ```

  The run ends with `changed=0` for all three hosts, and the web play has the `Reload nginx` handler.

## 1. A risky change with a safety net

1. Create `risky.yml`. It changes one line of nginx's configuration in place, checks the result with `nginx -t`, and rolls back if the check fails:

   ```yaml
   ---
   - name: Try a risky nginx change safely
     hosts: web
     become: true
     tasks:
       - name: Change the nginx configuration, or roll back
         block:
           - name: Keep a copy of the working configuration
             ansible.builtin.copy:
               src: /etc/nginx/nginx.conf
               dest: /etc/nginx/nginx.conf.bak
               remote_src: true
               mode: "0644"

           - name: Install the new configuration
             ansible.builtin.lineinfile:
               path: /etc/nginx/nginx.conf
               regexp: '^\s*worker_connections'
               line: "    worker_connections {{ new_connections }};"

           - name: nginx accepts the new configuration
             ansible.builtin.command: nginx -t
             changed_when: false

         rescue:
           - name: Put the working configuration back
             ansible.builtin.copy:
               src: /etc/nginx/nginx.conf.bak
               dest: /etc/nginx/nginx.conf
               remote_src: true
               mode: "0644"

           - name: Report what failed
             ansible.builtin.debug:
               msg: "Rolled back on {{ inventory_hostname }} after: {{ ansible_failed_task.name }}"

         always:
           - name: Remove the backup copy
             ansible.builtin.file:
               path: /etc/nginx/nginx.conf.bak
               state: absent
   ```

   `remote_src: true` tells `copy` that the source file is on the managed host, not in your project. In a real project you would use the template module's `validate` instead; this playbook edits the file directly so you can see a rescue happen.
2. Make it fail on purpose with a value nginx won't accept:

   ```bash
   ansible-playbook risky.yml -e new_connections=lots
   ```

   Read the output in order: the backup and the edit report `changed`, `nginx accepts the new configuration` fails on both servers with nginx's `invalid number` message, then the rescue tasks run, the debug line says `Rolled back on web1 after: nginx accepts the new configuration`, and the always task removes the backup.
3. Read the recap:

   ```text
   web1 : ok=6  changed=4  unreachable=0  failed=0  skipped=0  rescued=1  ignored=0
   ```

   The host counts as `rescued`, not `failed`, because the rescue succeeded.
4. Prove the rollback was complete. The site still serves, and `site.yml` finds nothing to change because the file is exactly what the template produces:

   ```bash
   curl -s http://localhost:8081
   ansible-playbook site.yml
   ```

   The page loads and the recap shows `changed=0`.
5. Run the risky playbook with a valid value:

   ```bash
   ansible-playbook risky.yml -e new_connections=768
   ```

   The check passes, no rescue runs, and the always task still removes the backup. The recap shows `rescued=0`.

## 2. How far does a failure spread?

6. Create `failures.yml`. Its first task fails on db1, which has no nginx:

   ```yaml
   ---
   - name: See how failures spread
     hosts: all
     become: true
     gather_facts: false
     tasks:
       - name: The nginx configuration exists
         ansible.builtin.command: test -f /etc/nginx/nginx.conf
         changed_when: false

       - name: Still running
         ansible.builtin.debug:
           msg: "{{ inventory_hostname }} carried on"
   ```

7. Run it as it is:

   ```bash
   ansible-playbook failures.yml
   ```

   db1 fails; web1 and web2 print `carried on`. The recap shows `failed=1` for db1. This is the default: a failed host stops, the others continue.
8. Add `ignore_errors: true` to the first task, under `changed_when: false`, and run again. The failure is printed followed by `...ignoring`, all three hosts carry on, and db1's recap shows `ignored=1`. Remove the line again: ignoring errors hides real problems too.
9. Add `any_errors_fatal: true` to the play, under `gather_facts: false`, and run again. db1's failure now stops the play for every host: nobody prints `carried on`.
10. Now say what failure really means for this check. Rename the first task and replace its keywords, and use the result in the second task:

    ```yaml
        - name: Look for an nginx configuration
          ansible.builtin.command: test -f /etc/nginx/nginx.conf
          changed_when: false
          failed_when: false
          register: conf_check

        - name: Still running
          ansible.builtin.debug:
            msg: "{{ inventory_hostname }} carried on, nginx config {{ 'found' if conf_check.rc == 0 else 'not found' }}"
    ```

    Run it. Even with `any_errors_fatal: true` still on the play, nothing fails: web1 and web2 report `found`, db1 reports `not found`, and the recap shows `failed=0` everywhere. Saying what failure means beat ignoring it.

## 3. Split site.yml into files

11. Move each play into its own playbook. Create `web.yml` and move the whole first play from `site.yml` into it (from `- name: Configure the web servers` down to the end of its `handlers:`), with `---` as the first line. Create `db.yml` the same way with the database play.
12. Replace the contents of `site.yml` with:

    ```yaml
    ---
    - name: Web tier
      ansible.builtin.import_playbook: web.yml

    - name: Database tier
      ansible.builtin.import_playbook: db.yml
    ```

13. Run `ansible-playbook site.yml`. The output is the same as before, with `changed=0`. You can now also run `ansible-playbook web.yml` to configure only the web tier.

## 4. Task files with import and include

14. Create a `tasks` folder:

    ```bash
    mkdir -p tasks
    ```

15. In `web.yml`, cut the `nginx is configured` task and paste it into a new file, `tasks/web_config.yml`, removing its indentation so `- name:` starts in the first column, with `---` as the first line. Do the same with `The home page describes this server` and `The app settings file exists`, into `tasks/web_content.yml`.
16. Where those tasks were in `web.yml`, import the files with a tag each:

    ```yaml
        - name: nginx configuration tasks
          ansible.builtin.import_tasks: tasks/web_config.yml
          tags: [web_config]

        - name: Site content tasks
          ansible.builtin.import_tasks: tasks/web_content.yml
          tags: [web_content]
    ```

    The template module still finds `templates/` next to the playbook, and the `notify` in the imported task still finds the handler in `web.yml`.
17. For the database tier, the scheduler package and service names depend on the OS family, so the file name comes from a fact. That needs a dynamic include. Create `tasks/cron_RedHat.yml`:

    ```yaml
    ---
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

    And `tasks/cron_Debian.yml`, with the package `cron` and the service `cron`, so the play also works if you ever add an Ubuntu database server.
18. Replace the tasks in `db.yml` with:

    ```yaml
      tasks:
        - name: Scheduler tasks for this OS family
          ansible.builtin.include_tasks:
            file: "tasks/cron_{{ ansible_facts['os_family'] }}.yml"
            apply:
              tags: [cron]
          tags: [cron]
    ```

    The `tags` on the include selects the include itself; `apply` passes the tag down to the tasks inside the file.
19. Run `ansible-playbook site.yml`. You see `included: .../tasks/cron_RedHat.yml for db1`, and everything reports `changed=0`.

## 5. Run only what you need with tags

20. List the tags and the tasks one tag would run:

    ```bash
    ansible-playbook site.yml --list-tags
    ansible-playbook site.yml --tags web_config --list-tasks
    ```

    The first shows `web_config` and `web_content` for the web play and `cron` for the database play. The second lists only `nginx is configured`.
21. Run with tags for real:

    ```bash
    ansible-playbook site.yml --tags web_config
    ansible-playbook site.yml --tags cron
    ansible-playbook site.yml --skip-tags web_content
    ```

    The first runs fact gathering and the nginx configuration task only. The second runs only the include and the two cron tasks on db1 (plus fact gathering on every host). The third runs everything except the content templates.
22. See why `apply` matters. Delete the two `apply:` lines from `db.yml` and run `ansible-playbook site.yml --tags cron` again. The include still runs, but the two cron tasks inside it don't, because they have no tag. Put the `apply` lines back.

## Troubleshooting

- **`Could not find or access 'nginx.conf.j2'`:** the template task moved but `templates/` must stay next to the playbooks, not inside `tasks/`.
- **An error that points at an `import_playbook` line:** `import_playbook` only works at the top level of `site.yml`, not inside a play's `tasks:`, and only `name`, `vars`, `tags`, `when` and the file name belong with it; task keywords such as `become` or `loop` don't.
- **`Could not find or access 'tasks/cron_RedHat.yml'`:** the file name must match the fact exactly, including capitals: `RedHat` and `Debian`.
- **The rescue didn't run:** the failing task must be inside `block:`, indented under it. Check the indentation of `rescue:`, which lines up with `block:`.

## Check your work

- The run with `-e new_connections=lots` showed `rescued=1`, and afterwards `curl -s http://localhost:8081` still loaded the page and `site.yml` reported `changed=0`.
- `ansible-playbook site.yml --list-tags` lists `web_config`, `web_content` and `cron`.
- `ansible-playbook site.yml --tags web_config` runs only `nginx is configured` (plus fact gathering).
- `ansible-playbook site.yml` reports `changed=0` and `failed=0` for web1, web2 and db1.

## Clean up

Delete the practice playbooks; keep the new layout (`site.yml`, `web.yml`, `db.yml` and `tasks/`), which the next labs build on:

```bash
rm risky.yml failures.yml
```

Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
