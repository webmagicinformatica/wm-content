# Handlers: restart only when something changed

When you change a service's configuration, the service has to reload or restart to use it. When nothing changed, restarting it would only interrupt users for no reason. **Handlers** solve this: a handler is a task that runs only when another task **notifies** it, and a task only notifies when it reports `changed`.

## notify and handlers

```yaml
- name: Configure the web servers
  hosts: web
  become: true
  tasks:
    - name: nginx is configured
      ansible.builtin.template:
        src: nginx.conf.j2
        dest: /etc/nginx/nginx.conf
        validate: nginx -t -c %s
      notify: Reload nginx

    - name: The home page is in place
      ansible.builtin.template:
        src: index.html.j2
        dest: /var/www/html/index.html

  handlers:
    - name: Reload nginx
      ansible.builtin.service:
        name: nginx
        state: reloaded
```

`notify` names the handler. If the template task changes the file, the handler is queued; if the file was already right, nothing is queued and nginx is left alone. `handlers:` sits at play level, next to `tasks:`, and contains ordinary tasks.

## When handlers run

- Handlers run **at the end of the play**, after all tasks, not straight after the task that notified them.
- Each handler runs **once** per host, however many tasks notified it. Five changed config files mean one reload.
- Handlers run in the order they're **defined** in `handlers:`, not the order they were notified.
- A handler that is never notified never runs. In the output, a run with nothing to do shows no `RUNNING HANDLER` lines at all.

Strictly, handlers run at the end of each section of a play: after `pre_tasks`, after `roles` and `tasks` together, and after `post_tasks`. In a play with only `tasks`, that means the end of the play. Because they're queued per host, a handler runs only on the hosts where a notifying task changed something: if only web2's configuration changed, only web2 reloads.

## Notifying several handlers, or by topic

`notify` accepts a list: `notify: [Reload nginx, Clear the page cache]`. A handler can also **listen** to a topic, so several handlers react to one notification and tasks don't need to know their names:

```yaml
handlers:
  - name: Reload nginx
    ansible.builtin.service: { name: nginx, state: reloaded }
    listen: web config changed

  - name: Clear the page cache
    ansible.builtin.file: { path: /var/cache/app, state: absent }
    listen: web config changed

# a task then uses:  notify: web config changed
```

## Running handlers early

Sometimes a later task needs the service already reloaded, for example a check that the new page is served. `ansible.builtin.meta: flush_handlers` runs every pending handler at that point:

```yaml
- name: Apply the new configuration now
  ansible.builtin.meta: flush_handlers

- name: The site answers with the new page
  ansible.builtin.uri:
    url: http://localhost/
    return_content: true
  register: page
  failed_when: "'version 2' not in page.content"
```

## Handlers and failures

If a task fails on a host after a handler was notified, that host stops, and by default its pending handlers **don't run**. That can leave a new configuration file in place but not loaded. Use `--force-handlers` on the command line, or `force_handlers: true` on the play (or in `ansible.cfg`), to run notified handlers even when a later task fails.

## reload or restart

- **reload** asks the service to reread its configuration without dropping connections. Prefer it when the service supports it (nginx, HAProxy, sshd).
- **restart** stops and starts the process. Needed for changes a reload can't apply, such as a new module or a changed listening socket for some services.

Validate the configuration in the task that writes it (`validate:` on `template`), so a broken file never reaches the handler. A handler that reloads a broken configuration takes the service down.

## Handlers in roles

In a role, handlers live in `handlers/main.yml`. Tasks in the role notify them by name, and so can tasks in the play that uses the role.

Handler names share one namespace across the play, so give them clear, specific names such as `Reload nginx` rather than `restart`. In a role you can also notify a handler with the role's name in front, such as `nginx : Reload nginx`, to say exactly which role's handler you mean.

## Try it

1. Move a service reload into a handler notified by a template task.
2. Run twice: the first run shows `RUNNING HANDLER`, the second doesn't.
3. Notify the same handler from two tasks that both change, and confirm it runs once.
4. Clean up: nothing to remove; keep the handler.

## Common mistakes

- Using `state: restarted` in a normal task, so the service restarts on every run.
- A typo in `notify`, so the handler is never found. Ansible reports an error for a name that matches no handler.
- Expecting the handler to run straight after the task that notified it.
- Forgetting that a later failure can leave changes unloaded; consider `force_handlers`.

## Key terms

- **Handler**: a task that runs only when notified.
- **notify**: the task keyword that queues a handler when the task changed something.
- **flush_handlers**: runs pending handlers immediately.
