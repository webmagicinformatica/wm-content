# Lab: Back up, wipe and restore a PostgreSQL container

**Goal:** run PostgreSQL in Docker Compose with a named volume, back it up two ways (a `pg_dump` file and a volume tarball), delete everything, bring the data back with each method, and finish with a schema migration run as a one-off container.

**Where and cost:** your `docker-lab` Codespace (Docker Engine 29 and Docker Compose v5 through Docker-in-Docker). About 35 minutes. Nothing here costs money within the free monthly Codespaces allowance.

## Before you start

- Open your `docker-lab` repository on GitHub and start its Codespace: **Code > Codespaces**, then click the existing Codespace (or **Create codespace on main** if you deleted it).
- In the terminal, check that Docker answers: `docker compose version` prints `Docker Compose version v5.x`.

## 1. Create the lab folder and files

1. Create the folder:

   ```bash
   mkdir -p /workspaces/docker-lab/09-backup/migrations && cd /workspaces/docker-lab/09-backup
   ```

2. Create `compose.yaml`. The `db` service keeps its data in the named volume `db-data` and reads its password from a Compose secret. The `migrate` service is a one-off tool: the `tools` profile keeps it from starting with `up`.

   ```bash
   cat > compose.yaml <<'EOF'
   name: backup-lab

   services:
     db:
       image: postgres:18
       environment:
         POSTGRES_USER: shop
         POSTGRES_DB: shop
         POSTGRES_PASSWORD_FILE: /run/secrets/db_password
       secrets:
         - db_password
       volumes:
         - db-data:/var/lib/postgresql
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -U shop -d shop"]
         interval: 5s
         timeout: 3s
         retries: 10

     migrate:
       image: postgres:18
       profiles: ["tools"]
       depends_on:
         db:
           condition: service_healthy
       secrets:
         - db_password
       volumes:
         - ./migrations:/migrations:ro
       entrypoint: ["sh", "-c"]
       command:
         - >
           PGPASSWORD="$$(cat /run/secrets/db_password)"
           psql -h db -U shop -d shop -v ON_ERROR_STOP=1 -f /migrations/002_add_stock.sql

   volumes:
     db-data:

   secrets:
     db_password:
       file: ./db_password.txt
   EOF
   ```

   `$$` stops Compose from expanding the variable itself, so the shell inside the container runs `cat` and reads the secret. Note the mount point `/var/lib/postgresql`: that is where the `postgres:18` image expects its volume.

3. Create the sample data, `seed.sql`:

   ```bash
   cat > seed.sql <<'EOF'
   CREATE TABLE products (
     id    serial PRIMARY KEY,
     name  text   NOT NULL,
     price integer NOT NULL
   );

   INSERT INTO products (name, price) VALUES
     ('Coffee mug', 249),
     ('Notebook', 99),
     ('Desk lamp', 1299),
     ('Water bottle', 399),
     ('Backpack', 1899);
   EOF
   ```

4. Create the migration, `migrations/002_add_stock.sql`. It adds a `stock` column and is safe to run twice:

   ```bash
   cat > migrations/002_add_stock.sql <<'EOF'
   ALTER TABLE products ADD COLUMN IF NOT EXISTS stock integer NOT NULL DEFAULT 0;
   UPDATE products SET stock = 10 WHERE stock = 0;
   EOF
   ```

5. Create a random password and keep it, and the backups, out of Git:

   ```bash
   openssl rand -hex 16 > db_password.txt
   mkdir -p backups
   printf 'db_password.txt\nbackups/\n' > .gitignore
   ```

## 2. Load the sample products

6. Start the database and wait until it is healthy:

   ```bash
   docker compose up -d --wait
   ```

   The last line reads `Container backup-lab-db-1 Healthy`. `--wait` returns only when the health check passes.

7. Load the data and look at it:

   ```bash
   docker compose exec -T db psql -U shop -d shop < seed.sql
   docker compose exec db psql -U shop -d shop -c "SELECT * FROM products ORDER BY id;"
   ```

   The first command prints `CREATE TABLE` and `INSERT 0 5`. The second shows five rows, from `Coffee mug | 249` to `Backpack | 1899`. `-T` turns off the terminal so the file can flow in through standard input.

## 3. Take two backups

8. **Logical backup** with `pg_dump`, in PostgreSQL's compressed custom format:

   ```bash
   docker compose exec -T db pg_dump -U shop -d shop -Fc > backups/shop.dump
   ls -l backups
   ```

   `shop.dump` is a few kilobytes. Again `-T` matters: a terminal would change the bytes of a binary dump.

9. **Volume backup** with a helper container. Stop the database first so the files don't change while they are copied, check the volume's full name, then archive it:

   ```bash
   docker compose stop db
   docker volume ls --filter name=backup-lab
   docker run --rm -v backup-lab_db-data:/data:ro -v "$PWD/backups":/backup alpine \
     tar czf /backup/db-data.tgz -C /data .
   ls -lh backups
   ```

   Compose named the volume `backup-lab_db-data` (project name, underscore, volume name). The archive is a few megabytes, because it holds the whole data directory. `tar tzf backups/db-data.tgz | head -3` lists `./18/docker/`, the `postgres:18` layout.

## 4. Wipe everything

10. Delete the containers, the network **and the volume**:

    ```bash
    docker compose down -v
    docker volume ls --filter name=backup-lab
    ```

    The output says `Volume backup-lab_db-data Removed`, and the volume list is empty. Without a backup, the products would now be gone for good.

## 5. Restore from the dump

11. Start a fresh, empty database and confirm the table is gone:

    ```bash
    docker compose up -d --wait
    docker compose exec db psql -U shop -d shop -c "SELECT count(*) FROM products;"
    ```

    It fails with `ERROR: relation "products" does not exist`.

12. Restore the dump into it and check the rows:

    ```bash
    docker compose exec -T db pg_restore -U shop -d shop < backups/shop.dump
    docker compose exec db psql -U shop -d shop -c "SELECT * FROM products ORDER BY id;"
    ```

    The same five rows are back.

## 6. Restore the tarball into a new volume

13. Create a new volume, unpack the archive into it, and start a separate PostgreSQL container on it:

    ```bash
    docker volume create restored-data
    docker run --rm -v restored-data:/data -v "$PWD/backups":/backup:ro alpine \
      tar xzf /backup/db-data.tgz -C /data
    docker run -d --name restore-check -v restored-data:/var/lib/postgresql postgres:18
    ```

    No password variable is needed: the volume already contains a database, so the image skips initialisation. `docker logs restore-check` shows `Database directory appears to contain a database; Skipping initialization`.

14. Wait a moment, then check the rows:

    ```bash
    docker exec restore-check pg_isready -U shop -d shop
    docker exec restore-check psql -U shop -d shop -c "SELECT * FROM products ORDER BY id;"
    ```

    When `pg_isready` prints `accepting connections` (run it again if not), the query shows the same five rows. Both restore methods worked.

## 7. Run a migration as a one-off container

15. Run the migration against the Compose database:

    ```bash
    docker compose run --rm migrate
    docker compose exec db psql -U shop -d shop -c "\d products" -c "SELECT name, stock FROM products ORDER BY id;"
    ```

    The migration prints `ALTER TABLE` and `UPDATE 5`. The table description now has a `stock | integer | not null | 0` line, and every product has a stock of `10`. `run --rm` started the `migrate` service once, waited for the database to be healthy, and deleted its container when it finished. Run it a second time: it succeeds again and changes nothing, because the migration is written to be repeatable.

16. Save your work in Git (the password file and backups stay out, thanks to `.gitignore`):

    ```bash
    git add . && git commit -m "Lab 09: backup, restore and migration" && git push
    ```

## Check your work

- After `docker compose down -v`, the `pg_restore` of `shop.dump` brought back five product rows.
- The tarball restored into `restored-data` showed the same five rows in the `restore-check` container.
- `\d products` lists the new `stock` column after `docker compose run --rm migrate`.

## Clean up

Remove this lab's containers, network and volumes:

```bash
docker rm -f restore-check
docker volume rm restored-data
docker compose down -v
```

Keep the `09-backup` folder in your repository; the backup files stay on the Codespace only. Stop the Codespace when you take a break (**Code > Codespaces > ... > Stop codespace**); it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
