# Lab: A zero-downtime rolling update behind HAProxy

**Goal:** put an HAProxy load balancer in front of web1 and web2 with a role that reads the backends from the inventory, then roll out a new release one server at a time: drain it in HAProxy with `delegate_to`, update and restart it, check it, and enable it again. A loop of requests runs through the load balancer the whole time, and none of them may fail. Then you'll break the release on purpose and watch `max_fail_percentage` stop the rollout, and time the run with `profile_tasks` and pipelining.

**Where and cost:** your `ansible-lab` Codespace with the fleet and the inventory folder from the dynamic inventory lab. No cloud account, no cost beyond the free monthly Codespaces allowance. About 40 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  ```

  The run ends with `changed=0` and `failed=0`.

## 1. A load balancer node

1. In `fleet/compose.yaml`, add a service for the load balancer above the `web3:` service:

   ```yaml
     lb1:
       <<: *node
       image: ansible-lab/ubuntu-node
       hostname: lb1
       container_name: lb1
       labels: { lab.fleet: "true", lab.role: lb }
       depends_on: [web1, web2]
       ports: ["127.0.0.1:2225:22", "127.0.0.1:8080:80"]
   ```

   Port 8080 in the Codespace reaches HAProxy. Inside the fleet's network, lb1 reaches the web servers by their names, `web1` and `web2`.
2. Start it: `(cd fleet && docker compose up -d)`.
3. Add an `lb` group to `inventory/01-static.yml`, under `prod`, next to `db`:

   ```yaml
           lb:
             hosts:
               lb1:
   ```

4. Tell Ansible how to reach it:

   ```bash
   echo "ansible_port: 2225" > host_vars/lb1.yml
   ansible lb -m ping
   ansible-inventory --graph role_lb
   ```

   lb1 answers, and the Docker source has already put it in `role_lb` from its label.

## 2. An haproxy role

5. Create the role and a templates folder:

   ```bash
   ansible-galaxy role init roles/haproxy
   mkdir -p roles/haproxy/templates
   ```

6. `roles/haproxy/defaults/main.yml`:

   ```yaml
   ---
   # Inventory group whose hosts receive the traffic
   haproxy_backend_group: web
   haproxy_backend_port: 80
   haproxy_frontend_port: 80
   haproxy_socket: /run/haproxy/admin.sock
   ```

7. `roles/haproxy/templates/haproxy.cfg.j2`:

   ```jinja
   # {{ ansible_managed }}
   global
       log /dev/log local0
       stats socket {{ haproxy_socket }} mode 660 level admin
       user haproxy
       group haproxy
       daemon

   defaults
       mode http
       log global
       option httplog
       timeout connect 5s
       timeout client 30s
       timeout server 30s

   frontend site
       bind *:{{ haproxy_frontend_port }}
       default_backend web

   backend web
       balance roundrobin
       option httpchk GET /
   {% for host in groups[haproxy_backend_group] %}
       server {{ host }} {{ host }}:{{ haproxy_backend_port }} check inter 2s
   {% endfor %}
   ```

   The backend list comes from the inventory: add a host to the `web` group and the next run adds it here. The `stats socket` line at `level admin` is what lets Ansible drain and enable servers.
8. `roles/haproxy/tasks/main.yml`:

   ```yaml
   ---
   - name: HAProxy is installed
     ansible.builtin.package:
       name: haproxy
       state: present

   - name: HAProxy is configured
     ansible.builtin.template:
       src: haproxy.cfg.j2
       dest: /etc/haproxy/haproxy.cfg
       owner: root
       group: root
       mode: "0644"
       validate: haproxy -c -f %s
     notify: Reload HAProxy

   - name: HAProxy is running and starts at boot
     ansible.builtin.service:
       name: haproxy
       state: started
       enabled: true
   ```

9. `roles/haproxy/handlers/main.yml`:

   ```yaml
   ---
   - name: Reload HAProxy
     ansible.builtin.service:
       name: haproxy
       state: reloaded
   ```

10. Create `lb.yml`:

    ```yaml
    ---
    - name: Configure the load balancer
      hosts: lb
      become: true
      roles:
        - role: haproxy
    ```

    And add it to `site.yml`, after the web tier:

    ```yaml
    - name: Load balancer
      ansible.builtin.import_playbook: lb.yml
    ```

11. Run `ansible-playbook site.yml`. lb1 gets about ten changes; the other hosts report `changed=0`.
12. Send a few requests through the load balancer:

    ```bash
    for i in 1 2 3 4; do curl -s localhost:8080 | grep -o "Hello from [a-z0-9]*"; done
    ```

    The answers alternate: `Hello from web1`, `Hello from web2`, and so on.

## 3. The rolling update

13. Create `rolling.yml`:

    ```yaml
    ---
    - name: Roll out a new release one web server at a time
      hosts: web
      become: true
      serial: 1
      max_fail_percentage: 0
      vars_files:
        - vars/app.yml

      pre_tasks:
        - name: Take this server out of the load balancer
          community.general.haproxy:
            state: disabled
            host: "{{ inventory_hostname }}"
            backend: web
            socket: /run/haproxy/admin.sock
            drain: true
            wait: true
          delegate_to: "{{ groups['lb'][0] }}"

      roles:
        - role: nginx
          vars:
            nginx_status_page: true
            nginx_app_name: "{{ app_name }} {{ app_version }}"
            nginx_team: "{{ team }}"

      tasks:
        - name: Simulate a broken release on one server
          ansible.builtin.fail:
            msg: The new release failed its smoke test on {{ inventory_hostname }}
          when: inventory_hostname == (break_on | default(''))

        - name: Restart nginx to load the new release
          ansible.builtin.service:
            name: nginx
            state: restarted

        - name: The new release answers on this server
          ansible.builtin.uri:
            url: http://localhost/
            return_content: true
          register: release_check
          until: release_check.status == 200 and app_version in release_check.content
          retries: 5
          delay: 2

      post_tasks:
        - name: Put this server back in the load balancer
          community.general.haproxy:
            state: enabled
            host: "{{ inventory_hostname }}"
            backend: web
            socket: /run/haproxy/admin.sock
            wait: true
          delegate_to: "{{ groups['lb'][0] }}"
    ```

    - `serial: 1` runs the whole play on web1, then the whole play on web2.
    - The two `haproxy` tasks run **on lb1** (`delegate_to`), but `inventory_hostname` is still the web server being updated, so the right server is drained and enabled.
    - The restart would drop requests if the server were still receiving traffic. Draining first is what makes it safe.
    - The `fail` task does nothing unless you pass `break_on`; you'll use it in part 4.

14. Open a second terminal (**Terminal > New Terminal**) and start a stream of requests through the load balancer, about 25 seconds' worth:

    ```bash
    for i in $(seq 1 250); do curl -s -o /dev/null -w '%{http_code}\n' --max-time 2 http://localhost:8080/; sleep 0.1; done | sort | uniq -c
    ```

15. While it runs, start the update in the first terminal:

    ```bash
    ansible-playbook rolling.yml -e app_version=2.0
    ```

    You see two `PLAY` headers, one per batch. Each batch shows `changed: [web1 -> lb1(127.0.0.1)]` for the drain, the page change, the restart, and the enable on lb1.
16. When the request loop finishes, it prints one line: `250 200`. Every request succeeded, though both servers restarted.
17. Check the new release: `curl -s localhost:8080 | grep -o "fleet-demo [0-9.]*"` prints `fleet-demo 2.0`.

## 4. Stop a bad release

18. Roll out version 3.0 with a broken release on web1:

    ```bash
    ansible-playbook rolling.yml -e app_version=3.0 -e break_on=web1
    ```

    web1 fails with `The new release failed its smoke test on web1`, then `NO MORE HOSTS LEFT`: `max_fail_percentage: 0` stopped the play after the first batch. The recap lists only web1; web2 was never touched.
19. See what users get now:

    ```bash
    for i in 1 2 3 4; do curl -s localhost:8080 | grep -o "Hello from [a-z0-9]*\|fleet-demo [0-9.]*"; done
    ```

    Every answer comes from web2, still on `fleet-demo 2.0`. web1 never reached the enable step, so it's still drained: the broken server is out of rotation while you investigate.
20. "Fix" the release and run again, without `break_on`:

    ```bash
    ansible-playbook rolling.yml -e app_version=3.0
    ```

    Both servers end on 3.0, and requests alternate between them again.

## 5. Measure it

21. Time the run task by task:

    ```bash
    ANSIBLE_CALLBACKS_ENABLED=ansible.posix.profile_tasks ansible-playbook rolling.yml
    ```

    At the end, a list shows the slowest tasks first. `nginx : nginx is installed` is usually at the top, at a few seconds, because the package manager checks its cache.
22. Run it again with pipelining:

    ```bash
    ANSIBLE_CALLBACKS_ENABLED=ansible.posix.profile_tasks ANSIBLE_PIPELINING=True ansible-playbook rolling.yml
    ```

    Most tasks get a little faster. Over a real network, where each round trip takes longer, the gain is bigger. If you like the result, add `pipelining = True` under a `[ssh_connection]` section in `ansible.cfg`.

    Running without `-e app_version` puts the page back to the version in `vars/app.yml`, and the run is still rolling and safe.

## Troubleshooting

- **`[Errno 2] No such file or directory` from the haproxy module:** the socket path in `rolling.yml` doesn't match `haproxy_socket`, or HAProxy isn't running on lb1.
- **The request loop shows some `000` or `503` lines:** the drain task didn't run first, or `wait: true` is missing, so the restart happened while the server still had traffic.
- **`haproxy -c` fails during the template task:** a typo in the template. The error names the line; the real file was not replaced.
- **Both answers come from one server after step 20:** run `ansible-playbook rolling.yml` once more; the enable step puts any drained server back.

## Check your work

- During the rolling update, the request loop printed only `200` responses.
- The deliberate failure stopped the update after web1, and web2 kept serving the old version.
- After step 20, both servers show the same release and both receive traffic.
- `ansible-playbook site.yml` reports `failed=0`, including lb1.

## Clean up

Keep the load balancer, the role and `rolling.yml`; the last lab uses them. Commit:

```bash
git add -A && git commit -m "HAProxy load balancer and a rolling update"
```

Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
