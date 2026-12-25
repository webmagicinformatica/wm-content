# Jinja2 templates: expressions, filters, tests and the template module

A configuration file usually differs only a little between servers: a port, a host name, a list of upstream servers. Copying a separate file for each host doesn't scale. A **template** is the file once, with blanks that Ansible fills in for each host, like a form letter. Ansible uses the **Jinja2** templating language both for values in playbooks (`"{{ http_port }}"`) and for whole template files, which end in `.j2` by convention.

## The three kinds of markup

| Markup | Meaning |
|---|---|
| `{{ expression }}` | print a value |
| `{% statement %}` | control: `if`, `for`, `set` |
| `{# comment #}` | a comment that doesn't appear in the output |

## A template for nginx

`templates/nginx.conf.j2`:

```jinja
# {{ ansible_managed }}
user www-data;
events { worker_connections 768; }
http {
    include /etc/nginx/mime.types;
    upstream app {
{% for host in groups['app'] %}
        server {{ hostvars[host]['ansible_host'] }}:{{ app_port | default(8000) }};
{% endfor %}
    }
    server {
        listen {{ http_port }};
{% if enable_tls | default(false) %}
        listen 443 ssl;
        ssl_certificate     /etc/ssl/certs/{{ server_name }}.pem;
        ssl_certificate_key /etc/ssl/private/{{ server_name }}.key;
{% endif %}
        location / { proxy_pass http://app; }
    }
}
```

The `for` loop writes one `server` line per host in the `app` group. The `if` block appears only when `enable_tls` is true.

## The template module

```yaml
- name: nginx is configured
  ansible.builtin.template:
    src: nginx.conf.j2
    dest: /etc/nginx/nginx.conf
    owner: root
    group: root
    mode: "0644"
    validate: nginx -t -c %s
```

The template is rendered **on the control node**, with all of the host's variables and facts, and the result is copied to the host. The task reports `changed` only when the rendered result differs from the file already there, and `--diff` shows the difference. `src` is looked up in a `templates/` folder next to the playbook (or in the role).

`validate` runs a command against the new file before it replaces the real one; `%s` is the path to the new file. If validation fails, the old file stays and the task fails. Common validators: `nginx -t -c %s` for a complete nginx configuration, `visudo -cf %s` for sudoers, `sshd -t -f %s` for SSH, `haproxy -c -f %s` for HAProxy. A validator needs a file it can check on its own, which is why this example templates the whole `nginx.conf` rather than a fragment that's only valid inside it.

## ansible_managed

`{{ ansible_managed }}` expands to a fixed line (by default `Ansible managed`, configurable in `ansible.cfg`) that warns people the file is generated and hand edits will be overwritten. Put it in a comment at the top of every template.

## Filters

Filters transform a value with a pipe: `{{ name | upper }}`.

| Filter | Example | Result |
|---|---|---|
| `default` | `port \| default(80)` | 80 if `port` is undefined |
| `mandatory` | `db_password \| mandatory` | fails clearly if undefined |
| `upper`, `lower`, `trim` | `env \| upper` | `PROD` |
| `join` | `admins \| join(', ')` | `asha, ben` |
| `length` | `admins \| length` | 2 |
| `to_nice_yaml`, `to_nice_json` | `config \| to_nice_yaml` | indented YAML |
| `regex_replace` | `ver \| regex_replace('^v', '')` | strips a leading v |
| `int`, `bool` | `"42" \| int` | 42 |

Network filters such as `ansible.utils.ipaddr` come from the `ansible.utils` collection and need the `netaddr` Python package on the control node.

Chain filters left to right: `{{ admins | sort | join(', ') | upper }}` sorts, joins and then upper-cases. When a template grows complicated, move the logic into variables (computed with `set_fact` or in `group_vars`) and keep the template itself simple. A template that a teammate can read at a glance is worth more than a clever one.

## Tests

Tests check a value with `is`: `{% if admins is defined %}`, `port is number`, `name is match('^web')`, `'web' in group_names`. Use them in templates and in `when`.

## Stricter templating since ansible-core 2.19

ansible-core 2.19 rebuilt the templating engine. What changes for you:

- A conditional (`when`, `failed_when`, `assert`) must produce a real boolean. `when: my_string` now fails with "Conditionals must have a boolean result"; write `when: my_string | length > 0`.
- No templates inside templates: write `when: port == 80`, never `when: "{{ port }} == 80"`.
- Undefined variables give clearer errors that show the file, line and column.

## Lookups

A **lookup** reads data on the control node: `lookup('ansible.builtin.file', 'files/motd.txt')`, `lookup('ansible.builtin.env', 'HOME')`, `lookup('ansible.builtin.pipe', 'git rev-parse --short HEAD')`, `lookup('ansible.builtin.template', 'banner.j2')`. `query()` is the same but always returns a list.

## Try it

1. Create `templates/motd.j2` that prints the host name, its OS from facts and a list of admins joined with commas.
2. Deploy it with the template module and preview with `--check --diff`.
3. Add `{{ ansible_managed }}` at the top and rerun.
4. Clean up: keep the template, or put the old file back with `copy`.

## Common mistakes

- Using `copy` for a `.j2` file: the markup is copied literally.
- Writing `{{ }}` inside `when`.
- Forgetting `default()` for optional variables, so the template fails on hosts that don't set them.
- Skipping `validate` on files that can lock you out, such as sudoers and SSH settings.

## Key terms

- **Template**: a file with Jinja2 markup rendered for each host.
- **Filter**: transforms a value with a pipe.
- **Lookup**: reads data on the control node.
