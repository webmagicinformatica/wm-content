# Lab: Capstone: rebuild the fleet and deploy everything with one command

**Goal:** prove that your repository fully describes your system. You'll destroy every server in the fleet, recreate them as blank machines, and deploy the whole stack (common setup, nginx web servers, the HAProxy load balancer and MariaDB) with one `ansible-playbook site.yml` run. Then you'll check it end to end, run it again to prove nothing changes, run the linters, Molecule and CI one last time, and write a README so someone else can do the same.

**Where and cost:** your `ansible-lab` Codespace and its GitHub repository. No cloud account. The CI run uses about four minutes of GitHub Actions, free for public repositories and within the 2,000 free monthly minutes for private ones. About 45 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  git status --short
  ls ~/.vault_pass_lab
  ```

  `git status` shows nothing uncommitted: everything you built is in the repository, which is exactly what this lab tests. The vault password file exists.

## 1. Destroy and recreate the fleet

1. Remove every fleet container:

   ```bash
   cd fleet
   docker compose down
   docker compose ps
   ```

   `down` lists each container as `Removed`, and `ps` shows an empty table. web1, web2, db1 and lb1 are gone, with everything Ansible ever installed on them.
2. Create fresh ones from the base images:

   ```bash
   docker compose up -d --build
   docker compose ps
   cd ..
   ```

   `ps` lists web1, web2, db1 and lb1 as `Up`. They're blank: SSH and Python, nothing else.
3. Prove they're blank:

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8080/
   ```

   It prints `000`: no load balancer, no web servers.
4. Clear the fact cache, so nothing remembered from the old containers is used:

   ```bash
   rm -rf .facts_cache
   ```

## 2. One command

5. Deploy everything:

   ```bash
   time ansible-playbook site.yml
   ```

   `site.yml` imports the common, web, load balancer and database playbooks in turn. On fresh machines almost every task reports `changed`. The recap looks like this (your counts depend on the tasks you added along the way):

   ```text
   db1   : ok=17   changed=15   unreachable=0    failed=0    skipped=1
   lb1   : ok=12   changed=10   unreachable=0    failed=0    skipped=0
   web1  : ok=16   changed=12   unreachable=0    failed=0    skipped=0
   web2  : ok=16   changed=12   unreachable=0    failed=0    skipped=0
   ```

   `failed=0` and `unreachable=0` on every host are what matter. `time` shows the whole stack took about a minute.
6. If the run stops on an error, you've found a step that only ever existed on the old servers, perhaps something you fixed by hand in an earlier lab. Add it to the right role, commit, and repeat from step 1. That's the point of the capstone.

## 3. Check it end to end

7. Through the load balancer, requests alternate between the web servers:

   ```bash
   for i in 1 2 3 4; do curl -s http://localhost:8080/ | grep -o "Hello from web[0-9]"; done
   ```

   It prints `Hello from web1`, `Hello from web2`, `Hello from web1`, `Hello from web2`.
8. The database and its application user exist:

   ```bash
   ansible db1 -b -a "mariadb -N -e 'SHOW DATABASES'"
   ansible db1 -b -a "mariadb -N -e 'SELECT User, Host FROM mysql.user'"
   ```

   The first lists `shop` among the system databases; the second includes `shop_app` with `localhost`.
9. The common setup reached every node:

   ```bash
   ansible all -a "id deploy"
   ```

   Each host prints a `uid=... (deploy)` line.

## 4. Prove it's idempotent

10. Run it again:

    ```bash
    ansible-playbook site.yml
    ```

    Every host shows `changed=0` and `failed=0`. The automation describes the system exactly: running it again finds nothing to do.
11. Preview a release without making it. Override the version from `vars/app.yml` on the command line:

    ```bash
    ansible-playbook site.yml --limit web --check --diff -e app_version=2.5.0
    ```

    For web1 and web2, the diff shows `-<p>fleet-demo 2.4.1 is looked after by ...` and `+<p>fleet-demo 2.5.0 ...` in the page, and the same change in the version file. Check mode reports `changed`, but nothing on the servers changes: `curl -s http://localhost:8080/ | grep fleet-demo` still shows 2.4.1.

## 5. Lint, test and CI one last time

12. Run the quality checks:

    ```bash
    yamllint .
    ansible-lint
    (cd roles/nginx && molecule test)
    ```

    yamllint prints nothing, ansible-lint ends with `Profile 'production' was required, and it passed.`, and every Molecule stage reports `Executed: Successful`.

## 6. Write the README

13. Replace `README.md` with a description that lets a new teammate run everything. Start from this and adjust it to your project:

    ````markdown
    # ansible-lab

    Ansible code for the lab fleet: two nginx web servers behind HAProxy, and MariaDB.

    ## What's here

    - `site.yml` deploys everything; `web.yml`, `lb.yml`, `db.yml` and `common.yml` deploy one tier.
    - `rolling.yml` updates the web servers one at a time through the load balancer.
    - `roles/`: common, nginx (with a Molecule test), haproxy, mariadb.
    - `inventory/`: the static inventory, the Docker plugin and constructed groups.
    - `rulebooks/`: an Event-Driven Ansible rulebook that restarts nginx on alerts.
    - `ee/`: the execution environment definition (`fleet-ee`).

    ## Run it

    1. Open the repository in a Codespace; the tools install from `requirements.txt`.
    2. Save the vault password in `~/.vault_pass_lab` (ask the team; never commit it).
    3. Install the collections: `ansible-galaxy collection install -r collections/requirements.yml`
    4. Start the fleet: `cd fleet && docker compose up -d --build && cd ..`
    5. Deploy: `ansible-playbook site.yml`

    Preview changes first with `--check --diff`. CI runs yamllint, ansible-lint, a syntax check
    and Molecule on every push and pull request.
    ````

14. Commit and push, and watch CI:

    ```bash
    git add -A
    git commit -m "Capstone: rebuild from scratch, and a README"
    git push
    ```

    The pre-commit hook passes. On GitHub, the **Actions** tab shows the **CI** run with `lint` and `molecule` both green after about four minutes, and the repository's front page shows your README.

## Troubleshooting

- **`UNREACHABLE` for every host straight after `up`:** the containers were still starting. Wait ten seconds and run the playbook again.
- **`Permission denied (publickey)`:** the images were built with an old key. Copy `.lab/ansible_key.pub` into `fleet/` again and run `docker compose up -d --build --force-recreate` in `fleet/`.
- **A task fails on db1 with a vault error:** `~/.vault_pass_lab` is missing or holds the wrong password.
- **The load balancer always answers from the same web server:** check that both web servers ran the web play, then run `ansible-playbook lb.yml` again.
- **The second run shows `changed` on a task:** that task isn't idempotent. Look at what it does on every run; usually it needs `changed_when`, or a module instead of `command`.

## Check your work

- A freshly recreated fleet was fully configured by one `ansible-playbook site.yml` run.
- The load balancer served both web servers, and `shop` and `shop_app` exist on db1.
- A second run reported `changed=0` on every host.
- yamllint, ansible-lint and Molecule pass, the latest CI run on `main` is green, and the README explains how to run the project.

## Clean up

This is the last lab. Stop the fleet:

```bash
cd fleet && docker compose down && cd ..
```

Then delete the Codespace: on github.com, open **Codespaces** from your profile menu, select **...** next to the `ansible-lab` Codespace and select **Delete**. Your work stays in the GitHub repository, so you can create a new Codespace from it at any time and rebuild everything with the steps in your README. Nothing here costs money within the free monthly allowances.
