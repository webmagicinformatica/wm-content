# Write, test and attach policies with the CLI and UI

You have written a policy for octo-app in a text file. It still does nothing. It has to be stored in Vault under a name, attached to the right role, and tested before the app depends on it. Each of those steps has a command, a place in the UI and one or two surprises worth knowing.

## The policy commands

All policy commands work on the `sys/policies/acl` API, so the token you use needs permission there. In the labs, that is the root token.

| Command | What it does |
|---|---|
| `vault policy fmt octo-app.hcl` | Checks the HCL syntax and rewrites the file in a standard layout |
| `vault policy write octo-app octo-app.hcl` | Creates the policy `octo-app`, or replaces it if it exists |
| `vault policy read octo-app` | Prints the stored policy |
| `vault policy list` | Lists policy names, including `default` and `root` |
| `vault policy delete octo-app` | Deletes it (not allowed for `default` or `root`) |

A typical round:

```bash
cat > octo-app.hcl <<'EOF'
path "secret/data/octo-app/*" {
  capabilities = ["read"]
}
EOF
vault policy fmt octo-app.hcl
vault policy write octo-app octo-app.hcl
vault policy read octo-app
```

`vault policy write` replaces the whole policy each time. There is no "add one rule" command: edit the file and write it again. You can also pass `-` as the file name and send the policy on standard input.

## The same in the UI

Sign in to the UI (on the lab dev server, http://127.0.0.1:8200/ui with the token method), then:

1. Choose **Access control**, then **ACL policies**, in the left menu. In Vault 1.19, the exam's version, it is a top-level **Policies** item that opens **ACL Policies**. The list shows `default`, `root` and your own.
2. Choose **Create ACL policy**.
3. Type a **Name**, such as `octo-app`, and paste the HCL into the **Policy** editor, or upload the file.
4. Save the policy. Opening a policy from the list shows it, with an option to edit or delete it.

Menu labels can change a little between Vault versions; check the current documentation if yours differ.

If a user signs in and sees no create or edit button, the UI is not broken. The UI only shows actions the token is allowed to perform, and that user's policies give no capabilities on `sys/policies/acl` (or `sys/policies/acl/<name>`).

## Attaching a policy

A policy does nothing until it is attached. The common places:

- **An auth method user or role**, with `token_policies`. Every token issued at login carries it:
  ```bash
  vault write auth/approle/role/octo-app token_policies=octo-app
  vault write auth/userpass/users/asha/policies token_policies=team-a
  ```
- **An entity or a group**, with `policies` on `identity/entity` or `identity/group`. These appear as `identity_policies` on the token.
- **A token you create directly**: `vault token create -policy=octo-app`. A non-root token can only give a child token policies it has itself.

The `default` policy is added automatically unless it is switched off.

## When changes take effect

Two kinds of change behave differently, and the exam likes this point:

- **Changing a policy's rules** (`vault policy write` with new content) takes effect for **existing tokens** at their next request. Tokens store policy names, not rules, so Vault always checks the current rules.
- **Changing which policies a role or user has** (`token_policies`) affects only **new tokens**, issued at the next login. Tokens that already exist keep the list of policy names they were created with. Identity policies on entities and groups are read at request time, so changes there reach existing tokens too.

## Testing what a token can do

Don't wait for the app to fail. `vault token capabilities` asks Vault what a token may do on a path:

```bash
vault token capabilities secret/data/octo-app/hello
vault token capabilities "$APP_TOKEN" secret/data/octo-app/hello
vault token capabilities "$APP_TOKEN" secret/data/billing/db
```

- With only a path, it checks the token you are using now.
- With a token and a path, it checks that token. This needs permission on `sys/capabilities`, which the root token has.
- It prints the capabilities, such as `read`, or `deny` when nothing is allowed.

You can also pass `-accessor` with a token accessor instead of the token itself.

## Reading a permission denied error

When a request is refused, the CLI prints an error with **Code: 403** and the words **permission denied**. The error also shows the URL that was called, for example `.../v1/secret/data/billing/db`. That URL is the key to the fix: it is the API path your policy has to match, with `data/` or `metadata/` included. Compare it with your `path` blocks, then test again with `vault token capabilities`.

## Worked example

octo-app needs read access to its secrets:

1. Write `octo-app.hcl`, format it and upload it with `vault policy write`.
2. Attach it: `vault write auth/approle/role/octo-app token_policies=octo-app`.
3. Log in as octo-app to get a new token, because the old one kept its old policy list.
4. Check: `vault token capabilities "$APP_TOKEN" secret/data/octo-app/hello` prints `read`; on `secret/data/billing/db` it prints `deny`.

## Try it

On the lab dev server (root token `root`):

1. Run the "typical round" above to create the `octo-app` policy.
2. Run `vault policy list` and find it next to `default` and `root`.
3. Create a test token: `T=$(vault token create -policy=octo-app -field=token)`.
4. Run `vault token capabilities $T secret/data/octo-app/hello`. It prints `read`.
5. Clean up: `vault token revoke $T`. Keep the `octo-app` policy and file: the next lab uses them.

## Exam tips

- `vault policy write` creates or replaces a policy; `vault policy fmt` formats the file.
- Policy changes reach existing tokens at their next request; changes to a role's `token_policies` only reach new tokens.
- `vault token capabilities` shows what a token can do on a path; `deny` means nothing is allowed.
- A missing edit button in the UI usually means no capabilities on `sys/policies/acl`.

## Key terms

- **`sys/policies/acl`**: the API path where ACL policies are stored.
- **`token_policies`**: the auth method setting that lists policies for issued tokens.
- **`vault token capabilities`**: the command that tests a token against a path.
- **403**: the HTTP status for permission denied.
