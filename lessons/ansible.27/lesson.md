# Keeping secrets out of output and logs: no_log, masking and secret stores

Vault keeps secrets safe in Git. But at run time Ansible decrypts them, passes them to modules and prints results, and a secret printed once lives forever in a CI log or a terminal scrollback. Think of `no_log` as closing the door during a private conversation: the work still happens, but nobody outside hears the details.

## no_log

```yaml
- name: Application users exist
  ansible.mariadb.mariadb_user:
    name: shop_app
    password: "{{ db_app_password }}"
    priv: "shop.*:ALL"
  no_log: true
```

With `no_log: true`, Ansible replaces the task's arguments and results in the output with `the output has been hidden due to the fact that 'no_log: true' was specified for this result`. In a loop, each item shows `(censored due to no_log)`. The task still runs and still reports `ok` or `changed`. The catch: when it fails, the error is hidden too. Remove `no_log` temporarily on a test system to debug, never in production.

Modules also mark their own sensitive options, such as `password`, as no_log, so ansible-core registers those values as secrets and prints `$REDACTED$` in their place, even without the keyword.

## Automatic masking in ansible-core 2.22

ansible-core 2.22 tracks known secrets, such as values decrypted from Vault, and replaces them with `$REDACTED$` wherever they would appear in output: debug messages, command lines, `stdout` and registered results. Run a `debug` of a vaulted variable and you'll see `"db_password": "$REDACTED$"`.

Masking matches the **exact** value. A value **derived** from a secret, such as `{{ db_password | upper }}` or the secret inside a longer string after a filter changes it, is a different string and is printed in full. So masking is a safety net, not a reason to drop `no_log`.

## The usual leaks

- A `debug` task added "just to check" a secret.
- `-v` to `-vvvv` runs in CI, which print task arguments and results.
- A failed task whose error message contains the command line, with the password in it.
- Secrets passed with `-e` on the command line, which land in shell history and process lists.
- `register` results printed later, or written into a report.
- Templates that write secrets into world-readable files: set `mode: "0600"` and an owner.

## Reading secrets from a store

Instead of keeping secrets in the repository at all, a **lookup** can read them at run time from a secret manager. Lookups run on the **control node**: Ansible fetches the value, then sends it only to the hosts and tasks that use it.

```yaml
db_app_password: "{{ lookup('community.hashi_vault.vault_kv2_get', 'apps/shop', engine_mount_point='secret').secret.password }}"
```

- HashiCorp Vault: the `community.hashi_vault` collection.
- AWS Secrets Manager: `amazon.aws.secretsmanager_secret`.
- Azure Key Vault: `azure.azcollection.azure_keyvault_secret`.

The control node authenticates to the store with its own identity, such as a token from the environment, an AWS role or an Azure managed identity, so nothing secret lives in the playbook. Rotation happens in the store; the next run picks up the new value.

## Secrets in CI

- Keep the vault password or store credentials as **pipeline secrets**, which CI systems mask in their logs.
- Never commit them as files, and never `echo` them.
- Prefer short-lived credentials, such as OpenID Connect from the pipeline to a cloud account, over long-lived keys.
- Don't run CI with high verbosity by default.

## Least privilege for the automation user

- SSH keys only, no passwords; a separate key per environment.
- A dedicated automation user, with sudo limited where you can.
- Separate credentials for development and production, so a leak in one doesn't open the other.
- Remove access when people or pipelines no longer need it.

## Try it

1. Add a `debug` of a vaulted variable to a test play and run it: you see `$REDACTED$`.
2. Debug `{{ my_secret | upper }}` instead and see the value printed: masking matches exact values only.
3. Add `no_log: true` to the task that uses the secret and run with `-v`.
4. Clean up: delete the debug tasks.

## Common mistakes

- Trusting automatic masking for values that a filter has changed.
- `no_log` on a whole play, which hides every error.
- Writing a secret into a file with default, world-readable permissions.
- Using one admin account for every environment.

## Key terms

- **no_log**: a task keyword that hides its arguments and results.
- **Masking**: replacing known secret values with `$REDACTED$` in output.
- **Secret lookup**: reading a secret from a store at run time on the control node.
