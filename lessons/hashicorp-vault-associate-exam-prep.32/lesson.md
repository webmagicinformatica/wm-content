# The database secrets engine: connections, roles and generated credentials

Your order service needs to read from PostgreSQL. Today it uses a password that was typed into a config file at launch. With the database secrets engine, the service asks Vault for credentials when it starts, and Vault creates a new database user just for it, valid for ten minutes. This is the most common example of dynamic secrets, and the exam expects you to know its moving parts.

## The three parts

| Part | Path | What it holds |
|---|---|---|
| Connection | `database/config/<name>` | How Vault reaches the database, with which admin account, and which roles may use it |
| Role | `database/roles/<name>` | The SQL that creates a user, and the TTLs of its lease |
| Credentials | `database/creds/<role>` | Read this path to get a new username and password with a lease |

## Enable the engine and configure a connection

Enable the engine (it mounts at `database/` by default):

```bash
vault secrets enable database
```

Then write a connection. Vault uses a **plugin** for each database type; for PostgreSQL it is `postgresql-database-plugin`.

```bash
vault write database/config/octo-db \
    plugin_name=postgresql-database-plugin \
    connection_url="postgresql://{{username}}:{{password}}@octo-db:5432/postgres?sslmode=disable" \
    allowed_roles=readonly \
    username=postgres \
    password=rootpass
```

- `connection_url` contains the **templates** `{{username}}` and `{{password}}`. Vault fills them with the `username` and `password` you give, so the password is not stored inside the URL.
- `allowed_roles` lists the roles that may use this connection. A role not on the list cannot generate credentials here.
- `username` and `password` are the **admin account** Vault uses to create and drop users. It needs permission to create roles in the database.
- `sslmode=disable` is only for a lab. In production, use TLS to the database.

### Rotate the root credential

```bash
vault write -f database/rotate-root/octo-db
```

This tells Vault to change the admin account's password to a new random value that only Vault knows. Afterwards, nobody can log in with the old password, including the person who configured the connection. Do it once the connection works, and keep a separate break-glass way into the database in case you ever need to reconfigure Vault.

## Define a role

A role says how to create a user and how long it lives:

```bash
vault write database/roles/readonly \
    db_name=octo-db \
    creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}'; GRANT SELECT ON ALL TABLES IN SCHEMA public TO \"{{name}}\";" \
    default_ttl=10m \
    max_ttl=30m
```

- `db_name` points to the connection.
- `creation_statements` is the SQL Vault runs. Vault fills `{{name}}` with a generated username, `{{password}}` with a generated password and `{{expiration}}` with the time the lease ends.
- `default_ttl` is the lease length a client gets; `max_ttl` is the furthest the lease can ever be renewed to.

The `GRANT SELECT ON ALL TABLES` statement covers tables that exist when the user is created. Grant only what the app needs: this role can read, not write.

## Generate credentials

```bash
vault read database/creds/readonly
```

The response has a `lease_id` (such as `database/creds/readonly/<unique id>`), a `lease_duration` of `10m`, `lease_renewable` set to `true`, and the `username` and `password`. On PostgreSQL the generated username starts with `v-token-readonly-` when you log in with a token, followed by random characters and a timestamp. Read the path again and you get a different user.

When the lease ends or is revoked, Vault connects with the admin account and removes that user. You can also give a role `revocation_statements` to control exactly how a user is removed; check the plugin's documentation for its default.

## Static roles

A **static role** manages one existing database account instead of creating new ones:

```bash
vault write database/static-roles/reporting \
    db_name=octo-db \
    username=reporting \
    rotation_period=24h
vault read database/static-creds/reporting
```

Vault rotates the account's password every `rotation_period`. The read returns the username, the current password and fields such as `last_vault_rotation` and `ttl` (time until the next rotation). It has no lease. The role must also be listed in the connection's `allowed_roles`.

## Supported databases

Vault ships plugins for PostgreSQL, MySQL and MariaDB, Microsoft SQL Server, Oracle, MongoDB, Redis and others. The list changes between versions, so check the current documentation.

## Try it

The PostgreSQL lab for this topic walks through every step. In short:

1. Start `octo-db` on the `vault-net` network: `docker run -d --name octo-db --network vault-net -e POSTGRES_PASSWORD=rootpass postgres:16`.
2. Run the `vault secrets enable`, `database/config` and `database/roles` commands above.
3. Run `vault read database/creds/readonly` twice and compare the usernames.
4. Clean up if you are not continuing to the lab: `vault secrets disable database` and `docker rm -f octo-db`.

## Exam tips

- Know the paths: **config** for the connection, **roles** for the SQL and TTLs, **creds** to read credentials, **static-roles** and **static-creds** for rotated fixed accounts.
- `{{username}}` and `{{password}}` belong in the `connection_url`; `{{name}}`, `{{password}}` and `{{expiration}}` belong in `creation_statements`.
- `rotate-root` means only Vault knows the admin password afterwards.
- A role must be in the connection's `allowed_roles`, or it cannot generate credentials.
- Dynamic credentials come with a lease; static role credentials do not.

## Key terms

- **Connection**: the configuration at `database/config/<name>` that tells Vault how to reach a database.
- **Database plugin**: the component that speaks to one kind of database, such as `postgresql-database-plugin`.
- **Role**: the definition at `database/roles/<name>` with creation SQL and TTLs.
- **Creation statements**: the SQL Vault runs to create a user.
- **Static role**: a role that rotates the password of one existing account on a schedule.
