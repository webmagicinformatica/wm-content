# Ansible Vault: encrypt files and values, vault IDs and password files

Playbooks need secrets: database passwords, API tokens, private keys. Leaving them in plain text in Git means everyone who can read the repository, and every copy of it, holds your production passwords. **Ansible Vault** encrypts data with AES-256 so secrets can live in the same repository as the playbooks. Think of a locked safe in a shared office: everyone can see the safe, only people with the code can open it.

## Encrypting whole files

```bash
ansible-vault create group_vars/db/vault.yml     # opens your editor, saves encrypted
ansible-vault edit group_vars/db/vault.yml       # decrypts to a temp file, re-encrypts on save
ansible-vault view group_vars/db/vault.yml       # read without editing
ansible-vault encrypt secrets.yml                # encrypt an existing plain file
ansible-vault decrypt secrets.yml                # back to plain text (rarely needed)
ansible-vault rekey group_vars/db/vault.yml      # change the password
```

An encrypted file starts with a header such as `$ANSIBLE_VAULT;1.1;AES256` followed by lines of hex. Ansible decrypts it in memory when a playbook loads it; the plain text never touches the disk.

To see which files in a project are encrypted, search for the header: `grep -rl '^\$ANSIBLE_VAULT' .` lists them. Encrypted files still show up in `git diff`, but only as changed lines of ciphertext, so reviews show that a secret changed without showing what it is.


## Encrypting one value

`encrypt_string` encrypts a single value that you paste into an ordinary YAML file:

```bash
ansible-vault encrypt_string 'lab-only-password' --name db_app_password
```

```yaml
db_app_password: !vault |
          $ANSIBLE_VAULT;1.1;AES256
          6464353337616362336337373866393734393731...
```

This keeps the rest of the file readable in reviews. Whole-file encryption is simpler when a file holds several secrets, and it hides the variable names too.

## Running with Vault

Ansible needs the password to decrypt:

- `--ask-vault-pass` prompts for it.
- `--vault-password-file ~/.vault_pass` reads it from a file.
- `vault_password_file = ~/.vault_pass` under `[defaults]` in `ansible.cfg` makes that the default.

Keep the password file **outside** the repository, or list it in `.gitignore`, and give it permissions `0600`. Committing it would hand out the key with the safe.

In CI, store the vault password as a pipeline secret, write it to a temporary file at the start of the job with permissions `0600`, pass it with `--vault-password-file`, and delete it at the end. The repository never contains it, and the pipeline logs never print it.


## Vault IDs: one password per environment

A **vault ID** labels encrypted content, so development and production can use different passwords:

```bash
ansible-vault encrypt --vault-id dev@prompt group_vars/dev/vault.yml
ansible-vault encrypt --vault-id prod@~/.vault_pass_prod group_vars/prod/vault.yml
ansible-playbook site.yml --vault-id dev@prompt --vault-id prod@~/.vault_pass_prod
```

The header becomes `$ANSIBLE_VAULT;1.2;AES256;prod`. Ansible tries the matching ID first. People who only work on development never need the production password.

## A layout that stays readable

```text
group_vars/db/
  vars.yml      # db_app_password: "{{ vault_db_app_password }}"
  vault.yml     # encrypted: vault_db_app_password: ...
```

`group_vars/db` can be a **folder**; every file inside is loaded for the group. `vars.yml` stays plain, so anyone can search for `db_app_password` and see where it comes from. `vault.yml` holds the real values with a `vault_` prefix. Reviewers see which variables exist without decrypting anything.

## Password client scripts

A vault password file that is **executable** is run, and its output is used as the password. That lets a small script fetch the password from a secret manager or the operating system's keyring, so no password file sits on disk. Scripts whose name ends in `-client` (such as `vault-pass-client.py`) are also given the vault ID with `--vault-id`, so one script can serve several environments.

## Limits

- Anyone with the password can read **every** secret it protects. Use separate vault IDs per environment.
- Vault protects data at rest in Git. Once decrypted, values can still leak through output; ansible-core 2.22 masks them automatically, but `no_log` still matters.
- Rotating a password means `ansible-vault rekey` on every file that uses it, plus changing the secret itself if it might have leaked.
- For many teams and frequent rotation, a dedicated secret store read with a lookup can be a better fit.

## Try it

1. Create `group_vars/db/vault.yml` with `ansible-vault create` and one `vault_` variable.
2. Reference it from `group_vars/db/vars.yml` and print a harmless message that uses it with `--ask-vault-pass`.
3. Run `git diff` to see that only ciphertext would be committed.
4. Clean up: keep the files; just never commit the password.

## Common mistakes

- Committing `.vault_pass` alongside the encrypted files.
- `ansible-vault decrypt` to edit a file, then forgetting to encrypt it again; use `edit`.
- One vault password shared by development and production.
- Debugging a vaulted variable "just to check".

## Key terms

- **Ansible Vault**: built-in AES-256 encryption for files and values.
- **Vault ID**: a label that selects which password decrypts which content.
- **encrypt_string**: encrypts one value for use inside a YAML file.
