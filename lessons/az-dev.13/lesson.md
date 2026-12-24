# Connecting to Azure Database for PostgreSQL flexible server from Python

A Python service in Azure reads documents from a PostgreSQL database. Its first version kept a database password in an environment variable and pasted user input into SQL strings. It failed its security review. The setup that passes uses a flexible server, a managed identity that signs in with a Microsoft Entra token, TLS on every connection, and parameterised queries.

## Flexible server in brief

**Azure Database for PostgreSQL flexible server** is the managed PostgreSQL service on Azure. The older single server deployment option is retired, so every new server, and every example you follow, should use flexible server.

You choose a **compute tier** when you create the server, and you can change it later:

| Tier | Use it for |
|---|---|
| **Burstable** | Development, tests and light workloads; CPU builds up credits and bursts |
| **General Purpose** | Most production workloads; balanced CPU and memory |
| **Memory Optimized** | Large working sets and indexes that should stay in memory |

You also choose how clients reach the server:

- **Public access**: the server has a public endpoint, and **firewall rules** list the IP addresses allowed to connect. You can add **private endpoints** to a server in this mode.
- **Private access (virtual network integration)**: the server is placed in a delegated subnet of your virtual network and has no public endpoint. This choice is made when you create the server.

Either way, the connection is encrypted with TLS, and the server rejects unencrypted connections by default.

## The connection details

A client needs five things:

- **host**: `<server-name>.postgres.database.azure.com`
- **port**: `5432`
- **dbname**: the database, for example `appdb`
- **user**: a database role
- **sslmode**: `require` (or `verify-full` with the CA certificate for stricter checks)

From Python, use **psycopg** (psycopg 3, the current version) or the older **psycopg2**. Both speak the same protocol; the examples below use psycopg 3.

## Microsoft Entra authentication

With Entra authentication, no database password exists for your app. There are three steps.

1. **Turn it on and set an Entra admin.** Under the server's **Security > Authentication**, choose Microsoft Entra authentication (alone, or together with PostgreSQL passwords) and add an Entra user or group as an administrator.
2. **Map the identity to a role.** The Entra admin connects to the `postgres` database and creates a role for the app's managed identity, then grants it what it needs:

```sql
SELECT * FROM pgaadauth_create_principal('my-app-identity', false, false);
GRANT CONNECT ON DATABASE appdb TO "my-app-identity";
GRANT SELECT, INSERT ON ALL TABLES IN SCHEMA public TO "my-app-identity";
```

The first argument is the name of the managed identity; the other two say it is not an admin and does not require multifactor authentication.

3. **Use a token as the password.** The app asks `DefaultAzureCredential` for an access token for the scope `https://ossrdbms-aad.database.windows.net/.default` and passes the token string as the password. The user is the role name.

```python
import psycopg
from azure.identity import DefaultAzureCredential

SCOPE = "https://ossrdbms-aad.database.windows.net/.default"
credential = DefaultAzureCredential()

def connect():
    token = credential.get_token(SCOPE).token
    return psycopg.connect(
        host="my-server.postgres.database.azure.com", port=5432,
        dbname="appdb", user="my-app-identity",
        password=token, sslmode="require")
```

On your laptop the same code uses your Azure CLI sign-in. Tokens are short-lived. The server checks the token only when a connection opens, so an open connection keeps working, but every **new** connection needs a fresh token. Call `get_token` for each new connection (the credential caches and renews tokens for you) instead of storing one token at start-up.

**Password authentication** still exists as a fallback, for tools that cannot use tokens. If you use it, keep the password in Azure Key Vault, never in code or plain configuration files.

## Safe queries

Never build SQL with string formatting or f-strings. A value such as `x'; DROP TABLE docs; --` would become part of the statement. Pass values as **parameters** with `%s` placeholders, and the driver sends them separately from the SQL text:

```python
with connect() as conn:
    rows = conn.execute(
        "SELECT id, title FROM docs WHERE category = %s AND created_at > %s",
        (category, since)).fetchall()
```

Parameters carry values only. Table and column names cannot be parameters; if they must vary, choose them from a fixed list in your code.

## Transactions and bulk work

- **Transactions.** In psycopg 3 a connection used in a `with` block commits when the block ends and rolls back if an exception escapes. Use `with conn.transaction():` for an explicit unit of work.
- **Autocommit.** `psycopg.connect(..., autocommit=True)` runs each statement on its own. Some commands, such as `CREATE DATABASE`, cannot run inside a transaction and need it.
- **executemany** suits hundreds of rows; **COPY** is the fastest way to load many more:

```python
with conn.cursor() as cur:
    with cur.copy("COPY docs (title, category) FROM STDIN") as copy:
        for row in rows:
            copy.write_row(row)
```

- **Server-side cursors** stream a large result in batches instead of loading it all into memory: `conn.cursor(name="export")` creates one in psycopg 3.

## Allow-list extensions first

Flexible server only lets you create extensions that are on its allow-list. Add the extension to the **azure.extensions** server parameter (portal: **Server parameters**, search for `azure.extensions`), then create it in the database:

```bash
az postgres flexible-server parameter set --resource-group rg-demo \
  --server-name my-server --name azure.extensions --value vector
```

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Without the allow-list entry, `CREATE EXTENSION` fails with an error that the extension is not allow-listed.

## Try it

1. Create a Burstable flexible server with public access, and add a firewall rule for your client IP address.
2. Turn on Microsoft Entra authentication and add yourself as the Entra admin.
3. Create the database: `az postgres flexible-server db create -g <rg> -s <server> -d appdb`.
4. Sign in with `az login`, run the `connect()` function above with your own Entra user name as `user`, and run `SELECT current_user`.
5. Insert three rows with a parameterised `INSERT`, then read them back.
6. Add `vector` to `azure.extensions` and run `CREATE EXTENSION vector`.
7. Clean up: delete the resource group so the server stops costing money.

## Exam tips

- Single server is retired; expect flexible server in every scenario.
- An Entra token for the `ossrdbms-aad` scope goes in the **password** field; the user is the role name.
- A managed identity needs a role created by an Entra admin with `pgaadauth_create_principal`.
- `CREATE EXTENSION` fails until the extension is in `azure.extensions`.
- Parameters, not string formatting, prevent SQL injection.

## Key terms

- **Flexible server**: the current deployment option of Azure Database for PostgreSQL.
- **Entra admin**: the Entra user or group that can create roles for other Entra identities.
- **azure.extensions**: the server parameter that lists the extensions a database may create.
