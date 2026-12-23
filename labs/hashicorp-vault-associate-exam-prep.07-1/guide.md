# Lab: Generate PostgreSQL credentials with the database secrets engine

**Goal:** Give octo-app short-lived PostgreSQL users instead of a shared password. You will start a PostgreSQL container `octo-db`, configure the database secrets engine with a `readonly` role, read two different generated users, and prove that one of them can read a table.

**Where and cost:** Your own computer or a free GitHub Codespace, using the Vault dev server `vault-lab` and a PostgreSQL container in Docker, the `vault` CLI, the UI and `psql` inside the container. About 15 minutes. No cost.

**Before you start:**

- Continue on the dev server `vault-lab` on the Docker network `vault-net`. If you restarted it, nothing from earlier labs is needed here.
- Set the CLI variables:
  ```bash
  export VAULT_ADDR=http://127.0.0.1:8200
  export VAULT_TOKEN=root
  ```
- Every password in this lab, such as `rootpass`, is a lab-only value.

## Start PostgreSQL with a small table

1. Start PostgreSQL 16 on the same network as Vault:
   ```bash
   docker run -d --name octo-db --network vault-net -e POSTGRES_PASSWORD=rootpass postgres:16
   ```
   Docker prints a long container ID. Wait about 10 seconds for the database to start.
2. Create a table with three rows, connecting as the admin user `postgres`:
   ```bash
   docker exec -i octo-db psql -U postgres <<'EOF'
   CREATE TABLE products (id serial PRIMARY KEY, name text NOT NULL, price numeric(8,2));
   INSERT INTO products (name, price) VALUES ('octo mug', 349.00), ('octo sticker', 49.00), ('octo t-shirt', 799.00);
   EOF
   ```
   You see `CREATE TABLE` and `INSERT 0 3`. If you see "the database system is starting up", wait a few seconds and run it again.

## Configure the database secrets engine

3. Enable the engine:
   ```bash
   vault secrets enable database
   ```
   Vault confirms that the database secrets engine is enabled at `database/`.
4. Configure the connection. Vault reaches the database as `octo-db:5432` because both containers are on `vault-net`:
   ```bash
   vault write database/config/octo-db \
       plugin_name=postgresql-database-plugin \
       connection_url="postgresql://{{username}}:{{password}}@octo-db:5432/postgres?sslmode=disable" \
       allowed_roles=readonly \
       username=postgres \
       password=rootpass
   ```
   Vault answers `Success! Data written to: database/config/octo-db`. Vault checks the connection when you write it, so an error here usually means the container is not running or not on `vault-net`. TLS to the database is disabled only because this is a lab.

## Create the readonly role

5. Create the role. The statements create a login role that expires with the lease and can only read tables in the `public` schema:
   ```bash
   vault write database/roles/readonly \
       db_name=octo-db \
       creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}'; GRANT SELECT ON ALL TABLES IN SCHEMA public TO \"{{name}}\";" \
       default_ttl=10m \
       max_ttl=30m
   ```
   Vault confirms the write to `database/roles/readonly`.

## Read credentials twice

6. Read credentials:
   ```bash
   vault read database/creds/readonly
   ```
   You see `lease_id` (starting `database/creds/readonly/`), `lease_duration` `10m`, `lease_renewable` `true`, a `password` and a `username` that starts with `v-token-readonly-`.
7. Read again, this time saving the JSON so you can use it:
   ```bash
   vault read -format=json database/creds/readonly > ~/vault-lab/db-creds.json
   jq -r '.data.username, .lease_id' ~/vault-lab/db-creds.json
   ```
   The username is different from the one in step 6, and so is the lease ID.
8. (UI) Open http://127.0.0.1:8200/ui, sign in with the **Token** method and token `root`. Choose **Secrets** > **Secrets engines** (**Secrets Engines** in Vault 1.19), then **database**. On the **Roles** tab, open **readonly** and choose **Generate credentials**. The UI shows a third username and password. Menu labels can change between Vault versions; if yours differ, look for the role under the `database/` engine.

## Connect as a generated user

9. Connect as the user from step 7 and read the table:
   ```bash
   U=$(jq -r .data.username ~/vault-lab/db-creds.json)
   P=$(jq -r .data.password ~/vault-lab/db-creds.json)
   docker exec -it octo-db psql "postgresql://$U:$P@octo-db:5432/postgres" -c "SELECT * FROM products;"
   ```
   You see the three products. The host `octo-db` makes psql connect over the network, where PostgreSQL checks the password; connections through the container's local socket are trusted without one.
10. Try to write as the same user:
    ```bash
    docker exec -it octo-db psql "postgresql://$U:$P@octo-db:5432/postgres" -c "INSERT INTO products (name, price) VALUES ('test', 1);"
    ```
    PostgreSQL answers `permission denied for table products`. The role only granted SELECT.

## List the generated users

11. List roles as the admin:
    ```bash
    docker exec -it octo-db psql -U postgres -c '\du'
    ```
    You see `postgres` and the `v-token-readonly-...` users you generated, each with a "Password valid until" time about ten minutes after you created it.

## Optional: hand the admin password to Vault

In production you would now run `vault write -f database/rotate-root/octo-db`, so that only Vault knows the `postgres` password. If you run it here, Vault keeps working and `docker exec -it octo-db psql -U postgres` still works, because that command uses the trusted local socket. But you can no longer re-run step 4 with `rootpass` after a dev server restart without first resetting it with `docker exec -it octo-db psql -U postgres -c "ALTER USER postgres PASSWORD 'rootpass';"`. Skip it if you want to keep the lab simple.

## Check your work

- `\du` lists at least two different `v-token-readonly-...` users.
- Step 9 returned the three rows of `products` for a generated user.

## Clean up

- Keep `octo-db`, the `database/` engine and the `readonly` role for the next lab.
- Delete the saved credentials: `rm ~/vault-lab/db-creds.json`.
- The generated users remove themselves when their ten-minute leases expire.
