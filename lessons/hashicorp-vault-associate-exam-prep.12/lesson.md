# Enable, configure and use auth methods with the CLI, UI and API

A new teammate, Asha, needs to log in to Vault. You could set her up from the terminal, click through the web UI, or call the HTTP API from a script. The exam expects you to know all three, and they are three views of the same thing: the CLI and the UI are both clients of the HTTP API. Here is the same userpass setup and login done each way.

## With the CLI

Enable the method. With no `-path`, it is mounted at `auth/userpass/`:

```bash
vault auth enable userpass
```

Configure it by writing a user. For userpass, users live at `auth/userpass/users/<name>`:

```bash
vault write auth/userpass/users/asha password=training123 token_policies=default
```

Log in. `-method` names the auth method type; leave out `password=` and the CLI asks for it without showing it on screen:

```bash
vault login -method=userpass username=asha
```

If the method is mounted at a custom path, add `-path`, for example `vault login -method=userpass -path=staff username=asha`.

`vault login` prints the token, its accessor, its duration and its policies (`token_policies` and `policies`).

## With the UI

Open the UI at `http://127.0.0.1:8200/ui` on a dev server and sign in with a token that is allowed to manage auth methods.

1. Go to **Access control > Authentication methods** and choose **Enable new method**. In Vault 1.19, the exam's version, the menu is **Access > Authentication Methods**.
2. Pick the type, for example **Userpass** (**Username & Password** in Vault 1.19), keep or change the path, and enable it.
3. Open the new method to configure it. For userpass, the users are managed on the method's page; some methods only have their configuration there and are set up further with the CLI or API.
4. To log in, sign out and use the sign-in page's method picker: choose **Userpass** (**Username** in Vault 1.19), enter the username and password, and sign in. For a method mounted at a custom path, set the mount path under **Advanced settings** (**More options** in Vault 1.19).

Menu names and layouts change between Vault versions. If a page looks different, check the current documentation for your version.

## With the API

Enable the method with a `POST` to `sys/auth/<path>`. A token with permission on `sys/auth` is needed:

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" --request POST \
  --data '{"type": "userpass"}' \
  $VAULT_ADDR/v1/sys/auth/userpass
```

Create a user:

```bash
curl --header "X-Vault-Token: $VAULT_TOKEN" --request POST \
  --data '{"password": "training123", "token_policies": "default"}' \
  $VAULT_ADDR/v1/auth/userpass/users/asha
```

Log in. The login call needs no token, because getting one is the point:

```bash
curl --request POST --data '{"password": "training123"}' \
  $VAULT_ADDR/v1/auth/userpass/login/asha | jq .auth
```

The token is in **`.auth.client_token`**. The same `auth` block also holds `accessor`, `policies`, `token_policies`, `lease_duration` (the TTL in seconds), `renewable` and `entity_id`. Note that the top-level `.data` is `null` for a login: everything is under `.auth`.

## Tuning a mount

Every auth method mount has settings of its own. The most common are the default and maximum TTL of the tokens it issues:

```bash
vault auth tune -default-lease-ttl=1h -max-lease-ttl=8h userpass/
```

Read them back with `vault read sys/auth/userpass/tune`. Without tuning, a mount uses the system defaults, 32 days (`768h`) for both on a server with no other configuration. Roles and users can set shorter TTLs of their own.

## Disabling a mount

`vault auth disable userpass` removes the mount and its configuration, and **revokes every token issued through it**. Anyone logged in through that method is logged out at once. Use it with care; the token auth method itself can't be disabled at all.

## Logins in scripts

`vault login` saves the token with the **token helper**, by default in the file `~/.vault-token`, so later commands use it. In scripts you often don't want that:

- `-no-store` logs in and prints the result without saving the token.
- `-token-only` prints only the token and doesn't save it, so you can capture it:

```bash
VAULT_TOKEN=$(vault login -token-only -method=userpass username=asha password=training123)
```

Remember that a password typed on the command line ends up in your shell history. In a lab with a lab-only password that is fine; for real accounts, let the CLI prompt you.

## Try it

1. On the dev server, run `vault auth enable -path=demo userpass`.
2. Run `vault write auth/demo/users/ravi password=training123 token_policies=default`.
3. Tune it: `vault auth tune -default-lease-ttl=1h demo/`.
4. Log in with the API: `curl --request POST --data '{"password": "training123"}' $VAULT_ADDR/v1/auth/demo/login/ravi | jq .auth.lease_duration`. It shows `3600`.
5. Clean up: `vault auth disable demo`. Any token from step 4 stops working.

## Exam tips

- CLI: `vault auth enable <type>`, configure with `vault write auth/<path>/...`, log in with `vault login -method=<type>` (add `-path` for a custom mount).
- API: enable with `POST /v1/sys/auth/<path>` and `{"type": "<type>"}`; log in with `POST /v1/auth/<path>/login/<username>`; the token is at **`.auth.client_token`**.
- `vault auth tune` sets a mount's default and max TTL; `vault auth disable` revokes every token issued through that mount.
- `-no-store` and `-token-only` keep `vault login` from writing the token helper file.

## Key terms

- **Mount tuning**: settings of one auth method mount, such as its default and max lease TTL.
- **Token helper**: the CLI's store for the token after `vault login`, by default `~/.vault-token`.
- **`client_token`**: the field in an API login response that holds the new token.
- **Sign-in method picker**: the UI choice of auth method on the sign-in page.
