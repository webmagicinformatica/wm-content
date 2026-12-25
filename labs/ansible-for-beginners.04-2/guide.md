# Lab: Check mode, diff and honest commands

**Goal:** preview a change with check mode and diff before you make it, then write a practice playbook whose `command` and `shell` tasks report `changed` on every run, and fix each one so the playbook tells the truth. You will use `register`, `changed_when`, `creates`, a real module and `failed_when`, and finish with careful runs using `--limit`, `--step` and `-v`.

**Where and cost:** your `ansible-lab` Codespace with the fleet running and `site.yml` from the first playbook lab. No cloud account, no cost beyond the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  ```

  The run ends with `changed=0` for web1, web2 and db1. If something changes, that's fine: run it once more and it settles at `changed=0`.

## 1. Preview a change with check mode and diff

1. In `site.yml`, change the second line of the home page from `<p>Configured by Ansible.</p>` to:

   ```html
   <p>Configured by Ansible, version 2.</p>
   ```

2. Preview the change without making it:

   ```bash
   ansible-playbook site.yml --check --diff --limit web
   ```

   Under the `The home page names this server` task you see a diff for each server: the old line with a `-` in front and the new line with a `+`. The task reports `changed`, and the recap counts it.
3. Confirm nothing really changed:

   ```bash
   curl -s http://localhost:8081
   ```

   The page still says `Configured by Ansible.` Check mode only predicted the change.

## 2. Apply it carefully

4. Apply it to one server first, stepping through the tasks:

   ```bash
   ansible-playbook site.yml --limit web1 --step
   ```

   Before each task Ansible asks `Perform task: ... (N)o/(y)es/(c)ontinue:`. Answer `y` for `Gathering Facts`, `n` for `nginx is installed` (it's already installed), then `c` to run the rest without asking. Only web1 changes.
5. Check both pages:

   ```bash
   curl -s http://localhost:8081
   curl -s http://localhost:8082
   ```

   web1 shows `version 2`; web2 still shows the old page.
6. Roll it out to the rest, and show each task's result with `-v`:

   ```bash
   ansible-playbook site.yml -v
   ```

   With `-v`, every task prints its result under the host name. Only web2 reports `changed` for the page.

## 3. Write a playbook that doesn't tell the truth

7. Create `honest.yml` with two tasks that look harmless:

   ```yaml
   ---
   - name: Practise honest tasks
     hosts: web
     become: true
     tasks:
       - name: Read the nginx version
         ansible.builtin.command: nginx -v

       - name: Record that the lab ran
         ansible.builtin.shell: echo "lab ran" >> /opt/app/history.txt
   ```

8. Run it twice:

   ```bash
   ansible-playbook honest.yml
   ansible-playbook honest.yml
   ```

   Both runs report `changed=2` per server, even though reading a version changes nothing.
9. Look at the file the shell task writes:

   ```bash
   ansible web -b -a 'cat /opt/app/history.txt'
   ```

   It holds `lab ran` twice: every run adds another line. This is the classic non-idempotent task.
10. Try check mode:

    ```bash
    ansible-playbook honest.yml --check
    ```

    Both tasks show `skipping`: Ansible can't predict what an arbitrary command would do, so check mode skips it.

## 4. Fix each task

11. Delete the history file so you start clean:

    ```bash
    ansible web -b -m ansible.builtin.file -a 'path=/opt/app/history.txt state=absent'
    ```

12. Replace the contents of `honest.yml` with this version:

    ```yaml
    ---
    - name: Practise honest tasks
      hosts: web
      become: true
      tasks:
        - name: Read the nginx version
          ansible.builtin.command: nginx -v
          register: nginx_version
          changed_when: false
          check_mode: false

        - name: Show the nginx version
          ansible.builtin.debug:
            msg: "{{ inventory_hostname }} runs {{ nginx_version.stderr }}"

        - name: Record the date of the first run, once
          ansible.builtin.shell: date -u > /opt/app/first-run.txt
          args:
            creates: /opt/app/first-run.txt

        - name: The history file says who manages it
          ansible.builtin.lineinfile:
            path: /opt/app/history.txt
            line: "managed by ansible"
            create: true
            mode: "0644"
    ```

    What each fix does:

    - **Read the nginx version:** `register` keeps the result, `changed_when: false` says this task never changes anything, and `check_mode: false` lets it run for real in check mode because it only reads. `nginx -v` prints its version on standard error, so the debug task uses `nginx_version.stderr`, not `stdout`.
    - **Record the date once:** `shell` is needed for the `>` redirect, and `creates` tells Ansible to skip the task when the file already exists.
    - **History file:** a real module, `lineinfile`, makes sure the line is present exactly once instead of appending on every run.

13. Run it twice:

    ```bash
    ansible-playbook honest.yml
    ansible-playbook honest.yml
    ```

    The first run reports `changed=2` per server (the date file and the history file). The second reports `changed=0`, and the debug task prints a line like `web1 runs nginx version: nginx/1.24.0 (Ubuntu)`.
14. Check the history file again:

    ```bash
    ansible web -b -a 'cat /opt/app/history.txt'
    ```

    It holds one line, however many times you run the playbook.

## 5. Define failure yourself with failed_when

15. Add a task that checks whether SSH password logins are switched on. `grep -q` returns 0 when it finds a match, 1 when it finds nothing, and 2 or more on a real error such as a missing file. First, add it without `failed_when`, at the end of `honest.yml`:

    ```yaml
        - name: Look for password logins in the SSH settings
          ansible.builtin.command: grep -q '^PasswordAuthentication yes' /etc/ssh/sshd_config
          register: ssh_passwords
    ```

16. Run the playbook:

    ```bash
    ansible-playbook honest.yml
    ```

    The task fails with `The command exited with a non-zero return code`. You turned password logins off in the ad hoc lab, so grep found nothing and returned 1, which Ansible treats as failure.
17. Tell Ansible what failure really means, and report the result. Replace the task with these two:

    ```yaml
        - name: Look for password logins in the SSH settings
          ansible.builtin.command: grep -q '^PasswordAuthentication yes' /etc/ssh/sshd_config
          register: ssh_passwords
          changed_when: false
          failed_when: ssh_passwords.rc not in [0, 1]
          check_mode: false

        - name: Report the SSH setting
          ansible.builtin.debug:
            msg: "Password logins are {{ 'ON' if ssh_passwords.rc == 0 else 'off' }}"
    ```

18. Run it twice, then once in check mode:

    ```bash
    ansible-playbook honest.yml
    ansible-playbook honest.yml
    ansible-playbook honest.yml --check
    ```

    Each run prints `Password logins are off` for both servers and ends with `changed=0` and `failed=0`. In check mode the read-only tasks still run, because of `check_mode: false`, so the report works there too.

## Troubleshooting

- **`'dict object' has no attribute 'stderr'`:** the debug task runs before the task that registers `nginx_version`, or the `register` name is spelled differently. Names must match exactly.
- **The page change shows no diff:** you ran without `--diff`, or you saved the file before the edit. Run `git diff site.yml` to see your edit.
- **`--step` seems to hang:** it's waiting for your answer. Type `y`, `n` or `c` and press Enter.
- **The history file still has duplicate lines:** you skipped step 11. Delete the file and run the playbook again.

## Check your work

- `--check --diff` showed the page change while `curl` still returned the old page.
- `curl -s http://localhost:8081` and `curl -s http://localhost:8082` both show `version 2`.
- Two runs of `ansible-playbook honest.yml` in a row: the second shows `changed=0` and `failed=0` for web1 and web2.
- `ansible web -b -a 'cat /opt/app/history.txt'` prints one line per server.

## Clean up

Remove the practice files from the servers and delete the practice playbook; keep `site.yml` with its new page, which later labs build on:

```bash
ansible web -b -m ansible.builtin.file -a 'path=/opt/app/history.txt state=absent'
ansible web -b -m ansible.builtin.file -a 'path=/opt/app/first-run.txt state=absent'
rm honest.yml
```

Stop the Codespace when you take a break (it keeps your files and the fleet comes back with `docker compose up -d`); delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
