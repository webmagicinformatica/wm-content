# Lab: Test the nginx role with Molecule and run it in GitHub Actions

**Goal:** give the nginx role a Molecule scenario that builds a fresh Ubuntu container with systemd, applies the role, applies it again to prove nothing changes, and checks the pages it serves. Then add a GitHub Actions workflow that runs the linters, a syntax check and the Molecule test on every push and pull request, and watch it fail and pass on a real pull request.

**Where and cost:** your `ansible-lab` Codespace and its GitHub repository. The Molecule test builds a small Ubuntu image (about a minute the first time) and runs in under a minute after that. GitHub Actions is free for public repositories; a private repository on a free account includes 2,000 minutes a month, and this workflow uses about four per run. No cloud account. About 45 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-lint
  molecule --version
  ```

  ansible-lint passes at the `production` profile, and Molecule prints its version (it came with the development tools).

## 1. A Molecule scenario for the nginx role

1. Create the scenario folder:

   ```bash
   mkdir -p roles/nginx/molecule/default/inventory
   cd roles/nginx/molecule/default
   ```

2. `Dockerfile`, the test image: Ubuntu with systemd and Python, nothing else.

   ```dockerfile
   # A throwaway Ubuntu 24.04 test instance with systemd and Python
   FROM ubuntu:24.04
   RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
         systemd systemd-sysv python3 ca-certificates \
    && apt-get clean && rm -rf /var/lib/apt/lists/*
   STOPSIGNAL SIGRTMIN+3
   CMD ["/sbin/init"]
   ```

3. `inventory/hosts.yml`, how Ansible reaches the instance: through Docker, with no SSH.

   ```yaml
   ---
   all:
     hosts:
       nginx-ubuntu:
         ansible_connection: community.docker.docker
   ```

4. `molecule.yml`, the settings and the test sequence:

   ```yaml
   ---
   ansible:
     executor:
       args:
         ansible_playbook:
           - --inventory=${MOLECULE_SCENARIO_DIRECTORY}/inventory/
     env:
       ANSIBLE_ROLES_PATH: ${MOLECULE_PROJECT_DIRECTORY}/..
   scenario:
     test_sequence:
       - destroy
       - syntax
       - create
       - converge
       - idempotence
       - verify
       - destroy
   ```

   `ANSIBLE_ROLES_PATH` points at the `roles/` folder, so `converge.yml` can find the role by its name.
5. `create.yml`, an ordinary playbook that builds the image and starts the container:

   ```yaml
   ---
   - name: Create
     hosts: localhost
     connection: local
     gather_facts: false
     tasks:
       - name: The test image is built
         community.docker.docker_image_build:
           name: molecule-ubuntu-systemd:24.04
           path: "{{ playbook_dir }}"

       - name: The test instance is running
         community.docker.docker_container:
           name: nginx-ubuntu
           hostname: nginx-ubuntu
           image: molecule-ubuntu-systemd:24.04
           state: started
           privileged: true
           cgroupns_mode: host
           volumes:
             - /sys/fs/cgroup:/sys/fs/cgroup:rw
           tmpfs:
             - /run
             - /run/lock

   - name: Wait for the instance
     hosts: all
     gather_facts: false
     tasks:
       - name: Systemd has finished starting
         ansible.builtin.command: systemctl is-system-running --wait  # noqa: command-instead-of-module  No module reports the boot state.
         register: nginx_test_boot
         changed_when: false
         failed_when: nginx_test_boot.stdout not in ['running', 'degraded']
   ```

   The image is built once and then reused. The second play waits until systemd inside the container has finished starting, so the role doesn't race it.
6. `destroy.yml`:

   ```yaml
   ---
   - name: Destroy
     hosts: localhost
     connection: local
     gather_facts: false
     tasks:
       - name: The test instance is gone
         community.docker.docker_container:
           name: nginx-ubuntu
           state: absent
   ```

7. `converge.yml`, which applies the role with test settings:

   ```yaml
   ---
   - name: Converge
     hosts: all
     # The docker connection logs in as root, so no become is needed.
     tasks:
       - name: Apply the nginx role
         ansible.builtin.include_role:
           name: nginx
         vars:
           nginx_status_page: true
           nginx_app_name: Molecule test
           nginx_team: [Asha]
   ```

8. `verify.yml`, which checks behaviour, not files:

   ```yaml
   ---
   - name: Verify
     hosts: all
     gather_facts: false
     tasks:
       - name: Fetch the home page
         ansible.builtin.uri:
           url: http://localhost/
           return_content: true
         register: nginx_test_home

       - name: The page names this server and the app
         ansible.builtin.assert:
           that:
             - nginx_test_home.status == 200
             - "'Hello from nginx-ubuntu' in nginx_test_home.content"
             - "'Molecule test' in nginx_test_home.content"

       - name: Fetch the status page
         ansible.builtin.uri:
           url: http://localhost/status
           return_content: true
         register: nginx_test_status

       - name: The status page reports active connections
         ansible.builtin.assert:
           that: "'Active connections' in nginx_test_status.content"
   ```

   The registered names start with `nginx_` because ansible-lint expects variables inside a role to carry the role's prefix.
9. Go back to the role folder; Molecule runs from there:

   ```bash
   cd ../..
   pwd
   ```

   It prints `/workspaces/ansible-lab/roles/nginx`.

## 2. Develop with Molecule

10. Create the instance and apply the role:

    ```bash
    molecule converge
    ```

    Molecule runs `create.yml` (building the image the first time), then `converge.yml`. The converge recap shows `nginx-ubuntu : ok=9 changed=5`.
11. Look around inside the instance:

    ```bash
    docker exec -it nginx-ubuntu bash
    systemctl is-active nginx
    exit
    ```

    It prints `active`. (`molecule login` needs the create playbook to record how to connect; with a plain container, `docker exec` does the job.)
12. Run the checks:

    ```bash
    molecule verify
    ```

    All four verify tasks report `ok`.
13. Run the whole sequence, as CI will:

    ```bash
    molecule test
    ```

    Each stage reports `Executed: Successful`: destroy, syntax, create, converge, **idempotence**, verify and destroy. In the idempotence stage, the recap shows `changed=0`: a second run of the role changed nothing.
14. See idempotence catch a mistake. Add this task to the end of `roles/nginx/tasks/configure.yml`:

    ```yaml
    - name: Record when the configuration was applied
      ansible.builtin.shell: date > /var/www/html/applied.txt
    ```

    Run `molecule test`. The idempotence stage fails with `Idempotence test failed because of the following tasks: ... Record when the configuration was applied`. The task changes something on every run. Delete it again, and run `molecule test` once more to see it pass.
15. Go back to the project root: `cd /workspaces/ansible-lab`. Run `ansible-lint`: the Molecule files pass the production profile too.

## 3. A GitHub Actions workflow

16. The lint job needs your vault password to load the variables. Give it to GitHub as an encrypted secret, never as a file: in your `ansible-lab` repository on GitHub, open **Settings > Secrets and variables > Actions**, select **New repository secret**, name it `VAULT_PASSWORD`, paste the vault password you chose in the Vault lab, and select **Add secret**.
17. Create `.github/workflows/ci.yml`:

    ```yaml
    ---
    name: CI
    on:
      push:
      pull_request:

    jobs:
      lint:
        runs-on: ubuntu-24.04
        steps:
          - uses: actions/checkout@v6
          - uses: actions/setup-python@v6
            with:
              python-version: "3.13"
          - name: Install the pinned tools
            run: pip install -r requirements.txt
          - name: Write the vault password from a repository secret
            run: printf '%s\n' "$VAULT_PASSWORD" > ~/.vault_pass_lab && chmod 600 ~/.vault_pass_lab
            env:
              VAULT_PASSWORD: ${{ secrets.VAULT_PASSWORD }}
          - name: yamllint
            run: yamllint .
          - name: ansible-lint
            run: ansible-lint
          - name: Syntax check
            run: ansible-playbook site.yml --syntax-check

      molecule:
        needs: lint
        runs-on: ubuntu-24.04
        steps:
          - uses: actions/checkout@v6
          - uses: actions/setup-python@v6
            with:
              python-version: "3.13"
          - name: Install the pinned tools
            run: pip install -r requirements.txt
          - name: Test the nginx role
            run: molecule test
            working-directory: roles/nginx
    ```

    - The same `requirements.txt` as your Codespace pins the tools.
    - The secret reaches the job through an environment variable and lands in a file only the job can read.
    - `needs: lint` runs Molecule only when the quick checks pass.
18. Check the workflow file locally, then commit and push:

    ```bash
    yamllint .github/workflows/ci.yml
    git add -A && git commit -m "Molecule scenario for nginx, and a CI workflow"
    git push
    ```

19. On GitHub, open the **Actions** tab. A run called **CI** starts for your push. Open it: `lint` runs first, then `molecule`. After about four minutes both show a green tick.

## 4. A pull request that fails, then passes

20. Make a branch with a deliberate lint error:

    ```bash
    git switch -c lint-demo
    sed -i 's/- name: Nginx is installed/- name: nginx is installed/' roles/nginx/tasks/install.yml
    git commit -am "Demo: a lint error" --no-verify
    git push -u origin lint-demo
    ```

    `--no-verify` skips your pre-commit hook. Anyone can do that, or forget to install the hook, which is exactly why CI runs the same checks.
21. On GitHub, select **Compare & pull request**, then **Create pull request**. At the bottom of the pull request, the **CI** checks start. The `lint` job fails; open its log and find `name[casing]: All names should start with an uppercase letter.` The `molecule` job is skipped because it needs `lint`.
22. Fix it and push:

    ```bash
    sed -i 's/- name: nginx is installed/- name: Nginx is installed/' roles/nginx/tasks/install.yml
    git commit -am "Fix the task name"
    git push
    ```

    The checks run again, and both jobs pass. Merge the pull request with **Merge pull request**, then in the Codespace:

    ```bash
    git switch main
    git pull
    ```

## Troubleshooting

- **`Computed fully qualified role name of nginx does not follow current galaxy requirements`:** `namespace` and `role_name` are missing from `roles/nginx/meta/main.yml`; see the lint lab.
- **`sudo: not found` during converge:** `become: true` is in `converge.yml`; the docker connection is already root, and the test image has no sudo.
- **`the role 'nginx' was not found`:** run Molecule from `roles/nginx`, and check `ANSIBLE_ROLES_PATH` in `molecule.yml`.
- **The `lint` job fails with `The vault password file ... was not found`:** the `VAULT_PASSWORD` secret is missing or misspelled.
- **Systemd never reaches `running` in the container:** make sure `privileged`, `cgroupns_mode: host` and the `/sys/fs/cgroup` volume are all in `create.yml`.

## Check your work

- `molecule test` reports every stage, including idempotence, as `Executed: Successful`.
- On GitHub, the pull request showed the `lint` check failing on the task name, then both checks passing after the fix.
- The `main` branch's latest **CI** run is green.

## Clean up

Molecule's `destroy` stage already removed the test container. Remove the test image if you want the space back, and the merged branch:

```bash
docker rmi molecule-ubuntu-systemd:24.04
git branch -d lint-demo
```

Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly allowances.
