# Lab: React to events with an Event-Driven Ansible rulebook

**Goal:** build a small self-healing loop. You'll install ansible-rulebook with the Java runtime it needs and the `ansible.eda` collection, write a rulebook that listens for webhook alerts, and write a playbook that starts nginx on the node named in the alert and checks its page. Then you'll stop nginx on web1, send an alert with `curl`, and watch the rulebook bring the page back without you touching the node.

**Where and cost:** your `ansible-lab` Codespace. Java and ansible-rulebook come from the Debian and Python package indexes. No cloud account, no cost beyond the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  curl -s http://localhost:8081/ | grep Hello
  ```

  The run ends with `failed=0`, and the page on web1 answers with `Hello from web1`.

## 1. Install the tools

1. ansible-rulebook's rules engine runs on Java. Install a Java 21 development kit from the Codespace's Debian packages:

   ```bash
   sudo apt-get update
   sudo apt-get install -y openjdk-21-jdk-headless
   java -version
   ```

   The last command prints `openjdk version "21.0...`.
2. Add ansible-rulebook to your pinned tools and install it:

   ```bash
   echo "ansible-rulebook==1.3.2" >> requirements.txt
   pip install -r requirements.txt
   ansible-rulebook --version
   ```

   The output starts with `ansible-rulebook [1.3.2]` and shows the Java home and version it found, and `Ansible core version = 2.22.1`.
3. The event sources live in the `ansible.eda` collection, which isn't part of the Ansible package. Add it to `collections/requirements.yml`:

   ```yaml
     - name: ansible.eda
       version: ">=2.13.0,<3.0.0"
   ```

   Then install:

   ```bash
   ansible-galaxy collection install -r collections/requirements.yml
   ansible-galaxy collection list ansible.eda
   ```

   The list shows `ansible.eda 2.13.0` or a later 2.x version.

## 2. The response playbook

4. Create `restart-nginx.yml` in the project root, next to `site.yml`, so it gets your `group_vars/` like every other playbook:

   ```yaml
   ---
   - name: Restart nginx on the node named in the alert
     hosts: "{{ target | default([]) }}"
     become: true
     gather_facts: false
     tasks:
       - name: Nginx is running
         ansible.builtin.service:
           name: nginx
           state: started

       - name: The page answers again
         ansible.builtin.uri:
           url: http://localhost/
         register: nginx_page
         retries: 5
         delay: 2
         until: nginx_page.status == 200
   ```

   - `target` comes from the alert. When nothing sets it, `default([])` matches no hosts, so the playbook can never run against everything by accident (and ansible-lint can check it).
   - The second task proves the fix worked, instead of assuming it.
5. Try it by hand first, so you know it works before an event runs it:

   ```bash
   ansible-playbook restart-nginx.yml -e target=web1
   ```

   Both tasks report `ok`: nginx is already running.

## 3. The rulebook

6. Create a `rulebooks/` folder and, in it, `rulebooks/web-alerts.yml`:

   ```yaml
   ---
   - name: React to web alerts
     hosts: web
     sources:
       - ansible.eda.webhook:
           host: 127.0.0.1
           port: 5000
     rules:
       - name: Restart nginx when a web node is down
         condition: event.payload.status == "down" and event.payload.service == "nginx"
         action:
           run_playbook:
             name: restart-nginx.yml
             extra_vars:
               target: "{{ event.payload.host }}"

       - name: Log anything else
         condition: event.payload.status != "down"
         action:
           debug:
             msg: "No action for {{ event.payload }}"
   ```

   - The webhook listens only on `127.0.0.1`, so nothing outside the Codespace can send it events.
   - The first rule matches only a `down` alert for nginx and passes the host from the alert to the playbook.
   - The second rule shows other events without acting on them.

## 4. Run it and break something

7. `run_playbook` runs a copy of the playbook from a temporary folder. Two things don't follow the copy: Ansible doesn't find your `ansible.cfg` from there, and the `group_vars/` beside your playbooks (with `ansible_user` in `all.yml`) aren't loaded. In the terminal you'll start the rulebook from, point Ansible at the configuration file and give it the user:

   ```bash
   export ANSIBLE_CONFIG=$PWD/ansible.cfg
   export ANSIBLE_REMOTE_USER=ansible
   ```

   Paths in `ansible.cfg`, such as the private key, are resolved from the file's own folder, so they work once Ansible finds it.

8. Start the rulebook:

   ```bash
   ansible-rulebook -r rulebooks/web-alerts.yml -i inventory/ --print-events
   ```

   It prints a line or two about Java options and then waits silently. It's listening; nothing appears until an event arrives. Leave it running.
9. Open a second terminal with the **+** button in the terminal panel, and go to the project: `cd /workspaces/ansible-lab`. Break web1:

   ```bash
   ansible web1 -b -m ansible.builtin.service -a "name=nginx state=stopped"
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8081/
   ```

   The service task reports `CHANGED`, and `curl` prints `000`: nothing answers.
10. Send the alert your monitoring would send:

    ```bash
    curl -X POST -H 'Content-Type: application/json' \
      -d '{"host": "web1", "service": "nginx", "status": "down"}' \
      http://127.0.0.1:5000/endpoint
    ```

    The webhook replies `endpoint`.
11. Switch to the first terminal. ansible-rulebook prints the received event, with your JSON under `'payload'`, and then the playbook run: `TASK [Nginx is running]` with `changed: [web1]`, `TASK [The page answers again]` with `ok: [web1]`, and a recap with `web1 : ok=2 changed=1`.
12. In the second terminal, check the page:

    ```bash
    curl -s http://localhost:8081/ | grep Hello
    ```

    `Hello from web1` is back. You didn't log in to web1 or run a playbook yourself.
13. Send an event that shouldn't trigger anything:

    ```bash
    curl -X POST -H 'Content-Type: application/json' \
      -d '{"host": "web1", "service": "nginx", "status": "up"}' \
      http://127.0.0.1:5000/endpoint
    ```

    The first terminal shows the event and the debug message `No action for {'host': 'web1', 'service': 'nginx', 'status': 'up'}`, and no playbook runs.
14. Stop the rulebook with `Ctrl+C` in the first terminal.

## 5. Keep the project clean

15. Run `ansible-lint`. The rulebook and the playbook pass the `production` profile; ansible-lint recognises rulebooks and checks them against their own schema.
16. Think about what this would need in production, and note it in your repository's README:
    - a token on the webhook (the source's `token` option) so only your monitoring can send alerts;
    - a limit on how often the rule can fire, so a flapping alert doesn't restart nginx every few seconds;
    - for anything riskier than starting a service, a person approving the action, for example through a workflow approval in a controller.

## Troubleshooting

- **ansible-rulebook stops at once with an error about Java or the JVM:** step 1 didn't run in this Codespace; install the JDK again. A rebuilt Codespace needs it again too.
- **`Could not find source plugin for ansible.eda.webhook`:** the `ansible.eda` collection isn't installed; repeat step 3.
- **The playbook fails with `Permission denied (publickey,password)` for `vscode@127.0.0.1` (your Codespace user):** the variables in step 7 aren't set in the terminal running ansible-rulebook.
- **`curl: (7) Failed to connect to 127.0.0.1 port 5000`:** the rulebook isn't running, or something else uses port 5000. Check the first terminal.
- **The event arrives but no playbook runs:** compare the JSON with the condition. Values are case sensitive, so `"Down"` doesn't match `"down"`.

## Check your work

- Sending the `down` alert made ansible-rulebook run `restart-nginx.yml`, and the page on web1 answered again without any manual command on the node.
- The `up` event only produced a debug message.
- `ansible-lint` still passes at the `production` profile.

## Clean up

Stop ansible-rulebook with `Ctrl+C` if it's still running, and close the second terminal. Commit your work:

```bash
git add -A && git commit -m "Event-Driven Ansible rulebook for nginx alerts"
```

Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
