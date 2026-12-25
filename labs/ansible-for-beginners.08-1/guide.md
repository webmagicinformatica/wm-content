# Lab: Ansible Vault for the database secrets

**Goal:** take the database password out of plain text. You'll move it into an encrypted `group_vars/db/vault.yml`, point to it from a plain `vars.yml`, run with a prompt and then with a password file kept outside Git, encrypt a single value, use two vault IDs and rekey one, see what ansible-core 2.22 masks and what it doesn't, and fix a `become_user` failure.

**Where and cost:** your `ansible-lab` Codespace with the fleet running and the `mariadb` role from the previous lab. No cloud account, no cost beyond the free monthly Codespaces allowance. About 35 minutes.

## Before you start

- In the Codespace terminal:

  ```bash
  cd /workspaces/ansible-lab
  (cd fleet && docker compose up -d)
  ansible-playbook site.yml
  ```

  The run ends with `changed=0` and `failed=0` for all three hosts.
- `db.yml` has `password: lab-only-password` in plain text, and it's in your last commit. That's the problem this lab fixes. Because the old value is already in Git history, you'll also **change** the password, not just hide it: anything that was ever committed in plain text counts as leaked.

## 1. Encrypt the password

1. `group_vars/db` can be a folder: every file in it is loaded for the `db` group. Create it, then create the encrypted file:

   ```bash
   mkdir -p group_vars/db
   EDITOR=nano ansible-vault create group_vars/db/vault.yml
   ```

   Enter a vault password twice (choose one for this lab and remember it). nano opens an empty file. Type:

   ```yaml
   ---
   vault_db_app_password: Lab-only-2026-pw
   ```

   Save with `Ctrl+O`, `Enter`, and leave with `Ctrl+X`.
2. Look at what's on disk:

   ```bash
   head -3 group_vars/db/vault.yml
   ```

   The first line is `$ANSIBLE_VAULT;1.1;AES256`, then lines of hex. The password isn't in the file in any readable form.
3. Create the plain pointer file `group_vars/db/vars.yml`:

   ```yaml
   ---
   db_app_password: "{{ vault_db_app_password }}"
   ```

   Anyone can search for `db_app_password` and see where its value comes from, without decrypting anything.
4. In `db.yml`, change the user's password line to:

   ```yaml
               password: "{{ db_app_password }}"
   ```

## 2. Run with the password

5. Run without telling Ansible the vault password:

   ```bash
   ansible-playbook db.yml
   ```

   It stops at once with `[ERROR]: Attempting to decrypt but no vault secrets found.`
6. Run with a prompt:

   ```bash
   ansible-playbook db.yml --ask-vault-pass
   ```

   Enter the vault password. The user task reports `changed` with `(censored due to no_log)`: MariaDB now has the new password.
7. Prove it:

   ```bash
   ansible db -b -a "mariadb -u shop_app -pLab-only-2026-pw -e 'SELECT CURRENT_USER()' shop" --ask-vault-pass
   ```

   It prints `shop_app@localhost`. Ad hoc commands need the vault password too, because they also load `group_vars/db/`. The old password, `lab-only-password`, now fails with `Access denied`.
8. Typing the password every time gets old. Put it in a file **outside** the repository, readable only by you:

   ```bash
   read -rsp "Vault password: " p && printf '%s\n' "$p" > ~/.vault_pass_lab && unset p && echo
   chmod 600 ~/.vault_pass_lab
   ```

   `read -s` keeps the password off the screen and out of your shell history.
9. Make it the default. Add this line under `[defaults]` in `ansible.cfg`:

   ```ini
   vault_password_file = ~/.vault_pass_lab
   ```

10. Run `ansible-playbook db.yml` with no extra options: `changed=0`, no prompt. The password file lives in your home folder, not in the project, so it can't be committed. If you ever keep one inside a project, list it in `.gitignore` first.

## 3. One value, two vault IDs, a rekey

11. Encrypt a single value:

    ```bash
    ansible-vault encrypt_string 'smtp-lab-token-123' --name app_smtp_token
    ```

    The output starts with `app_smtp_token: !vault |` followed by an encrypted block. You could paste it into any plain YAML file; the rest of that file stays readable. You don't need it in this lab, so don't paste it anywhere.
12. Create two demo secrets for two environments, each with its own password:

    ```bash
    mkdir -p vault-demo
    printf -- '---\napi_token: dev-token-111\n' > vault-demo/dev.yml
    printf -- '---\napi_token: prod-token-999\n' > vault-demo/prod.yml
    ansible-vault encrypt --vault-id dev@prompt --encrypt-vault-id dev vault-demo/dev.yml
    ansible-vault encrypt --vault-id prod@prompt --encrypt-vault-id prod vault-demo/prod.yml
    head -1 vault-demo/dev.yml vault-demo/prod.yml
    ```

    Choose a different password for each when prompted. The headers now name their IDs: `$ANSIBLE_VAULT;1.2;AES256;dev` and `$ANSIBLE_VAULT;1.2;AES256;prod`. You need `--encrypt-vault-id` here because `ansible.cfg` already supplies a `default` ID, so Ansible needs to be told which one to encrypt with.
13. Create `vault-demo/show.yml`:

    ```yaml
    ---
    - name: Show which token each environment would use
      hosts: localhost
      gather_facts: false
      tasks:
        - name: Load the dev and prod secrets
          ansible.builtin.include_vars:
            file: "{{ item }}.yml"
            name: "{{ item }}"
          loop: [dev, prod]

        - name: Show their lengths, never the values
          ansible.builtin.debug:
            msg: "dev token has {{ dev.api_token | length }} characters, prod token has {{ prod.api_token | length }}"

        - name: Try to print one
          ansible.builtin.debug:
            var: prod.api_token
    ```

14. Run it with only the dev password:

    ```bash
    ansible-playbook vault-demo/show.yml --vault-id dev@prompt
    ```

    The prod item fails with `Decryption failed (no vault secrets were found that could decrypt)`. Someone who only has the dev password can't read production secrets.
15. Run it with both:

    ```bash
    ansible-playbook vault-demo/show.yml --vault-id dev@prompt --vault-id prod@prompt
    ```

    You see `dev token has 13 characters, prod token has 14`, and the last task prints `"prod.api_token": "$REDACTED$"`.
16. Rekey the prod file, as you would after someone with the prod password leaves the team:

    ```bash
    ansible-vault rekey --vault-id prod@prompt --new-vault-id prod@prompt vault-demo/prod.yml
    ```

    Enter the old password, then the new one twice. It prints `Rekey successful`. Run step 15 again with the new prod password to check.

## 4. What masking catches, and what it doesn't

17. Create `vault-demo/leak.yml`:

    ```yaml
    ---
    - name: See what masking catches
      hosts: db
      gather_facts: false
      tasks:
        - name: The vaulted value itself
          ansible.builtin.debug:
            var: db_app_password

        - name: The same value after a filter
          ansible.builtin.debug:
            msg: "{{ db_app_password | upper }}"
    ```

18. Run `ansible-playbook vault-demo/leak.yml`. The first task prints `"db_app_password": "$REDACTED$"`. The second prints `LAB-ONLY-2026-PW`: a filter made a new string, and masking only matches the exact secret. That's why the user task in the role keeps `no_log: true`, and why debug tasks for secrets don't belong in real playbooks.

## 5. become_user and the acl package

19. Try to run a command as the application user:

    ```bash
    ansible web -b --become-user deploy -a whoami
    ```

    It fails with `Failed to set permissions on the temporary files Ansible needs to create when becoming an unprivileged user`. Ansible connected as `ansible` and wrote the module to a temporary file that `deploy` can't read, and the containers have no ACL tools to grant access.
20. Add `acl` to the common packages in `roles/common/defaults/main.yml`:

    ```yaml
    common_packages:
      - git
      - tree
      - rsync
      - acl
    ```

    Run `ansible-playbook common.yml`: one `changed` per host.
21. Run step 19 again: each host prints `deploy`. Ansible may warn that it created `/home/deploy/.ansible/tmp` with mode `0700`; that's harmless here.

## Troubleshooting

- **`Decryption failed (no vault secrets were found that could decrypt)` after step 9:** `~/.vault_pass_lab` holds a different password from the one you chose in step 1. Check with `ansible-vault view group_vars/db/vault.yml --ask-vault-pass`, then recreate the file with step 8.
- **`The vault-ids dev,default are available to encrypt`:** add `--encrypt-vault-id dev` (or `prod`), as in step 12.
- **nano isn't installed:** use `EDITOR=vi`, or any editor you know.
- **`Access denied for user 'shop_app'` with the new password:** the run in step 6 didn't change the user; run `ansible-playbook db.yml -v` and look at the user task.

## Check your work

- `git grep -n "Lab-only-2026-pw"` finds nothing, and `head -1 group_vars/db/vault.yml` shows the vault header.
- `ansible-playbook site.yml` runs with no prompt and reports `changed=0` and `failed=0`.
- `shop_app` logs in with the vaulted password, and `lab-only-password` is refused.
- `vault-demo/leak.yml` printed `$REDACTED$` for the vaulted value.
- `ansible web -b --become-user deploy -a whoami` prints `deploy`.

## Clean up

Delete the demo folder, which used throwaway passwords, then commit:

```bash
rm -rf vault-demo
git add -A && git commit -m "Vault for the database password, acl for become_user"
```

Keep `~/.vault_pass_lab`: later labs need it. Stop the Codespace when you take a break; delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
