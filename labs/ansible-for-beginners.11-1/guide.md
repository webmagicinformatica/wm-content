# Lab: Lint and fix the project

**Goal:** bring the whole project up to ansible-lint's `production` profile. You'll run the linter and read its findings, clear the role skeleton leftovers, let `--fix` handle the mechanical changes, require the production profile in `.ansible-lint`, accept one justified exception with `noqa`, and add `yamllint` and a pre-commit hook so no finding reaches a commit again.

**Where and cost:** your `ansible-lab` Codespace. ansible-lint and yamllint came with the development tools; you'll add pre-commit. No cloud account, no cost beyond the free monthly Codespaces allowance. About 30 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  git status --short
  ```

  The run ends with `changed=0` and `failed=0`, and `git status` shows nothing uncommitted, so you can compare every change the linter makes.

## 1. Run the linter

1. Run it on the whole project:

   ```bash
   ansible-lint
   ```

   Findings scroll past, each with a rule name, a file and line, and a message. Read the summary at the end: a count per rule, and `Last profile that met the validation criteria was 'min'` (or similar). Your list depends on the files you have, but most projects at this point show:
   - `meta-incorrect` and `schema` in `roles/*/meta/main.yml`: placeholder values such as `author: your name` that `ansible-galaxy role init` left behind;
   - `name[play]`, `role-name[path]` and `yaml[comments]` in `roles/*/tests/test.yml`, another leftover;
   - `name[casing]` for task names starting with a lower-case letter, such as `cron is installed`;
   - `yaml[comments]` for a comment without a space after `#`.
2. If you still have practice playbooks from earlier labs that nothing imports, such as `facts.yml` or `vars.yml`, delete them now: code you don't use is code you have to keep clean.

## 2. Clear the role leftovers

3. Each role's `tests/` folder is the old way of testing roles; the next lab adds Molecule instead. Delete them:

   ```bash
   rm -rf roles/*/tests
   ```

4. Replace each role's `meta/main.yml` with real values. For the nginx role:

   ```yaml
   ---
   galaxy_info:
     namespace: lab
     role_name: nginx
     author: Lab team
     description: The nginx role for the lab fleet
     license: MIT
     min_ansible_version: "2.22"
     platforms:
       - name: Ubuntu
         versions: [noble]
       - name: EL
         versions: ["10"]
     galaxy_tags: []
   dependencies: []
   ```

   Write the same file for `common`, `mariadb` and `haproxy`, changing `role_name` and `description`. `namespace` and `role_name` give each role a full name, `lab.nginx`, which Molecule checks in the next lab.
5. Fix the comment that `role init` put on the first line of some files:

   ```bash
   sed -i 's/^#SPDX/# SPDX/' roles/*/*/main.yml
   ```

6. Run `ansible-lint` again. The meta and tests findings are gone; what's left is mostly `name[casing]`.

## 3. Let --fix do the rest

7. Run:

   ```bash
   ansible-lint --fix
   ```

   It reports `Modified ... files` and, for most projects, no findings left at the default profile.
8. Read what changed before you keep it:

   ```bash
   git diff --stat
   git diff tasks/cron_RedHat.yml roles/common/tasks/main.yml
   ```

   You see task names with a capital first letter (`Cron is installed`, `Nginx is installed`), a `---` added at the top of YAML files that lacked one, single quotes changed to double quotes, and two spaces before inline comments reduced to one. None of it changes what the playbooks do.
9. Prove it: run `ansible-playbook site.yml`. Still `changed=0` and `failed=0`.

## 4. Require the production profile

10. Create `.ansible-lint` in the project root:

    ```yaml
    ---
    profile: production
    exclude_paths:
      - .artifacts/
      - collections/
      - ee/context/
      - fleet/
    ```

    `exclude_paths` keeps generated and non-Ansible folders out of the check.
11. Run `ansible-lint`. It ends with `Profile 'production' was required, and it passed.` If it lists anything, fix it; the message says what the rule wants.

## 5. One justified exception

12. Create `patch.yml`, a playbook for urgent security updates:

    ```yaml
    ---
    - name: Apply urgent security updates
      hosts: all
      become: true
      tasks:
        - name: OpenSSL is at the newest version from the distribution
          ansible.builtin.package:
            name: openssl
            state: latest
    ```

13. Run `ansible-lint patch.yml`. It fails with `package-latest: Package installs should not use latest.` The rule is right in general: `latest` makes runs unpredictable. Here, though, getting the newest security fix is the whole point.
14. Accept this one case with a reason. Change the `state` line to:

    ```yaml
            state: latest  # noqa: package-latest  Urgent fixes must not wait for a version bump.
    ```

    Run `ansible-lint` again: `production` passes. The rule still applies everywhere else.
15. Preview what the playbook would do, without changing anything: `ansible-playbook patch.yml --check`. Hosts with a newer OpenSSL available show `changed`.

## 6. yamllint and pre-commit

16. Create `.yamllint`, with settings that agree with ansible-lint:

    ```yaml
    ---
    extends: default
    ignore: |
      .artifacts/
      collections/
      ee/context/
      group_vars/*/vault.yml
    rules:
      comments:
        min-spaces-from-content: 1
      comments-indentation: false
      braces:
        max-spaces-inside: 1
      line-length:
        max: 160
      octal-values:
        forbid-implicit-octal: true
        forbid-explicit-octal: true
      truthy:
        allowed-values: ["true", "false"]
        check-keys: false
    ```

    The encrypted vault file isn't YAML a linter can read, so it's ignored. `check-keys: false` lets keys such as `on:` in GitHub Actions workflows through, while values must still be `true` or `false`. Run `yamllint .`: no output means no problems.
17. Install pre-commit, and pin it with your other tools:

    ```bash
    echo "pre-commit" >> requirements.txt
    pip install -r requirements.txt
    ```

18. Create `.pre-commit-config.yaml`:

    ```yaml
    ---
    # Run the same linters, from requirements.txt, before every commit
    repos:
      - repo: local
        hooks:
          - id: yamllint
            name: yamllint
            entry: yamllint
            language: system
            types: [yaml]
          - id: ansible-lint
            name: ansible-lint
            entry: ansible-lint
            language: system
            pass_filenames: false
            types: [yaml]
    ```

    `repo: local` with `language: system` runs the linters you installed from `requirements.txt`, so the hook, your terminal and CI all use the same versions.
19. Turn the hook on and run it over everything:

    ```bash
    pre-commit install
    pre-commit run --all-files
    ```

    Both lines end in `Passed`.
20. See it stop a bad commit. Change `OpenSSL is at the newest` to `openssl is at the newest` in `patch.yml`, then:

    ```bash
    git add patch.yml
    git commit -m "Test the hook"
    ```

    `ansible-lint....Failed` with `name[casing]`, and no commit is made. Put the capital `O` back.

## Troubleshooting

- **`[DEPRECATION WARNING]: oneline has been deprecated` (and `tree`) from ansible-lint:** it loads every callback plugin while it inspects the project. The warnings are harmless.
- **ansible-lint asks for the vault password, or fails with `The vault password file ... was not found`:** it runs syntax checks that load your variables; check that `~/.vault_pass_lab` exists.
- **`pre-commit: command not found`:** step 17 didn't run in this Codespace.
- **`--fix` changed something you didn't want:** `git checkout -- <file>` restores it; fix that one by hand.

## Check your work

- `ansible-lint` ends with `Profile 'production' was required, and it passed.`
- `patch.yml` has exactly one `noqa`, with a reason.
- `pre-commit run --all-files` shows `Passed` for yamllint and ansible-lint.
- `ansible-playbook site.yml` still reports `changed=0`.

## Clean up

Commit the result; the hook runs, and passes:

```bash
git add -A && git commit -m "Lint to the production profile, with pre-commit"
```

Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
